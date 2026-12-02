from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Generator

import pymysql
from dotenv import load_dotenv
from fastapi import HTTPException
from pymysql.connections import Connection
from pymysql.cursors import DictCursor


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
logger = logging.getLogger("roadsafe360.database")

DEFAULT_FEATURES = (
    "accident_severity_prediction",
    "road_risk_analysis",
    "ambulance_assistance",
    "analytics_dashboard",
    "severity_based_vibration_alerts",
)

CREATE_TABLE_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS prediction_history (
      id INT NOT NULL AUTO_INCREMENT,
      input_features JSON NOT NULL,
      predicted_severity TINYINT UNSIGNED NOT NULL,
      prediction_probabilities JSON NULL,
      created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (id),
      KEY ix_prediction_history_predicted_severity (predicted_severity),
      KEY ix_prediction_history_created_at (created_at),
      CONSTRAINT ck_prediction_history_severity
        CHECK (predicted_severity BETWEEN 1 AND 4)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS emergency_requests (
      id INT NOT NULL AUTO_INCREMENT,
      latitude DOUBLE NULL,
      longitude DOUBLE NULL,
      location_link VARCHAR(512) NULL,
      status VARCHAR(40) NOT NULL,
      created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (id),
      KEY ix_emergency_requests_status (status),
      KEY ix_emergency_requests_created_at (created_at),
      CONSTRAINT ck_emergency_requests_coordinate_pair
        CHECK (
          (latitude IS NULL AND longitude IS NULL)
          OR (latitude IS NOT NULL AND longitude IS NOT NULL)
        ),
      CONSTRAINT ck_emergency_requests_latitude
        CHECK (latitude IS NULL OR latitude BETWEEN -90 AND 90),
      CONSTRAINT ck_emergency_requests_longitude
        CHECK (longitude IS NULL OR longitude BETWEEN -180 AND 180)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS feature_settings (
      id INT NOT NULL AUTO_INCREMENT,
      feature_name VARCHAR(80) NOT NULL,
      is_enabled BOOLEAN NOT NULL DEFAULT TRUE,
      updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
      PRIMARY KEY (id),
      UNIQUE KEY uq_feature_settings_feature_name (feature_name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
)


class DatabaseConfigurationError(ValueError):
    """Raised when required MySQL connection settings are missing or invalid."""


def get_connection() -> Connection:
    required_settings = ("MYSQL_HOST", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE")
    missing_settings = [
        name for name in required_settings if os.getenv(name) is None
    ]
    if missing_settings:
        raise DatabaseConfigurationError(
            "Missing MySQL settings: " + ", ".join(missing_settings)
        )

    try:
        port = int(os.getenv("MYSQL_PORT", "3306"))
        connect_timeout = int(os.getenv("MYSQL_CONNECT_TIMEOUT", "5"))
    except ValueError as error:
        raise DatabaseConfigurationError(
            "MYSQL_PORT and MYSQL_CONNECT_TIMEOUT must be integers."
        ) from error

    if not 1 <= port <= 65535:
        raise DatabaseConfigurationError("MYSQL_PORT must be between 1 and 65535.")
    if connect_timeout < 1:
        raise DatabaseConfigurationError("MYSQL_CONNECT_TIMEOUT must be positive.")

    return pymysql.connect(
        host=os.environ["MYSQL_HOST"],
        port=port,
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"],
        charset="utf8mb4",
        cursorclass=DictCursor,
        connect_timeout=connect_timeout,
        autocommit=False,
    )


def rollback_safely(connection: Connection) -> None:
    try:
        connection.rollback()
    except pymysql.MySQLError:
        logger.exception("Could not roll back the failed MySQL transaction.")


def get_db() -> Generator[Connection, None, None]:
    try:
        connection = get_connection()
    except DatabaseConfigurationError as error:
        raise HTTPException(
            status_code=503,
            detail=f"MySQL is not configured: {error}",
        ) from error
    except pymysql.MySQLError as error:
        logger.exception("Could not connect to MySQL.")
        raise HTTPException(
            status_code=503,
            detail="MySQL is unavailable. Check the service and local database settings.",
        ) from error

    try:
        yield connection
    finally:
        connection.close()


def get_optional_db() -> Generator[Connection | None, None, None]:
    try:
        connection = get_connection()
    except DatabaseConfigurationError as error:
        logger.warning("Prediction history is unavailable: %s", error)
        yield None
        return
    except pymysql.MySQLError:
        logger.exception("Prediction history is unavailable because MySQL is unreachable.")
        yield None
        return

    try:
        yield connection
    finally:
        connection.close()


def initialize_database() -> None:
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            for statement in CREATE_TABLE_STATEMENTS:
                cursor.execute(statement)
            cursor.executemany(
                """
                INSERT IGNORE INTO feature_settings (feature_name, is_enabled)
                VALUES (%s, %s)
                """,
                [(feature_name, True) for feature_name in DEFAULT_FEATURES],
            )
        connection.commit()
    except pymysql.MySQLError:
        rollback_safely(connection)
        raise
    finally:
        connection.close()
