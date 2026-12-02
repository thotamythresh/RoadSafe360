# ROADSAFE 360 MySQL setup

The application uses PyMySQL directly. Historical analytics and hotspot data continue to come from the existing accident CSV; MySQL stores only prediction history, explicit SOS requests, and feature settings.

## 1. Create the database and tables in MySQL Workbench

1. Start the MySQL Server service and connect to it in MySQL Workbench.
2. Open `roadsafe360_schema.sql` from this project using **File > Open SQL Script**.
3. Execute the complete script with the lightning-bolt button. It creates the `roadsafe360` database, its three tables, indexes, constraints, and five default feature settings.
4. Refresh the **Schemas** panel. Expand `roadsafe360 > Tables` and confirm `prediction_history`, `emergency_requests`, and `feature_settings` exist.

The script is safe to run again; `CREATE ... IF NOT EXISTS` and `INSERT IGNORE` preserve existing records and settings.

## 2. Configure the FastAPI connection

From the project directory, copy `.env.example` to `.env`, then set the connection values for your local MySQL account. Do not commit `.env`; it is ignored by `.gitignore`.

The MySQL account used by FastAPI needs access to `roadsafe360`. The first FastAPI startup also creates any missing tables and default feature settings, so the account needs the corresponding table-creation and insert privileges.

## 3. Install and start

In PowerShell:

```powershell
Set-Location 'C:\Users\Hello\Downloads\ROADACCIDENT\ROADACCIDENT\ROADACCIDENT\RoadSafe'
python -m pip install -r requirements.txt
Start-Service MySQL80
uvicorn main:app --reload
```

If MySQL is already running, skip `Start-Service`. The Windows service may require an elevated PowerShell window.

## 4. Verify

Open `http://127.0.0.1:8000/docs` or use a REST client:

- `GET /api/database/health` — verifies the MySQL connection.
- `GET /api/feature-settings` — lists the five initialized settings.
- `POST /predict` — runs the existing model and saves its successful result when MySQL is available.
- `GET /api/predictions/history` and `GET /api/predictions/history/{id}` — retrieve saved prediction records.
- `POST /api/emergency-requests` — records an explicit SOS action. If location permission is unavailable, coordinates are stored as null and the status is `location_unavailable`; this does not dispatch or track an ambulance.

In Workbench, select the `roadsafe360` schema and run:

```sql
SELECT id, predicted_severity, created_at
FROM prediction_history
ORDER BY id DESC;

SELECT id, latitude, longitude, status, created_at
FROM emergency_requests
ORDER BY id DESC;

SELECT feature_name, is_enabled, updated_at
FROM feature_settings
ORDER BY feature_name;
```

No sample application records are inserted by setup. Prediction and SOS rows appear only after those actions are explicitly performed.
