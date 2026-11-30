"""Clean raw Wind Farm A SCADA CSVs and build the SQLite database.

Reads data/raw/ (scada.csv, events.csv, features.csv), cleans them, saves to
data/processed/, and builds data/processed/wind_turbine.sqlite using sql/schema.sql.
"""

from pathlib import Path
import sqlite3
import pandas as pd


RENAME_MAP = {
    "wind_speed_3_avg": "wind_speed",
    "sensor_0_avg": "ambient_temp",
    "sensor_1_avg": "wind_direction",
    "sensor_11_avg": "gearbox_temp",
    "sensor_43_avg": "nacelle_temp",
    "sensor_50": "power_output",
}


def clip_iqr(series):
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    return series.clip(q1 - 1.5 * iqr, q3 + 1.5 * iqr)


def clean_data(df, events):
    df = df.copy().rename(columns=RENAME_MAP)
    events = events.copy()

    events["event_description"] = events["event_description"].fillna("Normal")
    df = df.drop_duplicates()

    df["time_stamp"] = pd.to_datetime(df["time_stamp"]).astype(str)
    events["event_start"] = pd.to_datetime(events["event_start"]).astype(str)
    events["event_end"] = pd.to_datetime(events["event_end"]).astype(str)

    df["wind_speed"] = clip_iqr(df["wind_speed"])
    df["power_output"] = clip_iqr(df["power_output"])
    return df, events


def save_to_sqlite(df, events, features, db_path="data/processed/wind_turbine.sqlite"):
    schema_sql = Path("sql/schema.sql").read_text(encoding="utf-8")
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(schema_sql)
        events.to_sql("events", conn, if_exists="append", index=False)
        features.to_sql("features", conn, if_exists="append", index=False)
        df.to_sql("scada_readings", conn, if_exists="append", index=False)
        conn.commit()
    finally:
        conn.close()
    print(f"Saved SQLite database -> {db_path}")


def main():
    df = pd.read_csv("data/raw/scada.csv")
    events = pd.read_csv("data/raw/events.csv")
    features = pd.read_csv("data/raw/features.csv")

    df_clean, events_clean = clean_data(df, events)

    Path("data/processed").mkdir(parents=True, exist_ok=True)
    df_clean.to_csv("data/processed/scada_clean.csv", index=False)
    events_clean.to_csv("data/processed/events_clean.csv", index=False)
    features.to_csv("data/processed/features_clean.csv", index=False)
    print(f"Saved {len(df_clean):,} cleaned rows -> data/processed/scada_clean.csv")

    save_to_sqlite(df_clean, events_clean, features)


if __name__ == "__main__":
    main()
