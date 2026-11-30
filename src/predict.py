"""Load saved joblib models and run predictions on a sample SCADA reading."""

from pathlib import Path
import sys
import joblib
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.train_regression import NUM_COLS, add_regression_features
from src.train_classification import CLASSIFICATION_FEATURES, add_classification_features


def predict_power(reading, model_path="models/random_forest_regression.joblib"):
    saved = joblib.load(model_path)
    X = add_regression_features(pd.DataFrame([reading]))
    X[NUM_COLS] = saved["scaler"].transform(X[NUM_COLS])
    return float(saved["model"].predict(X)[0])


def predict_fault(reading, model_path="models/fault_classifier.joblib"):
    model = joblib.load(model_path)
    X = add_classification_features(pd.DataFrame([reading]))[CLASSIFICATION_FEATURES]
    label = int(model.predict(X)[0])
    prob = float(model.predict_proba(X)[0, 1])
    return {"fault": label, "fault_probability": round(prob, 4)}


if __name__ == "__main__":
    sample = {
        "time_stamp": "2022-07-15 14:30:00",
        "status_type_id": 0,
        "wind_speed": 8.5,
        "ambient_temp": 18.2,
        "wind_direction": 210.0,
        "gearbox_temp": 52.0,
        "nacelle_temp": 28.5,
        "power_output": 145000.0,
    }
    if Path("models/random_forest_regression.joblib").is_file():
        print(f"Predicted power output: {predict_power(sample):,.0f} Wh")
    if Path("models/fault_classifier.joblib").is_file():
        print("Fault prediction:", predict_fault(sample))
