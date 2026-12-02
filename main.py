
# # # from pathlib import Path
# # # import json

# # # import joblib
# # # import pandas as pd

# # # from fastapi import FastAPI, HTTPException
# # # from pydantic import BaseModel, ConfigDict


# # # # --------------------------------
# # # # 1. Initialize FastAPI
# # # # --------------------------------

# # # app = FastAPI(
# # #     title="RoadSafe 360 API",
# # #     description="Road Accident Severity Prediction API",
# # #     version="1.0.0"
# # # )


# # # # --------------------------------
# # # # 2. Load trained ML model
# # # # --------------------------------

# # # BASE_DIR = Path(__file__).resolve().parent

# # # MODEL_PATH = BASE_DIR / "roadsafe360_model.pkl"
# # # METADATA_PATH = BASE_DIR / "roadsafe360_metadata.json"

# # # model = joblib.load(MODEL_PATH)

# # # with open(METADATA_PATH, "r") as file:
# # #     metadata = json.load(file)

# # # FEATURES = metadata["features"]


# # # # --------------------------------
# # # # 3. API request schema
# # # # --------------------------------

# # # class AccidentInput(BaseModel):

# # #     model_config = ConfigDict(extra="forbid")

# # #     features: dict


# # # # --------------------------------
# # # # 4. Home endpoint
# # # # --------------------------------

# # # @app.get("/")
# # # def home():

# # #     return {
# # #         "message": "Welcome to RoadSafe 360 API",
# # #         "status": "Running",
# # #         "model": metadata["model_name"]
# # #     }


# # # # --------------------------------
# # # # 5. Health endpoint
# # # # --------------------------------

# # # @app.get("/health")
# # # def health():

# # #     return {
# # #         "status": "healthy",
# # #         "model_loaded": model is not None
# # #     }


# # # # --------------------------------
# # # # 6. Prediction endpoint
# # # # --------------------------------

# # # @app.post("/predict")
# # # def predict_accident(data: AccidentInput):

# # #     try:

# # #         input_features = data.features

# # #         missing_features = [
# # #             feature for feature in FEATURES
# # #             if feature not in input_features
# # #         ]

# # #         extra_features = [
# # #             feature for feature in input_features
# # #             if feature not in FEATURES
# # #         ]

# # #         if missing_features or extra_features:

# # #             raise HTTPException(
# # #                 status_code=422,
# # #                 detail={
# # #                     "missing_features": missing_features,
# # #                     "extra_features": extra_features
# # #                 }
# # #             )

# # #         input_df = pd.DataFrame(
# # #             [input_features],
# # #             columns=FEATURES
# # #         )

# # #         prediction = model.predict(input_df)

# # #         severity = int(prediction[0])

# # #         return {
# # #             "project": "RoadSafe 360",
# # #             "prediction": {
# # #                 "severity": severity
# # #             },
# # #             "message": f"Predicted accident severity: {severity}"
# # #         }

# # #     except HTTPException:
# # #         raise

# # #     except Exception as error:

# # #         raise HTTPException(
# # #             status_code=500,
# # #             detail=str(error)
# # #         )

# # from pathlib import Path
# # import json
# # import os

# # import joblib
# # import pandas as pd

# # from huggingface_hub import hf_hub_download
# # from fastapi import FastAPI, HTTPException
# # from pydantic import BaseModel, ConfigDict


# # # --------------------------------
# # # 1. Initialize FastAPI
# # # --------------------------------

# # app = FastAPI(
# #     title="RoadSafe 360 API",
# #     description="Road Accident Severity Prediction API",
# #     version="1.0.0"
# # )


# # # --------------------------------
# # # 2. Load metadata
# # # --------------------------------

# # BASE_DIR = Path(__file__).resolve().parent

# # METADATA_PATH = BASE_DIR / "roadsafe360_metadata.json"

# # with open(METADATA_PATH, "r") as file:
# #     metadata = json.load(file)

# # FEATURES = metadata["features"]


# # # --------------------------------
# # # 3. Download model from Hugging Face
# # # --------------------------------

# # REPO_ID = "mythresh9/roadsafe360"
# # MODEL_FILENAME = "roadsafe360_model.pkl"

# # HF_TOKEN = os.getenv("HF_TOKEN")

# # print("Downloading RoadSafe 360 model from Hugging Face...")

# # MODEL_PATH = hf_hub_download(
# #     repo_id=REPO_ID,
# #     filename=MODEL_FILENAME,
# #     token=HF_TOKEN
# # )

# # print("Model downloaded successfully!")
# # print("Loading trained model...")

# # model = joblib.load(MODEL_PATH)

# # print("RoadSafe 360 model loaded successfully!")


# # # --------------------------------
# # # 4. API request schema
# # # --------------------------------

# # class AccidentInput(BaseModel):

# #     model_config = ConfigDict(extra="forbid")

# #     features: dict


# # # --------------------------------
# # # 5. Home endpoint
# # # --------------------------------

# # @app.get("/")
# # def home():

# #     return {
# #         "message": "Welcome to RoadSafe 360 API",
# #         "status": "Running",
# #         "model": metadata["model_name"]
# #     }


# # # --------------------------------
# # # 6. Health endpoint
# # # --------------------------------

# # @app.get("/health")
# # def health():

# #     return {
# #         "status": "healthy",
# #         "model_loaded": model is not None
# #     }


# # # --------------------------------
# # # 7. Prediction endpoint
# # # --------------------------------

# # @app.post("/predict")
# # def predict_accident(data: AccidentInput):

# #     try:

# #         input_features = data.features

# #         missing_features = [
# #             feature for feature in FEATURES
# #             if feature not in input_features
# #         ]

# #         extra_features = [
# #             feature for feature in input_features
# #             if feature not in FEATURES
# #         ]

# #         if missing_features or extra_features:

# #             raise HTTPException(
# #                 status_code=422,
# #                 detail={
# #                     "missing_features": missing_features,
# #                     "extra_features": extra_features
# #                 }
# #             )

# #         input_df = pd.DataFrame(
# #             [input_features],
# #             columns=FEATURES
# #         )

# #         prediction = model.predict(input_df)

# #         severity = int(prediction[0])

# #         return {
# #             "project": "RoadSafe 360",
# #             "prediction": {
# #                 "severity": severity
# #             },
# #             "message": f"Predicted accident severity: {severity}"
# #         }

# #     except HTTPException:
# #         raise

# #     except Exception as error:

# #         raise HTTPException(
# #             status_code=500,
# #             detail=str(error)
# #         )

# from pathlib import Path
# import json
# import os

# import joblib
# import pandas as pd

# from huggingface_hub import hf_hub_download
# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel, ConfigDict


# # ==========================================
# # 1. FASTAPI APPLICATION
# # ==========================================

# app = FastAPI(
#     title="RoadSafe 360 API",
#     description="Road Accident Severity Prediction API",
#     version="1.0.0"
# )


# # ==========================================
# # 2. LOAD PROJECT METADATA
# # ==========================================

# BASE_DIR = Path(__file__).resolve().parent

# METADATA_PATH = BASE_DIR / "roadsafe360_metadata.json"

# with open(METADATA_PATH, "r", encoding="utf-8") as file:
#     metadata = json.load(file)

# FEATURES = metadata["features"]


# # ==========================================
# # 3. HUGGING FACE MODEL CONFIGURATION
# # ==========================================

# REPO_ID = "mythresh9/roadsafe360"

# MODEL_FILENAME = "roadsafe360_model_compressed.pkl"

# HF_TOKEN = os.getenv("HF_TOKEN")


# # ==========================================
# # 4. DOWNLOAD AND LOAD TRAINED MODEL
# # ==========================================

# print("Downloading RoadSafe 360 model from Hugging Face...")

# MODEL_PATH = hf_hub_download(
#     repo_id=REPO_ID,
#     filename=MODEL_FILENAME,
#     token=HF_TOKEN
# )

# print("Model downloaded successfully!")

# print("Loading trained model...")

# model = joblib.load(MODEL_PATH)

# print("RoadSafe 360 model loaded successfully!")


# # ==========================================
# # 5. INPUT VALIDATION
# # ==========================================

# class AccidentInput(BaseModel):

#     model_config = ConfigDict(extra="forbid")

#     features: dict


# # ==========================================
# # 6. HOME ENDPOINT
# # ==========================================

# @app.get("/")
# def home():

#     return {
#         "project": "RoadSafe 360",
#         "message": "Welcome to RoadSafe 360 API",
#         "status": "Running",
#         "model": metadata["model_name"]
#     }


# # ==========================================
# # 7. HEALTH CHECK ENDPOINT
# # ==========================================

# @app.get("/health")
# def health():

#     return {
#         "status": "healthy",
#         "model_loaded": model is not None
#     }


# # ==========================================
# # 8. ACCIDENT SEVERITY PREDICTION
# # ==========================================

# @app.post("/predict")
# def predict_accident(data: AccidentInput):

#     try:

#         # Get input features
#         input_features = data.features

#         # Check missing features
#         missing_features = [
#             feature
#             for feature in FEATURES
#             if feature not in input_features
#         ]

#         # Check unexpected features
#         extra_features = [
#             feature
#             for feature in input_features
#             if feature not in FEATURES
#         ]

#         # Validate feature names
#         if missing_features or extra_features:

#             raise HTTPException(
#                 status_code=422,
#                 detail={
#                     "missing_features": missing_features,
#                     "extra_features": extra_features
#                 }
#             )

#         # Convert input into DataFrame
#         input_df = pd.DataFrame(
#             [input_features],
#             columns=FEATURES
#         )

#         # Predict accident severity
#         prediction = model.predict(input_df)

#         severity = int(prediction[0])

#         # Return prediction result
#         return {
#             "project": "RoadSafe 360",
#             "prediction": {
#                 "severity": severity
#             },
#             "message": f"Predicted accident severity: {severity}"
#         }

#     except HTTPException:

#         raise

#     except Exception as error:

#         raise HTTPException(
#             status_code=500,
#             detail=str(error)
#         )

from pathlib import Path
from contextlib import asynccontextmanager
import json
import logging
import math
import os

import joblib
import pandas as pd
import sklearn
import pymysql
from pymysql.connections import Connection

from huggingface_hub import hf_hub_download
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.database import (
    DatabaseConfigurationError,
    get_connection,
    get_db,
    get_optional_db,
    initialize_database,
    rollback_safely,
)
from backend.schemas import (
    AccidentInput,
    DatabaseHealthRead,
    EmergencyRequestCreate,
    EmergencyRequestRead,
    FeatureSettingRead,
    PredictionHistoryRead,
    PredictionResponse,
)
from services.analytics_service import get_analytics, get_dashboard_summary
from services.hotspot_service import get_hotspots
from services.prediction_sample_service import get_prediction_sample


# ==========================================
# 1. FASTAPI APPLICATION
# ==========================================

logger = logging.getLogger("roadsafe360")


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        initialize_database()
    except DatabaseConfigurationError as error:
        logger.warning("MySQL initialization skipped: %s", error)
    except pymysql.MySQLError:
        logger.exception("MySQL initialization failed; the API will remain available.")

    yield


app = FastAPI(
    title="RoadSafe 360 API",
    description="Road Accident Severity Prediction API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 2. LOAD PROJECT METADATA
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

METADATA_PATH = BASE_DIR / "roadsafe360_metadata.json"

if not METADATA_PATH.exists():
    raise FileNotFoundError(
        f"Metadata file not found: {METADATA_PATH}"
    )

with open(METADATA_PATH, "r", encoding="utf-8") as file:
    metadata = json.load(file)

FEATURES = metadata["features"]

if not FEATURES:
    raise ValueError("No features found in metadata file.")


# ==========================================
# 3. HUGGING FACE MODEL CONFIGURATION
# ==========================================

REPO_ID = "mythresh9/roadsafe360"

# Exact filename currently reported in Hugging Face
MODEL_FILENAME = "roadsafe360_model.pkl"

HF_TOKEN = os.getenv("HF_TOKEN")

print("=" * 50)
print("ROADSAFE 360 - MODEL INITIALIZATION")
print("=" * 50)

print(f"Scikit-learn version: {sklearn.__version__}")
print(f"Hugging Face repository: {REPO_ID}")
print(f"Model filename: {MODEL_FILENAME}")


# ==========================================
# 4. FIND THE EXISTING MODEL
# ==========================================

LOCAL_MODEL_PATH = BASE_DIR / MODEL_FILENAME
if LOCAL_MODEL_PATH.is_file():
    MODEL_PATH = str(LOCAL_MODEL_PATH)
    MODEL_SOURCE = "local"
    print(f"\nUsing existing local model: {MODEL_PATH}")
else:
    print("\nLocal model not found; downloading the configured model...")
    try:
        MODEL_PATH = hf_hub_download(
            repo_id=REPO_ID,
            filename=MODEL_FILENAME,
            token=HF_TOKEN
        )
        MODEL_SOURCE = "Hugging Face"
        print(f"Model downloaded to cache: {MODEL_PATH}")
    except Exception as error:
        raise RuntimeError(
            f"Model is unavailable locally and could not be downloaded: {error}"
        ) from error


# ==========================================
# 5. LOAD TRAINED MODEL
# ==========================================

print("\nLoading trained model...")

try:
    model = joblib.load(MODEL_PATH)

    print("RoadSafe 360 model loaded successfully!")

except Exception as error:
    print(f"Model loading failed: {error}")
    raise

model_features = getattr(model, "feature_names_in_", None)
if model_features is not None and list(model_features) != FEATURES:
    raise ValueError(
        "The trained model feature names or order do not match "
        "roadsafe360_metadata.json."
    )
if getattr(model, "n_features_in_", len(FEATURES)) != len(FEATURES):
    raise ValueError(
        "The trained model feature count does not match roadsafe360_metadata.json."
    )


# ==========================================
# 6. INPUT VALIDATION
# ==========================================

# ==========================================
# 7. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():
    if FRONTEND_PATH.exists():
        return FileResponse(FRONTEND_PATH / "index.html")
    return {"project": "RoadSafe 360", "status": "Running"}


# ==========================================
# 8. HEALTH CHECK ENDPOINT
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "model_file": MODEL_FILENAME,
        "model_source": MODEL_SOURCE,
        "sklearn_version": sklearn.__version__
    }


# ==========================================
# 9. ACCIDENT SEVERITY PREDICTION
# ==========================================

@app.post("/predict", response_model=PredictionResponse)
def predict_accident(
    data: AccidentInput,
    db: Connection | None = Depends(get_optional_db),
):

    try:
        input_features = dict(data.features)

        # Check missing features
        missing_features = [
            feature
            for feature in FEATURES
            if feature not in input_features
        ]

        # Check unexpected features
        extra_features = [
            feature
            for feature in input_features
            if feature not in FEATURES
        ]

        # Reject invalid input
        if missing_features or extra_features:

            raise HTTPException(
                status_code=422,
                detail={
                    "message": "Invalid input features",
                    "missing_features": missing_features,
                    "extra_features": extra_features
                }
            )

        numeric_features = {
            "Month", "Day", "Hour", "DayOfWeek", "IsWeekend", "IsRushHour",
            "IsNight", "Start_Lat", "Start_Lng", "Temperature(F)",
            "Wind_Chill(F)", "Humidity(%)", "Pressure(in)", "Visibility(mi)",
            "Wind_Speed(mph)", "Precipitation(in)"
        }
        binary_features = {
            "IsWeekend", "IsRushHour", "IsNight"
        }
        categorical_binary_features = {
            "Amenity", "Bump", "Crossing", "Give_Way", "Junction",
            "No_Exit", "Railway", "Roundabout", "Station", "Stop",
            "Traffic_Calming", "Traffic_Signal", "Turning_Loop"
        }
        value_ranges = {
            "Month": (1, 12),
            "Day": (1, 31),
            "Hour": (0, 23),
            "DayOfWeek": (0, 6),
            "IsWeekend": (0, 1),
            "IsRushHour": (0, 1),
            "IsNight": (0, 1),
            "Start_Lat": (-90, 90),
            "Start_Lng": (-180, 180),
            "Humidity(%)": (0, 100),
            "Visibility(mi)": (0, None),
            "Wind_Speed(mph)": (0, None),
            "Precipitation(in)": (0, None),
        }
        for feature in FEATURES:
            value = input_features[feature]
            if isinstance(value, str):
                value = value.strip() or None
            if value is None:
                input_features[feature] = None
                continue
            if feature in numeric_features:
                try:
                    number = float(value)
                except (TypeError, ValueError):
                    raise HTTPException(
                        status_code=422,
                        detail=f"Feature '{feature}' must be a finite number or null."
                    )
                if not math.isfinite(number):
                    raise HTTPException(
                        status_code=422,
                        detail=f"Feature '{feature}' must be a finite number or null."
                    )
                bounds = value_ranges.get(feature)
                if bounds and (
                    number < bounds[0]
                    or (bounds[1] is not None and number > bounds[1])
                ):
                    raise HTTPException(
                        status_code=422,
                        detail=f"Feature '{feature}' is outside its valid range."
                    )
                if feature in binary_features and number not in (0, 1):
                    raise HTTPException(
                        status_code=422,
                        detail=f"Feature '{feature}' must be 0, 1, or null."
                    )
                input_features[feature] = number
            elif feature in categorical_binary_features:
                normalized = str(value).strip().lower()
                if isinstance(value, (int, float)) and value in (0, 1):
                    normalized = str(int(value))
                if normalized in {"true", "1", "yes", "y"}:
                    input_features[feature] = "True"
                elif normalized in {"false", "0", "no", "n"}:
                    input_features[feature] = "False"
                else:
                    raise HTTPException(
                        status_code=422,
                        detail=f"Feature '{feature}' must be true, false, 1, 0, or null."
                    )
            elif not isinstance(value, str):
                raise HTTPException(
                    status_code=422,
                    detail=f"Feature '{feature}' must be text or null."
                )

        if not any(value is not None for value in input_features.values()):
            raise HTTPException(
                status_code=422,
                detail="Provide at least one known feature value to make a prediction."
            )

        # Arrange features in the correct order
        input_df = pd.DataFrame(
            [input_features],
            columns=FEATURES
        )

        # Predict accident severity
        prediction = model.predict(input_df)

        severity = int(prediction[0])
        class_probabilities = []
        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(input_df)[0]
            class_probabilities = [
                {"class": int(class_value), "probability": float(probability)}
                for class_value, probability in zip(model.classes_, probabilities)
            ]

        response = {
            "project": "RoadSafe 360",
            "prediction": {
                "severity": severity,
                "label": (metadata.get("severity_labels") or {}).get(str(severity)),
                "class_probabilities": class_probabilities,
            },
            "message": (
                f"Predicted accident severity: {severity}"
            )
        }
        history_id = None
        history_saved = False
        history_warning = None
        if data.record_history:
            history_warning = (
                "MySQL is unavailable or not configured; the prediction was returned but not saved."
                if db is None
                else "The prediction was returned, but history could not be saved to MySQL."
            )

        if data.record_history and db is not None:
            try:
                with db.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO prediction_history (
                            input_features,
                            predicted_severity,
                            prediction_probabilities
                        ) VALUES (%s, %s, %s)
                        """,
                        (
                            json.dumps(input_features, allow_nan=False),
                            severity,
                            json.dumps(class_probabilities, allow_nan=False)
                            if class_probabilities
                            else None,
                        ),
                    )
                    history_id = cursor.lastrowid
                db.commit()
                history_saved = True
                history_warning = None
            except (pymysql.MySQLError, TypeError, ValueError):
                rollback_safely(db)
                logger.exception("Prediction succeeded but could not be saved to MySQL.")

        response.update({
            "history_saved": history_saved,
            "history_id": history_id,
            "history_warning": history_warning,
        })
        return response

    except HTTPException:
        raise

    except Exception as error:

        print(f"Prediction error: {error}")

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred during prediction."
        )


# ==========================================
# 10. ANALYTICS AND HOTSPOT ENDPOINTS
# ==========================================

@app.get("/api/dashboard/summary")
def dashboard_summary():
    return get_dashboard_summary()


@app.get("/api/analytics")
def analytics(
    severity: str | None = None,
    state: str | None = None,
    month: int | None = Query(default=None, ge=1, le=12),
    weather: str | None = None,
):
    return get_analytics({
        "severity": severity,
        "state": state,
        "month": month,
        "weather": weather,
    })


@app.get("/api/hotspots")
def hotspots(
    severity: str | None = None,
    state: str | None = None,
):
    return get_hotspots({"severity": severity, "state": state})


@app.get("/api/prediction/sample")
def prediction_sample(
    previous_severity: int | None = Query(default=None, ge=1, le=4),
    previous_sample_id: str | None = None,
):
    return get_prediction_sample(
        model=model,
        features=FEATURES,
        severity_labels=metadata.get("severity_labels", {}),
        previous_severity=previous_severity,
        previous_sample_id=previous_sample_id,
    )


def decode_prediction_history(record: dict) -> dict:
    decoded = dict(record)
    for field in ("input_features", "prediction_probabilities"):
        value = decoded[field]
        if isinstance(value, str):
            decoded[field] = json.loads(value)
    return decoded


@app.get("/api/database/health", response_model=DatabaseHealthRead)
def database_health():
    connection = None
    try:
        connection = get_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseConfigurationError as error:
        raise HTTPException(
            status_code=503,
            detail=f"MySQL is not configured: {error}",
        ) from error
    except pymysql.MySQLError as error:
        logger.exception("MySQL health check failed.")
        raise HTTPException(
            status_code=503,
            detail="MySQL is unavailable. Check the service and local database settings.",
        ) from error
    finally:
        if connection is not None:
            connection.close()
    return {"status": "connected"}


@app.get(
    "/api/predictions/history",
    response_model=list[PredictionHistoryRead],
)
def prediction_history(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Connection = Depends(get_db),
):
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, input_features, predicted_severity,
                       prediction_probabilities, created_at
                FROM prediction_history
                ORDER BY created_at DESC, id DESC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            )
            records = cursor.fetchall()
        return [decode_prediction_history(record) for record in records]
    except (pymysql.MySQLError, ValueError) as error:
        rollback_safely(db)
        logger.exception("Could not retrieve prediction history.")
        raise HTTPException(
            status_code=503,
            detail="Prediction history is unavailable from MySQL.",
        ) from error


@app.get(
    "/api/predictions/history/{history_id}",
    response_model=PredictionHistoryRead,
)
def prediction_history_item(history_id: int, db: Connection = Depends(get_db)):
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, input_features, predicted_severity,
                       prediction_probabilities, created_at
                FROM prediction_history
                WHERE id = %s
                """,
                (history_id,),
            )
            history = cursor.fetchone()
        if history is not None:
            history = decode_prediction_history(history)
    except (pymysql.MySQLError, ValueError) as error:
        rollback_safely(db)
        logger.exception("Could not retrieve prediction history item.")
        raise HTTPException(
            status_code=503,
            detail="Prediction history is unavailable from MySQL.",
        ) from error
    if history is None:
        raise HTTPException(status_code=404, detail="Prediction history record not found.")
    return history


@app.post(
    "/api/emergency-requests",
    response_model=EmergencyRequestRead,
    status_code=201,
)
def create_emergency_request(
    request: EmergencyRequestCreate,
    db: Connection = Depends(get_db),
):
    has_location = request.latitude is not None
    status = "requested" if has_location else "location_unavailable"
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO emergency_requests (
                    latitude, longitude, location_link, status
                ) VALUES (%s, %s, %s, %s)
                """,
                (
                    request.latitude,
                    request.longitude,
                    str(request.location_link) if request.location_link else None,
                    status,
                ),
            )
            emergency_id = cursor.lastrowid
            cursor.execute(
                """
                SELECT id, latitude, longitude, location_link, status, created_at
                FROM emergency_requests
                WHERE id = %s
                """,
                (emergency_id,),
            )
            emergency = cursor.fetchone()
        db.commit()
        return emergency
    except pymysql.MySQLError as error:
        rollback_safely(db)
        logger.exception("Could not save an SOS request.")
        raise HTTPException(
            status_code=503,
            detail="The SOS request could not be saved to MySQL.",
        ) from error


@app.get("/api/feature-settings", response_model=list[FeatureSettingRead])
def feature_settings(db: Connection = Depends(get_db)):
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, feature_name, is_enabled, updated_at
                FROM feature_settings
                ORDER BY feature_name
                """
            )
            return cursor.fetchall()
    except pymysql.MySQLError as error:
        rollback_safely(db)
        logger.exception("Could not retrieve feature settings.")
        raise HTTPException(
            status_code=503,
            detail="Feature settings are unavailable from MySQL.",
        ) from error


# Serve the single-page website from the same FastAPI origin.
FRONTEND_PATH = BASE_DIR / "frontend"
if FRONTEND_PATH.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_PATH / "assets"), name="assets")
    app.mount("/css", StaticFiles(directory=FRONTEND_PATH / "css"), name="css")
    app.mount("/js", StaticFiles(directory=FRONTEND_PATH / "js"), name="js")
