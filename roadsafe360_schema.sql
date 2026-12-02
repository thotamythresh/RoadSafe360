CREATE DATABASE IF NOT EXISTS roadsafe360
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE roadsafe360;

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS feature_settings (
  id INT NOT NULL AUTO_INCREMENT,
  feature_name VARCHAR(80) NOT NULL,
  is_enabled BOOLEAN NOT NULL DEFAULT TRUE,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_feature_settings_feature_name (feature_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO feature_settings (feature_name, is_enabled) VALUES
  ('accident_severity_prediction', TRUE),
  ('road_risk_analysis', TRUE),
  ('ambulance_assistance', TRUE),
  ('analytics_dashboard', TRUE),
  ('severity_based_vibration_alerts', TRUE);
