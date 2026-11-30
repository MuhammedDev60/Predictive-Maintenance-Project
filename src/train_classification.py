"""Train and compare fault-detection classification models and save the winner with joblib.

Matches notebooks/03_models/Classification/.
"""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


CLASSIFICATION_FEATURES = [
    "wind_speed", "ambient_temp", "wind_direction", "gearbox_temp",
    "nacelle_temp", "power_output", "hour", "month",
    "day_of_week", "wind_dir_sin", "wind_dir_cos", "temp_diff",
    "nacelle_temp_diff", "power_per_wind",
]


def add_classification_features(df):
    work = df.copy()
    ts = pd.to_datetime(work["time_stamp"])

    work["hour"] = ts.dt.hour
    work["month"] = ts.dt.month
    work["day_of_week"] = ts.dt.dayofweek
    work["wind_dir_sin"] = np.sin(np.deg2rad(work["wind_direction"]))
    work["wind_dir_cos"] = np.cos(np.deg2rad(work["wind_direction"]))
    work["temp_diff"] = work["gearbox_temp"] - work["ambient_temp"]
    work["nacelle_temp_diff"] = work["nacelle_temp"] - work["ambient_temp"]
    work["power_per_wind"] = work["power_output"] / (work["wind_speed"].abs() + 0.1)
    return work


def build_classification_dataset(scada_path="data/processed/scada_clean.csv", events_path="data/processed/events_clean.csv"):
    scada = pd.read_csv(scada_path)
    events = pd.read_csv(events_path)[["event_id", "event_label", "event_start_id", "event_end_id"]]
    events["event_label"] = events["event_label"].astype(str).str.strip().str.lower()

    df = scada.merge(events, on="event_id", how="left")
    is_anomaly = df["event_label"].eq("anomaly")
    in_window = df["id"].ge(df["event_start_id"]) & df["id"].le(df["event_end_id"])
    df["target"] = (is_anomaly & in_window).astype("int8")

    return add_classification_features(df)


def train_classification(model_out="models/fault_classifier.joblib"):
    df = build_classification_dataset()

    split = df["train_test"].astype(str).str.lower().str.strip()
    train_df = df[split == "train"]
    test_df = df[split.isin(["prediction", "test", "testing"])]

    X_train, y_train = train_df[CLASSIFICATION_FEATURES], train_df["target"]
    X_test, y_test = test_df[CLASSIFICATION_FEATURES], test_df["target"]

    models = {
        "Logistic Regression": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)),
        ]),
        "Decision Tree": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("classifier", DecisionTreeClassifier(max_depth=12, min_samples_leaf=50, class_weight="balanced", random_state=42)),
        ]),
        "Random Forest": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("classifier", RandomForestClassifier(
                n_estimators=200, max_depth=18, min_samples_leaf=10,
                max_features="sqrt", class_weight="balanced", n_jobs=-1, random_state=42
            )),
        ]),
    }

    try:
        from xgboost import XGBClassifier
        neg = int((y_train == 0).sum())
        pos = int((y_train == 1).sum())
        if pos > 0:
            models["XGBoost"] = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("classifier", XGBClassifier(
                    n_estimators=400, max_depth=6, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8,
                    objective="binary:logistic", eval_metric="logloss",
                    scale_pos_weight=neg / pos, tree_method="hist", n_jobs=-1, random_state=42
                )),
            ])
    except ImportError:
        print("xgboost not installed; skipping XGBoost.")

    best_f1 = -1.0
    best_model = None
    best_name = ""

    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        proba = model.predict_proba(X_test)[:, 1]

        acc = accuracy_score(y_test, pred)
        prec = precision_score(y_test, pred, zero_division=0)
        rec = recall_score(y_test, pred, zero_division=0)
        f1 = f1_score(y_test, pred, zero_division=0)
        auc = roc_auc_score(y_test, proba) if y_test.nunique() == 2 else float("nan")
        print(f"{name:20s} | Acc: {acc:.3f} | Prec: {prec:.3f} | Rec: {rec:.3f} | F1: {f1:.3f} | ROC-AUC: {auc:.3f}")

        if f1 > best_f1:
            best_f1 = f1
            best_model = model
            best_name = name

    Path(model_out).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_model, model_out, compress=3)
    print(f"\nSaved best classification model ({best_name}, F1={best_f1:.3f}) -> {model_out}")


if __name__ == "__main__":
    train_classification()
