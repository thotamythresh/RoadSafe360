"""Aggregate historical accident coordinates into hotspot markers."""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import pandas as pd

from .analytics_service import (
    DEFAULT_DATASET,
    dataset_columns,
    dataset_unavailable,
    find_dataset,
    iter_dataset_chunks,
)


def _hotspots_for(path: Path, severity: str | None, state: str | None) -> dict:
    try:
        columns = set(dataset_columns(path))
        missing_columns = [
            column for column in ("Start_Lat", "Start_Lng")
            if column not in columns
        ]
        if severity and "Severity" not in columns:
            missing_columns.append("Severity")
        if state and "State" not in columns:
            missing_columns.append("State")
        if missing_columns:
            return {
                "available": False,
                "source": str(path),
                "dataset_path": str(path),
                "message": (
                    "Accident hotspots unavailable: the dataset is missing "
                    f"required columns: {', '.join(missing_columns)}."
                ),
                "hotspots": [],
                "missing_columns": missing_columns,
            }

        wanted = {"Start_Lat", "Start_Lng", "Severity", "State"}
        counts = Counter()
        severity_counts = defaultdict(Counter)
        valid_records = 0

        for chunk in iter_dataset_chunks(path, wanted):
            filtered = chunk
            if severity:
                filtered = filtered[filtered["Severity"].astype(str) == severity]
            if state:
                filtered = filtered[
                    filtered["State"].astype(str).str.contains(
                        state, case=False, na=False, regex=False
                    )
                ]

            filtered = filtered.copy()
            filtered["Start_Lat"] = pd.to_numeric(
                filtered["Start_Lat"], errors="coerce"
            )
            filtered["Start_Lng"] = pd.to_numeric(
                filtered["Start_Lng"], errors="coerce"
            )
            filtered = filtered.dropna(subset=["Start_Lat", "Start_Lng"])
            filtered = filtered[
                filtered["Start_Lat"].between(-90, 90)
                & filtered["Start_Lng"].between(-180, 180)
            ]
            valid_records += len(filtered)

            filtered["hotspot_latitude"] = filtered["Start_Lat"].round(3)
            filtered["hotspot_longitude"] = filtered["Start_Lng"].round(3)
            group_columns = ["hotspot_latitude", "hotspot_longitude"]
            for key, count in filtered.groupby(group_columns, sort=False).size().items():
                counts[(float(key[0]), float(key[1]))] += int(count)
            if "Severity" in filtered.columns:
                grouped_severity = filtered.groupby(
                    group_columns + ["Severity"], sort=False
                ).size()
                for (latitude, longitude, value), count in grouped_severity.items():
                    severity_counts[(float(latitude), float(longitude))][str(value)] += int(count)

        top_groups = counts.most_common(500)
        hotspots = [
            {
                "latitude": latitude,
                "longitude": longitude,
                "count": int(count),
                "severity": dict(severity_counts[(latitude, longitude)]),
            }
            for (latitude, longitude), count in top_groups
        ]
        return {
            "available": True,
            "source": str(path),
            "dataset_path": str(path),
            "message": (
                f"Loaded {len(hotspots)} aggregated historical hotspots "
                f"from {valid_records} valid coordinate records."
            ),
            "hotspots": hotspots,
        }
    except (OSError, pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
        result = dataset_unavailable("Accident hotspots", str(path))
        result["message"] = (
            f"Accident hotspots unavailable: Could not read the CSV at {path}: {error}"
        )
        result["hotspots"] = []
        return result


@lru_cache(maxsize=8)
def _cached_hotspots(
    path: str,
    modified_ns: int,
    severity: str | None,
    state: str | None,
) -> dict:
    del modified_ns
    return _hotspots_for(Path(path), severity, state)


def get_hotspots(filters: dict) -> dict:
    path = find_dataset()
    if path is None or not path.is_file():
        response = dataset_unavailable(
            "Accident hotspots", str(path or DEFAULT_DATASET)
        )
        response["hotspots"] = []
        return response
    try:
        modified_ns = path.stat().st_mtime_ns
    except OSError as error:
        response = dataset_unavailable("Accident hotspots", str(path))
        response["message"] = (
            f"Accident hotspots unavailable: Could not access the CSV at {path}: {error}"
        )
        response["hotspots"] = []
        return response

    severity = str(filters["severity"]) if filters.get("severity") else None
    state = str(filters["state"]).strip() if filters.get("state") else None
    return _cached_hotspots(str(path), modified_ns, severity, state)
