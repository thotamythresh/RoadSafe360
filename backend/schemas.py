from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, model_validator


class AccidentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    features: dict[str, Any]
    record_history: bool = True


class PredictionProbability(BaseModel):
    class_: int = Field(alias="class")
    probability: float

    model_config = ConfigDict(populate_by_name=True)


class PredictionResult(BaseModel):
    severity: int = Field(ge=1, le=4)
    label: str | None = None
    class_probabilities: list[PredictionProbability] = Field(default_factory=list)


class PredictionResponse(BaseModel):
    project: str
    prediction: PredictionResult
    message: str
    history_saved: bool
    history_id: int | None = None
    history_warning: str | None = None


class PredictionHistoryRead(BaseModel):
    id: int
    input_features: dict[str, Any]
    predicted_severity: int
    prediction_probabilities: list[dict[str, Any]] | None
    created_at: datetime


class EmergencyRequestCreate(BaseModel):
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    location_link: AnyHttpUrl | None = Field(default=None, max_length=512)

    @model_validator(mode="after")
    def validate_coordinate_pair(self) -> EmergencyRequestCreate:
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Latitude and longitude must be supplied together.")
        return self


class EmergencyRequestRead(BaseModel):
    id: int
    latitude: float | None
    longitude: float | None
    location_link: str | None
    status: str
    created_at: datetime


class FeatureSettingRead(BaseModel):
    id: int
    feature_name: str
    is_enabled: bool
    updated_at: datetime


class DatabaseHealthRead(BaseModel):
    status: str
