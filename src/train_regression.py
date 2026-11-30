"""Train and compare the 6 power-output regression models and save the winner with joblib.

Matches notebooks/03_models/Power_Prediction/ and Regression_Comparison/.
"""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor


STATUS_NAMES = {
    0: "Normal", 1: "Derated", 2: "Idling",
    3: "Service", 4: "Downtime", 5: "Other",
}

NUM_COLS = [
    "wind_speed", "ambient_temp", "wind_direction",
    "gearbox_temp", "nacelle_temp", "temp_diff",
]

FEATURE_COLS = [
    "wind_speed", "ambient_temp", "wind_direction", "gearbox_temp", "nacelle_temp",
    "hour", "month", "day_of_week", "temp_diff", "nacelle_temp_diff",
    "wind_dir_sin", "wind_dir_cos",
    "status_name_Downtime", "status_name_Idling", "status_name_Normal",
    "status_name_Other", "status_name_Service",
]


def add_regression_features(df):
    work = df.copy()
    ts = pd.to_datetime(work["time_stamp"])

    work["hour"] = ts.dt.hour
    work["month"] = ts.dt.month
    work["day_of_week"] = ts.dt.dayofweek

    work["temp_diff"] = work["gearbox_temp"] - work["ambient_temp"]
    work["nacelle_temp_diff"] = work["nacelle_temp"] - work["ambient_temp"]

    work["wind_dir_sin"] = np.sin(np.deg2rad(work["wind_direction"]))
    work["wind_dir_cos"] = np.cos(np.deg2rad(work["wind_direction"]))

    status = work["status_type_id"].map(STATUS_NAMES).fillna("Other")
    for name in ["Downtime", "Idling", "Normal", "Other", "Service"]:
        work[f"status_name_{name}"] = (status == name).astype(int)

    # Excludes target, power_per_wind (leakage), IDs, timestamps, and labels
    return work[FEATURE_COLS]


def train_regression(data_path="data/processed/scada_clean.csv", model_out="models/random_forest_regression.joblib"):
    df = pd.read_csv(data_path)
    X = add_regression_features(df)
    y = df["power_output"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_s = X_train.copy()
    X_test_s = X_test.copy()
    X_train_s[NUM_COLS] = scaler.fit_transform(X_train[NUM_COLS])
    X_test_s[NUM_COLS] = scaler.transform(X_test[NUM_COLS])

    models = {
        "Linear Regression": LinearRegression(),
        "Ridge Regression": Ridge(alpha=1.0),
        "Lasso Regression": Lasso(alpha=1.0, max_iter=5000),
        "Decision Tree": DecisionTreeRegressor(max_depth=12, random_state=42),
        "Random Forest": RandomForestRegressor(n_estimators=50, max_depth=12, n_jobs=-1, random_state=42),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=100, max_depth=5, learning_rate=0.1, subsample=0.8, random_state=42
        ),
    }

    best_rmse = float("inf")
    best_model = None
    best_name = ""

    for name, model in models.items():
        model.fit(X_train_s, y_train)
        pred_test = model.predict(X_test_s)
        pred_train = model.predict(X_train_s)

        mae = mean_absolute_error(y_test, pred_test)
        rmse = root_mean_squared_error(y_test, pred_test)
        train_rmse = root_mean_squared_error(y_train, pred_train)
        r2 = r2_score(y_test, pred_test)
        print(f"{name:18s} | MAE: {mae:8,.0f} | RMSE: {rmse:8,.0f} | Train RMSE: {train_rmse:8,.0f} | R2: {r2:.3f}")

        if rmse < best_rmse:
            best_rmse = rmse
            best_model = model
            best_name = name

    Path(model_out).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"scaler": scaler, "model": best_model, "name": best_name}, model_out, compress=3)
    print(f"\nSaved best regression model ({best_name}) -> {model_out}")


if __name__ == "__main__":
    train_regression()
