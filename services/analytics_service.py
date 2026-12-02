"""Stream and aggregate the project's historical accident CSV."""

from collections import Counter
from functools import lru_cache
import os
from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATASET = PROJECT_DIR / "data" / "accidents.csv"
KNOWN_DATASET_NAMES = (
    "US_Accidents_Last_3_Years.xls",
    "accidents.csv",
    "Accidents.csv",
    "US_Accidents.csv",
    "US_Accidents_March23.csv",
    "road_accidents.csv",
)


def find_dataset() -> Path | None:
    configured = os.getenv("ROADSAFE_DATASET")
    if configured:
        return Path(configured).expanduser()

    locations = (
        PROJECT_DIR / "data",
        PROJECT_DIR,
        Path.home() / "Downloads",
        Path.home(),
    )
    for location in locations:
        for name in KNOWN_DATASET_NAMES:
            candidate = location / name
            if candidate.is_file():
                return candidate

    return None


def dataset_columns(path: Path) -> list[str]:
    header = pd.read_csv(path, nrows=0)
    return [str(column).strip() for column in header.columns]


def iter_dataset_chunks(
    path: Path,
    columns: set[str],
    chunksize: int = 100_000,
):
    raw_columns = list(pd.read_csv(path, nrows=0).columns)
    selected_columns = [
        column for column in raw_columns if str(column).strip() in columns
    ]
    if not selected_columns:
        selected_columns = raw_columns[:1]

    for frame in pd.read_csv(
        path,
        usecols=selected_columns,
        chunksize=chunksize,
        low_memory=False,
    ):
        frame.columns = [str(column).strip() for column in frame.columns]
        yield frame


@lru_cache(maxsize=2)
def _read_csv(path: str, modified_ns: int) -> pd.DataFrame:
    del modified_ns
    frame = pd.read_csv(path, low_memory=False)
    frame.columns = [str(column).strip() for column in frame.columns]
    return frame


def load_dataset() -> tuple[pd.DataFrame | None, str | None]:
    """Compatibility loader for callers that explicitly need the full frame."""
    path = find_dataset()
    if path is None or not path.is_file():
        return None, str(path or DEFAULT_DATASET)

    try:
        modified_ns = path.stat().st_mtime_ns
        return _read_csv(str(path), modified_ns), str(path)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError, ValueError):
        return None, str(path)


def dataset_unavailable(section: str, path: str | None = None) -> dict:
    expected_path = path or str(find_dataset() or DEFAULT_DATASET)
    configured_path = os.getenv("ROADSAFE_DATASET")
    if Path(expected_path).is_file():
        detail = (
            f"The CSV exists at {expected_path}, but Pandas could not read it. "
            "Check that it is a valid, readable CSV file."
        )
    elif configured_path and not Path(configured_path).expanduser().is_file():
        detail = f"The ROADSAFE_DATASET path does not exist: {configured_path}"
    else:
        detail = (
            "No accident CSV was found. Place the original dataset at "
            f"{DEFAULT_DATASET}, or set ROADSAFE_DATASET to its full path."
        )
    return {
        "available": False,
        "source": expected_path,
        "dataset_path": expected_path,
        "message": f"{section} unavailable: {detail}",
    }


def _read_error(section: str, path: Path, error: Exception) -> dict:
    result = dataset_unavailable(section, str(path))
    result["message"] = (
        f"{section} unavailable: Could not read the CSV at {path}: {error}"
    )
    return result


def _add_counts(counter: Counter, series: pd.Series) -> None:
    values = series.dropna()
    if values.empty:
        return
    if pd.api.types.is_numeric_dtype(values):
        numeric = pd.to_numeric(values, errors="coerce")
        if numeric.notna().all() and (numeric % 1 == 0).all():
            values = numeric.astype("Int64").astype("string")
        else:
            values = values.astype(str)
    else:
        values = values.astype(str).str.strip()
    for label, value in values.value_counts().items():
        if label:
            counter[str(label)] += int(value)


def _format_counts(counter: Counter, sort_numeric: bool = False) -> list[dict]:
    values = counter.items()
    if sort_numeric:
        values = sorted(values, key=lambda item: int(item[0]))
    else:
        values = counter.most_common(30)
    return [{"label": str(label), "value": int(value)} for label, value in values]


def _date_column(columns: set[str]) -> str | None:
    for column in ("Start_Time", "StartTime", "Start_Date", "StartDate", "Date"):
        if column in columns:
            return column
    return None


def _dates_for(frame: pd.DataFrame) -> pd.Series | None:
    column = _date_column(set(frame.columns))
    return pd.to_datetime(frame[column], errors="coerce") if column else None


def _date_series(
    frame: pd.DataFrame,
    field: str,
    start_times: pd.Series | None,
) -> pd.Series | None:
    if field in frame.columns:
        return frame[field]
    if start_times is None:
        return None
    return {
        "Year": start_times.dt.year,
        "Month": start_times.dt.month,
        "Hour": start_times.dt.hour,
        "DayOfWeek": start_times.dt.day_name(),
    }.get(field)


def _filter_chunk(
    frame: pd.DataFrame,
    filters: dict,
    start_times: pd.Series | None,
) -> pd.DataFrame:
    filtered = frame
    severity = filters.get("severity")
    if severity:
        filtered = filtered[filtered["Severity"].astype(str) == str(severity)]

    state = filters.get("state")
    if state:
        filtered = filtered[
            filtered["State"].astype(str).str.contains(
                str(state), case=False, na=False, regex=False
            )
        ]

    weather = filters.get("weather")
    if weather:
        filtered = filtered[
            filtered["Weather_Condition"].astype(str).str.contains(
                str(weather), case=False, na=False, regex=False
            )
        ]

    month = filters.get("month")
    if month:
        if "Month" in filtered.columns:
            month_values = filtered["Month"]
        elif start_times is not None:
            month_values = start_times.loc[filtered.index].dt.month
        else:
            month_values = None
        if month_values is not None:
            filtered = filtered[pd.to_numeric(month_values, errors="coerce") == int(month)]
    return filtered


def _analytics_for(path: Path, filters: dict) -> dict:
    try:
        columns = set(dataset_columns(path))
        date_column = _date_column(columns)
        required_for_filter = {
            "severity": "Severity",
            "state": "State",
            "weather": "Weather_Condition",
        }
        missing_filter_columns = [
            column
            for filter_name, column in required_for_filter.items()
            if filters.get(filter_name) and column not in columns
        ]
        if filters.get("month") and "Month" not in columns and date_column is None:
            missing_filter_columns.append("Month or Start_Time (or equivalent date column)")
        if missing_filter_columns:
            result = dataset_unavailable("Accident analytics", str(path))
            result["message"] = (
                "Accident analytics unavailable: the selected filters require "
                f"missing dataset columns: {', '.join(missing_filter_columns)}."
            )
            result["missing_columns"] = missing_filter_columns
            return result

        wanted = {
            "Severity", "State", "Weather_Condition", "Start_Lat", "Start_Lng",
            "Year", "Month", "Hour", "DayOfWeek", "Junction", "Crossing",
            "Traffic_Signal", "Railway", "Bump", "Stop", "Give_Way",
            "Roundabout", "Traffic_Calming",
        }
        wanted.update(column for column in columns if column == date_column)
        counters = {
            name: Counter()
            for name in (
                "Severity", "State", "Weather_Condition",
                "Year", "Month", "Hour", "DayOfWeek",
            )
        }
        road_columns = (
            "Junction", "Crossing", "Traffic_Signal", "Railway", "Bump",
            "Stop", "Give_Way", "Roundabout", "Traffic_Calming",
        )
        road_counters = {column: Counter() for column in road_columns if column in columns}
        total_dataset_records = 0
        total_records = 0

        for chunk in iter_dataset_chunks(path, wanted):
            total_dataset_records += len(chunk)
            start_times = _dates_for(chunk)
            filtered = _filter_chunk(chunk, filters, start_times)
            filtered_start_times = (
                start_times.loc[filtered.index] if start_times is not None else None
            )
            total_records += len(filtered)

            for field in ("Severity", "State", "Weather_Condition"):
                if field in filtered.columns:
                    _add_counts(counters[field], filtered[field])
            for field in ("Year", "Month", "Hour", "DayOfWeek"):
                values = _date_series(filtered, field, filtered_start_times)
                if values is not None:
                    _add_counts(counters[field], values)
            for column, counter in road_counters.items():
                _add_counts(counter, filtered[column])

        sort_numeric = {"Year", "Month", "Hour"}
        return {
            "available": True,
            "source": str(path),
            "dataset_path": str(path),
            "total_records": total_records,
            "total_dataset_records": total_dataset_records,
            "severity": _format_counts(counters["Severity"], sort_numeric=True),
            "year": _format_counts(counters["Year"], sort_numeric="Year" in sort_numeric),
            "month": _format_counts(counters["Month"], sort_numeric="Month" in sort_numeric),
            "hour": _format_counts(counters["Hour"], sort_numeric="Hour" in sort_numeric),
            "day": _format_counts(counters["DayOfWeek"]),
            "weather": _format_counts(counters["Weather_Condition"]),
            "state": _format_counts(counters["State"]),
            "road_conditions": {
                column: _format_counts(counter)
                for column, counter in road_counters.items()
            },
            "missing_columns": [
                column for column in ("Severity", "State", "Weather_Condition")
                if column not in columns
            ] + (
                ["Start_Time (or equivalent date column)"]
                if date_column is None and not {"Year", "Month", "Hour", "DayOfWeek"}.issubset(columns)
                else []
            ),
        }
    except (OSError, pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
        return _read_error("Accident analytics", path, error)


@lru_cache(maxsize=16)
def _cached_analytics(
    path: str,
    modified_ns: int,
    severity: str | None,
    state: str | None,
    month: str | None,
    weather: str | None,
) -> dict:
    del modified_ns
    return _analytics_for(
        Path(path),
        {"severity": severity, "state": state, "month": month, "weather": weather},
    )


def get_analytics(filters: dict) -> dict:
    path = find_dataset()
    if path is None or not path.is_file():
        return dataset_unavailable("Accident analytics", str(path or DEFAULT_DATASET))
    try:
        modified_ns = path.stat().st_mtime_ns
    except OSError as error:
        return _read_error("Accident analytics", path, error)

    month = filters.get("month")
    if month not in (None, ""):
        try:
            month_number = int(month)
        except (TypeError, ValueError):
            return {
                "available": False,
                "source": str(path),
                "dataset_path": str(path),
                "message": "Accident analytics unavailable: month must be an integer from 1 to 12.",
            }
        if not 1 <= month_number <= 12:
            return {
                "available": False,
                "source": str(path),
                "dataset_path": str(path),
                "message": "Accident analytics unavailable: month must be an integer from 1 to 12.",
            }
        month = str(month_number)

    return _cached_analytics(
        str(path),
        modified_ns,
        str(filters["severity"]) if filters.get("severity") else None,
        str(filters["state"]).strip() if filters.get("state") else None,
        month,
        str(filters["weather"]).strip() if filters.get("weather") else None,
    )


def get_dashboard_summary() -> dict:
    analytics = get_analytics({})
    if not analytics.get("available"):
        analytics["message"] = analytics["message"].replace(
            "Accident analytics", "Dashboard summary"
        )
        return analytics
    return {
        "available": True,
        "source": analytics["source"],
        "dataset_path": analytics["dataset_path"],
        "total_records": analytics["total_records"],
        "severity_distribution": analytics["severity"],
        "weather": analytics["weather"],
        "time": analytics["hour"],
        "years": analytics["year"],
        "month": analytics["month"],
        "state": analytics["state"],
        "road_conditions": analytics["road_conditions"],
        "missing_columns": analytics["missing_columns"],
    }
