# Database Design (SQLite)

The cleaned Wind Farm A dataset is stored in a relational SQLite database at `sql/wind_turbine.sqlite`, defined by `sql/schema.sql` and queried in `sql/analysis_queries.sql`.

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    STATUS_TYPES ||--o{ SCADA_READINGS : "classifies"
    EVENTS ||--o{ SCADA_READINGS : "groups"

    STATUS_TYPES {
        INTEGER status_type_id PK
        TEXT status_name
        INTEGER considered_normal
    }

    EVENTS {
        INTEGER event_id PK
        TEXT event_label
        TEXT event_start
        INTEGER event_start_id
        TEXT event_end
        INTEGER event_end_id
        TEXT event_description
    }

    FEATURES {
        TEXT sensor_name
        TEXT statistics_type
        TEXT description
        TEXT unit
        INTEGER is_angle
        INTEGER is_counter
    }

    SCADA_READINGS {
        INTEGER id PK
        INTEGER event_id PK, FK
        INTEGER asset_id
        TEXT time_stamp
        TEXT train_test
        INTEGER status_type_id FK
        REAL wind_speed
        REAL ambient_temp
        REAL wind_direction
        REAL gearbox_temp
        REAL nacelle_temp
        REAL power_output
    }
```

## 2. Logical & Physical Schema

### `status_types` (6 rows)
Lookup table for turbine operating statuses.
- `status_type_id` (`INTEGER PRIMARY KEY`)
- `status_name` (`TEXT NOT NULL UNIQUE`): `0 = Normal`, `1 = Derated`, `2 = Idling`, `3 = Service`, `4 = Downtime`, `5 = Other`
- `considered_normal` (`INTEGER NOT NULL CHECK (considered_normal IN (0, 1))`)

*(Note: In Wind Farm A readings, statuses `0`, `3`, `4`, and `5` appear in the data.)*

### `events` (22 rows)
Metadata for the 11 normal events and 11 anomaly events.
- `event_id` (`INTEGER PRIMARY KEY`)
- `event_label` (`TEXT NOT NULL CHECK (event_label IN ('normal', 'anomaly'))`)
- `event_start`, `event_end` (`TEXT NOT NULL`)
- `event_start_id`, `event_end_id` (`INTEGER NOT NULL`)
- `event_description` (`TEXT NOT NULL DEFAULT 'Normal'`)

### `features` (54 rows)
Sensor dictionary describing the raw SCADA columns from Kaggle (`sensor_name`, `statistics_type`, `description`, `unit`, `is_angle`, `is_counter`).

### `scada_readings` (1,196,747 rows)
Main time-series table storing 10-minute readings across 5 turbines (`0, 10, 11, 13, 21`).
- **Composite Primary Key:** `(event_id, id)`
- **Foreign Keys:**
  - `event_id` -> `events(event_id)`
  - `status_type_id` -> `status_types(status_type_id)`
- **Indexes (for fast filtering and joins):**
  - `idx_scada_asset_time` on `(asset_id, time_stamp)`
  - `idx_scada_status` on `(status_type_id)`
  - `idx_scada_event` on `(event_id)`

## 3. SQL Views (`sql/schema.sql`)
- `v_turbine_performance`: Per-turbine summary (total readings, avg wind speed, avg/max power output, avg/max gearbox temp, avg `temp_diff`).
- `v_event_thermal_summary`: Per-event average temperatures and power output joined with `events`.
- `v_high_gearbox_temp_alerts`: Turbines with at least 100 readings where `gearbox_temp > 60`.
