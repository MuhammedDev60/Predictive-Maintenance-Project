# Data Dictionary

Dataset: [Wind Turbine SCADA Data for Early Fault Detection (Wind Farm A)](https://www.kaggle.com/datasets/azizkasimov/wind-turbine-scada-data-for-early-fault-detection/data) — 1,196,747 rows, 5 turbines (`0, 10, 11, 13, 21`), 22 events (`11` normal, `11` anomaly).

---

## 1. `scada_clean.csv` (Table: `scada_readings`)

| Column | Raw Column | Type | Key | Unit | Description |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `id` | `id` | `int` | PK (with `event_id`) | — | Row ID within each event file |
| `event_id` | `event_id` | `int` | PK, FK -> `events.event_id` | — | Event window ID |
| `asset_id` | `asset_id` | `int` | — | — | Wind turbine ID (`0, 10, 11, 13, 21`) |
| `time_stamp` | `time_stamp` | `datetime` | — | — | 10-minute reading timestamp (`YYYY-MM-DD HH:MM:SS`) |
| `train_test` | `train_test` | `string` | — | — | Dataset split label (`train` or `prediction`) |
| `status_type_id` | `status_type_id` | `int` | FK -> `status_types` | — | Turbine operating status code (`0`–`5`) |
| `wind_speed` | `wind_speed_3_avg` | `float` | — | m/s | 10-minute average wind speed (clipped with `1.5 * IQR`) |
| `ambient_temp` | `sensor_0_avg` | `float` | — | °C | Ambient air temperature |
| `wind_direction` | `sensor_1_avg` | `float` | — | degrees | Wind direction (`0`–`360`) |
| `gearbox_temp` | `sensor_11_avg` | `float` | — | °C | Gearbox bearing temperature |
| `nacelle_temp` | `sensor_43_avg` | `float` | — | °C | Nacelle internal temperature |
| `power_output` | `sensor_50` | `float` | — | Wh | Total active power output (regression target, clipped with `1.5 * IQR`) |

---

## 2. `events_clean.csv` (Table: `events`)

| Column | Type | Key | Description |
| :--- | :--- | :---: | :--- |
| `event_id` | `int` | PK | Unique event ID |
| `event_label` | `string` | — | `normal` or `anomaly` |
| `event_start` | `datetime` | — | Event start timestamp |
| `event_start_id` | `int` | — | Row ID where the event starts |
| `event_end` | `datetime` | — | Event end timestamp |
| `event_end_id` | `int` | — | Row ID where the event ends |
| `event_description` | `string` | — | Fault description (missing values filled with `"Normal"`) |

---

## 3. Table: `status_types`

| `status_type_id` (PK) | `status_name` | `considered_normal` | Description |
| :---: | :--- | :---: | :--- |
| `0` | `Normal` | `1` | Normal power generation |
| `1` | `Derated` | `0` | Reduced/curtailed output |
| `2` | `Idling` | `1` | Turbine idling |
| `3` | `Service` | `0` | Maintenance mode |
| `4` | `Downtime` | `0` | Turbine offline / fault shutdown |
| `5` | `Other` | `0` | Other operating state |

---

## 4. `features_clean.csv` (Table: `features`)

| Column | Type | Description |
| :--- | :--- | :--- |
| `sensor_name` | `string` | Raw sensor name |
| `statistics_type` | `string` | Aggregation type (`average`, `minimum`, `maximum`, `std_dev`) |
| `description` | `string` | Sensor meaning |
| `unit` | `string` | Measurement unit |
| `is_angle` | `bool` | Whether the sensor is an angle |
| `is_counter` | `bool` | Whether the sensor is a counter |
