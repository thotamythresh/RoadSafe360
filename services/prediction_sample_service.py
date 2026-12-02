"""Find real accident records whose saved-model predictions are validated."""

from collections import defaultdict
import random
import threading
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .analytics_service import (
    DEFAULT_DATASET,
    dataset_columns,
    dataset_unavailable,
    find_dataset,
    iter_dataset_chunks,
)


SAMPLE_SIZE_PER_SEVERITY = 64
VISIBLE_FEATURES = (
    "State",
    "Month",
    "Hour",
    "Pressure(in)",
    "Temperature(F)",
    "Wind_Direction",
)
CATEGORICAL_BINARY_FEATURES = {
    "Amenity",
    "Bump",
    "Crossing",
    "Give_Way",
    "Junction",
    "No_Exit",
    "Railway",
    "Roundabout",
    "Station",
    "Stop",
    "Traffic_Calming",
    "Traffic_Signal",
    "Turning_Loop",
}

_CACHE_LOCK = threading.Lock()
_SAMPLE_CACHE_KEY: tuple[str, int, tuple[str, ...], int] | None = None
_SAMPLE_BUCKETS: dict[int, list[dict[str, Any]]] = {}
_SAMPLE_COUNTS: dict[int, int] = {}
_LAST_SAMPLE_ID: str | None = None
_LAST_SEVERITY: int | None = None


def _json_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, np.generic):
        return value.item()
    return value


def _record_features(row: pd.Series, features: tuple[str, ...]) -> dict[str, Any]:
    return {name: _json_value(row[name]) for name in features}


def _validated_samples(
    path: Path,
    model: Any,
    features: tuple[str, ...],
) -> tuple[dict[int, list[dict[str, Any]]], dict[int, int]]:
    preprocessor = model.named_steps["preprocessor"]
    numeric_features: set[str] = set()
    categorical_features: set[str] = set()
    for name, _, columns in preprocessor.transformers_:
        if name == "remainder":
            continue
        if name == "numerical":
            numeric_features.update(columns)
        elif name == "categorical":
            categorical_features.update(columns)

    sample_columns = set(features) | {"ID", "Start_Time"}
    buckets: dict[int, list[dict[str, Any]]] = defaultdict(list)
    counts = {severity: 0 for severity in range(1, 5)}
    rng = np.random.default_rng()

    for chunk in iter_dataset_chunks(path, sample_columns, chunksize=50_000):
        required_source_columns = {
            "Start_Time",
            "State",
            "Pressure(in)",
            "Temperature(F)",
            "Wind_Direction",
        }
        if not required_source_columns.issubset(chunk.columns):
            continue

        start_times = pd.to_datetime(chunk["Start_Time"], errors="coerce")
        for field, values in (
            ("Month", start_times.dt.month),
            ("Day", start_times.dt.day),
            ("Hour", start_times.dt.hour),
            ("DayOfWeek", start_times.dt.day_of_week),
        ):
            if field in features and field not in chunk.columns:
                chunk[field] = values

        frame = chunk.reindex(columns=features).copy()
        for name in numeric_features:
            if name in frame.columns:
                frame[name] = pd.to_numeric(frame[name], errors="coerce")
        for name in categorical_features:
            if name not in frame.columns:
                continue
            if name in CATEGORICAL_BINARY_FEATURES:
                normalized = frame[name].astype("string").str.strip().str.lower()
                mapped = normalized.map({
                    "true": "True",
                    "1": "True",
                    "yes": "True",
                    "y": "True",
                    "false": "False",
                    "0": "False",
                    "no": "False",
                    "n": "False",
                })
                frame[name] = mapped.astype(object).where(mapped.notna(), np.nan)
            else:
                normalized = frame[name].astype("string").str.strip()
                valid_category = normalized.notna() & normalized.ne("")
                frame[name] = normalized.astype(object).where(
                    valid_category, np.nan
                )

        visible = frame.loc[:, list(VISIBLE_FEATURES)]
        valid = (
            start_times.notna()
            & visible.notna().all(axis=1)
            & visible["State"].astype(str).str.fullmatch(r"[A-Z]{2}")
            & visible["Wind_Direction"].astype(str).str.upper().isin({
                "CALM", "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW", "VAR",
            })
            & visible["Pressure(in)"].between(0, 58.63)
            & visible["Temperature(F)"].between(-45, 207)
        )
        if not valid.any():
            continue

        valid_frame = frame.loc[valid]
        predictions = model.predict(valid_frame)
        valid_positions = np.flatnonzero(valid.to_numpy())
        record_ids = (
            chunk["ID"].astype(str).to_numpy()
            if "ID" in chunk.columns
            else np.arange(len(chunk)).astype(str)
        )

        for severity in range(1, 5):
            class_positions = np.flatnonzero(predictions == severity)
            if not len(class_positions):
                continue

            previous_count = counts[severity]
            counts[severity] += len(class_positions)
            bucket = buckets[severity]
            fill_count = min(
                SAMPLE_SIZE_PER_SEVERITY - len(bucket),
                len(class_positions),
            )
            for class_position in class_positions[:fill_count]:
                row_position = valid_positions[class_position]
                bucket.append({
                    "sample_id": record_ids[row_position],
                    "features": _record_features(
                        frame.iloc[row_position], features
                    ),
                })

            remaining = class_positions[fill_count:]
            if not len(remaining):
                continue
            seen = previous_count + fill_count + np.arange(1, len(remaining) + 1)
            replacements = np.floor(rng.random(len(remaining)) * seen).astype(int)
            for replacement_index in np.flatnonzero(
                replacements < SAMPLE_SIZE_PER_SEVERITY
            ):
                row_position = valid_positions[remaining[replacement_index]]
                bucket[replacements[replacement_index]] = {
                    "sample_id": record_ids[row_position],
                    "features": _record_features(
                        frame.iloc[row_position], features
                    ),
                }

    return dict(buckets), counts


def _sample_cache(
    path: Path,
    model: Any,
    features: tuple[str, ...],
) -> tuple[dict[int, list[dict[str, Any]]], dict[int, int]]:
    global _SAMPLE_CACHE_KEY, _SAMPLE_BUCKETS, _SAMPLE_COUNTS

    modified_ns = path.stat().st_mtime_ns
    cache_key = (str(path), modified_ns, features, id(model))
    with _CACHE_LOCK:
        if cache_key != _SAMPLE_CACHE_KEY:
            _SAMPLE_BUCKETS, _SAMPLE_COUNTS = _validated_samples(
                path, model, features
            )
            _SAMPLE_CACHE_KEY = cache_key
        return _SAMPLE_BUCKETS, _SAMPLE_COUNTS


def get_prediction_sample(
    model: Any,
    features: list[str],
    severity_labels: dict[str, str],
    previous_severity: int | None = None,
    previous_sample_id: str | None = None,
) -> dict:
    global _LAST_SAMPLE_ID, _LAST_SEVERITY

    path = find_dataset()
    if path is None or not path.is_file():
        return dataset_unavailable(
            "Prediction sample", str(path or DEFAULT_DATASET)
        )

    try:
        columns = set(dataset_columns(path))
        required_source_columns = {
            "Start_Time",
            "State",
            "Pressure(in)",
            "Temperature(F)",
            "Wind_Direction",
        }
        missing_columns = sorted(required_source_columns - columns)
        if missing_columns:
            return {
                **dataset_unavailable("Prediction sample", str(path)),
                "missing_columns": missing_columns,
                "message": (
                    "Prediction sample unavailable: the dataset is missing "
                    f"required columns: {', '.join(missing_columns)}."
                ),
            }

        feature_order = tuple(features)
        buckets, counts = _sample_cache(path, model, feature_order)
        available_severities = sorted(
            severity for severity, samples in buckets.items() if samples
        )
        if not available_severities:
            return {
                **dataset_unavailable("Prediction sample", str(path)),
                "validated_sample_counts": {
                    str(severity): counts.get(severity, 0)
                    for severity in range(1, 5)
                },
                "message": (
                    "Prediction sample unavailable: the trained model produced "
                    "no valid severity predictions for complete sample inputs."
                ),
            }

        previous = previous_severity or _LAST_SEVERITY
        different_severities = [
            severity for severity in available_severities if severity != previous
        ]
        severity = random.choice(different_severities or available_severities)
        candidates = buckets[severity]
        excluded_ids = {value for value in (previous_sample_id, _LAST_SAMPLE_ID) if value}
        different_records = [
            sample for sample in candidates if sample["sample_id"] not in excluded_ids
        ]
        selected = random.choice(different_records or candidates)
        _LAST_SAMPLE_ID = selected["sample_id"]
        _LAST_SEVERITY = severity

        sample_features = selected["features"]
        input_values = {name: sample_features.get(name) for name in VISIBLE_FEATURES}
        return {
            "available": True,
            "source": str(path),
            "sample_id": selected["sample_id"],
            "inputs": input_values,
            "features": sample_features,
            "prediction": {
                "severity": severity,
                "label": severity_labels.get(str(severity)),
            },
            "validated_sample_counts": {
                str(value): counts.get(value, 0) for value in range(1, 5)
            },
            "missing_severities": [
                value for value in range(1, 5) if not buckets.get(value)
            ],
        }
    except (OSError, pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
        result = dataset_unavailable("Prediction sample", str(path))
        result["message"] = (
            f"Prediction sample unavailable: Could not validate CSV records at {path}: {error}"
        )
        return result
