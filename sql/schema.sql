-- Relational SQLite Schema for Wind Farm A SCADA Data
-- Extracted from notebooks/01_data_preparation/Data.ipynb

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS v_high_gearbox_temp_alerts;
DROP VIEW IF EXISTS v_event_thermal_summary;
DROP VIEW IF EXISTS v_turbine_performance;

DROP TABLE IF EXISTS scada_readings;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS features;
DROP TABLE IF EXISTS status_types;

CREATE TABLE status_types (
    status_type_id    INTEGER PRIMARY KEY,
    status_name       TEXT    NOT NULL UNIQUE,
    considered_normal INTEGER NOT NULL CHECK (considered_normal IN (0, 1))
);

CREATE TABLE events (
    event_id          INTEGER PRIMARY KEY,
    event_label       TEXT    NOT NULL CHECK (event_label IN ('normal', 'anomaly')),
    event_start       TEXT    NOT NULL,
    event_start_id    INTEGER NOT NULL,
    event_end         TEXT    NOT NULL,
    event_end_id      INTEGER NOT NULL,
    event_description TEXT    NOT NULL DEFAULT 'Normal'
);

CREATE TABLE features (
    sensor_name     TEXT NOT NULL,
    statistics_type TEXT,
    description     TEXT,
    unit            TEXT,
    is_angle        INTEGER CHECK (is_angle IN (0, 1)),
    is_counter      INTEGER CHECK (is_counter IN (0, 1))
);

CREATE TABLE scada_readings (
    id              INTEGER NOT NULL,
    event_id        INTEGER NOT NULL,
    asset_id        INTEGER NOT NULL,
    time_stamp      TEXT    NOT NULL,
    train_test      TEXT    NOT NULL,
    status_type_id  INTEGER NOT NULL,
    wind_speed      REAL    NOT NULL,
    ambient_temp    REAL    NOT NULL,
    wind_direction  REAL    NOT NULL,
    gearbox_temp    REAL    NOT NULL,
    nacelle_temp    REAL    NOT NULL,
    power_output    REAL    NOT NULL,
    PRIMARY KEY (event_id, id),
    FOREIGN KEY (event_id)       REFERENCES events(event_id),
    FOREIGN KEY (status_type_id) REFERENCES status_types(status_type_id)
);

CREATE INDEX idx_scada_asset_time ON scada_readings(asset_id, time_stamp);
CREATE INDEX idx_scada_status     ON scada_readings(status_type_id);
CREATE INDEX idx_scada_event      ON scada_readings(event_id);

INSERT INTO status_types (status_type_id, status_name, considered_normal) VALUES
    (0, 'Normal',   1),
    (1, 'Derated',  0),
    (2, 'Idling',   1),
    (3, 'Service',  0),
    (4, 'Downtime', 0),
    (5, 'Other',    0);

-- Reusable Views
CREATE VIEW v_turbine_performance AS
SELECT
    asset_id,
    COUNT(*) AS total_readings,
    ROUND(AVG(wind_speed), 2)                    AS avg_wind_speed,
    ROUND(AVG(power_output), 2)                  AS avg_power_output,
    ROUND(MAX(power_output), 2)                  AS max_power_output,
    ROUND(AVG(gearbox_temp), 2)                  AS avg_gearbox_temp,
    ROUND(MAX(gearbox_temp), 2)                  AS max_gearbox_temp,
    ROUND(AVG(gearbox_temp - ambient_temp), 2)   AS avg_temp_diff
FROM scada_readings
GROUP BY asset_id;

CREATE VIEW v_event_thermal_summary AS
SELECT
    e.event_id,
    e.event_label,
    e.event_description,
    COUNT(*) AS total_readings,
    ROUND(AVG(s.ambient_temp), 2) AS avg_ambient_temp,
    ROUND(AVG(s.nacelle_temp), 2) AS avg_nacelle_temp,
    ROUND(AVG(s.gearbox_temp), 2) AS avg_gearbox_temp,
    ROUND(MAX(s.gearbox_temp), 2) AS max_gearbox_temp,
    ROUND(AVG(s.power_output), 2) AS avg_power_output
FROM scada_readings s
INNER JOIN events e ON s.event_id = e.event_id
GROUP BY e.event_id, e.event_label, e.event_description;

CREATE VIEW v_high_gearbox_temp_alerts AS
SELECT
    asset_id,
    COUNT(*) AS high_temp_readings,
    ROUND(AVG(gearbox_temp), 2) AS avg_gearbox_temp,
    ROUND(MAX(gearbox_temp), 2) AS max_gearbox_temp
FROM scada_readings
WHERE gearbox_temp > 60
GROUP BY asset_id
HAVING COUNT(*) >= 100;
