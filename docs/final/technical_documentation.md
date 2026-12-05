# Technical Documentation

## 1. Project Structure

```text
Predictive-Maintenance-Project/
├── data/
│   ├── raw/                             # Original Wind Farm A CSVs (scada.csv, events.csv, features.csv)
│   ├── processed/                       # Cleaned CSVs (scada_clean.csv, events_clean.csv, features_clean.csv, dic.csv)
│   └── data_dictionary.md               # Column meanings and units
├── src/
│   └── Full_Notebook.ipynb              # Complete pipeline: cleaning, EDA, regression, classification, model export
├── notebooks/
│   ├── 01_data_preparation/             # Data.ipynb & Feature_Encoding_Scaling.ipynb
│   ├── 02_eda/                          # Statistical_EDA, Analysis_and_Visualization, 5_Key_Insights
│   └── 03_models/
│       ├── Power_Prediction/            # 6 individual regression notebooks
│       ├── Regression_Comparison/       # 6-model regression comparison notebook
│       ├── Fault_Classification/        # 8 full-dataset classification notebooks (XGBoost, LightGBM, CatBoost, RF, DT, NN, LR)
│       └── Classification_Comparison/   # 8-model & Top-5 classification comparison notebook
├── presentation/
│   ├── Predictive_Maintenance_Final_v2.pptx
│   └── Predictive_Maintenance_Final_v2.pdf
├── sql/                                 # SQLite schema and analysis queries
├── dashboard/
│   ├── app.py                           # Plotly/Dash app + live power predictor
│   ├── regression_results.json          # Regression benchmark numbers (6 models)
│   ├── classification_results.json      # Fault detection benchmark numbers (8 models)
│   ├── requirements-dashboard.txt       # Dashboard dependencies
│   └── README.md
├── docs/                                # planning/, requirements/, design/, final/
└── README.md
```

## 2. Database Design (SQLite)

The cleaned data is stored in a SQLite database (`wind_turbine.sqlite`) with 4 tables:

1. **`status_types`**: Lookup table for turbine operating states.
   - Columns: `status_type_id` (PK), `status_name`, `considered_normal`
   - Values present in Wind Farm A data: `0 = Normal`, `3 = Service`, `4 = Downtime`, `5 = Other`.
2. **`events`**: Metadata for the 22 events (11 anomaly, 11 normal).
   - Columns: `event_id` (PK), `event_label`, `event_start`, `event_start_id`, `event_end`, `event_end_id`, `event_description`
3. **`features`**: Sensor dictionary from Kaggle.
   - Columns: `sensor_name`, `statistics_type`, `description`, `unit`, `is_angle`, `is_counter`
4. **`scada_readings`**: Main fact table (`1,196,747` rows).
   - Columns: `id`, `event_id` (FK -> `events`), `asset_id`, `time_stamp`, `train_test`, `status_type_id` (FK -> `status_types`), `wind_speed`, `ambient_temp`, `wind_direction`, `gearbox_temp`, `nacelle_temp`, `power_output`

## 3. Data Preparation Pipeline
- **Loading:** Merged all 22 Wind Farm A event files into 1,196,747 rows.
- **Missing values:** `0` nulls in SCADA sensor columns. `11` nulls in `events.csv` (`event_description` for normal events) were filled with `"Normal"`.
- **Duplicates:** Checked and confirmed `0` duplicate rows.
- **Renaming:** Renamed raw Kaggle sensor IDs to readable names (`wind_speed_3_avg` -> `wind_speed`, `sensor_0_avg` -> `ambient_temp`, `sensor_1_avg` -> `wind_direction`, `sensor_11_avg` -> `gearbox_temp`, `sensor_43_avg` -> `nacelle_temp`, `sensor_50` -> `power_output`).
- **Outliers:** Applied `1.5 * IQR` clipping to `wind_speed` and `power_output` so extreme spikes do not distort models while keeping all timestamps intact.

## 4. Machine Learning Models

### A. Power Output Prediction (Regression)
- **Target:** `power_output` (Watts)
- **Features:** `wind_speed`, `ambient_temp`, `wind_direction`, `gearbox_temp`, `nacelle_temp`, `temp_diff` (`gearbox_temp - ambient_temp`), `hour`, `month`, one-hot encoded `status_type_id`, label-encoded `train_test`.
- **Split & Scaling:** 80/20 train/test split (`random_state=42`). `StandardScaler` fit on `X_train` only and applied to `X_test`.

| Model | Main Settings | MAE (W) | Test RMSE (W) | Train RMSE (W) | Test R² |
|---|---|---:|---:|---:|---:|
| **Random Forest (Best)** | `n_estimators=50, max_depth=12, random_state=42` | 4,127 | 8,676 | 7,863 | **0.994** |
| Decision Tree | `max_depth=12, random_state=42` | 4,273 | 9,424 | 8,451 | 0.993 |
| Gradient Boosting | `n_estimators=100, max_depth=5, lr=0.1, subsample=0.8` | 4,471 | 9,965 | 9,573 | 0.992 |
| Linear Regression | Default | 31,819 | 43,446 | 43,064 | 0.854 |
| Ridge | `alpha=1.0` | 31,819 | 43,446 | 43,064 | 0.854 |
| Lasso | `alpha=1.0` | 31,819 | 43,446 | 43,064 | 0.854 |

- **Model Export:** The best Random Forest model, its fitted `StandardScaler`, `num_cols`, and `feature_cols` are saved together in `models/rf_power_model.joblib` using `joblib.dump`.

### B. Fault Detection (Classification)
- **Target (`is_fault`):** `1` if `event_label == "anomaly"` and `event_start_id <= id <= event_end_id`, otherwise `0`.
  - Total rows: `1,196,747` (`16,567` fault rows = `1.38%`, `1,180,180` normal rows = `98.62%`).
- **Features:** Raw sensors (`wind_speed`, `ambient_temp`, `wind_direction`, `gearbox_temp`, `nacelle_temp`, `power_output`, `temp_diff`), `hour`, one-hot `status_type_id`, plus 6-hour rolling averages (`rolling(36, min_periods=1).mean()` per `event_id`) for `wind_speed`, `gearbox_temp`, `nacelle_temp`, `power_output`, and `temp_diff`.
  - `month` and `day_of_week` were dropped so trees cannot memorize event dates.
- **Split & Scaling:** 80/20 stratified split (`stratify=y, random_state=42`). `StandardScaler` fit on `X_train` only.

| Model | Main Settings | Precision | Recall | Test F1 | Train F1 | Gap |
|---|---|---:|---:|---:|---:|---:|
| **XGBoost (600t, d12, w5) ★** | `n_estimators=600, max_depth=12, lr=0.1, scale_pos_weight=5, th=0.15` | **80.3%** | **88.6%** | **0.843** | 0.923 | **+0.081** |
| XGBoost (400t, d12, w10) | `n_estimators=400, max_depth=12, lr=0.1, scale_pos_weight=10, th=0.30` | 79.9% | 85.9% | 0.828 | 0.920 | +0.093 |
| LightGBM | `n_estimators=500, num_leaves=127, lr=0.05, scale_pos_weight=5` | 78.8% | 68.9% | 0.735 | 0.898 | +0.163 |
| CatBoost | `iterations=1000, depth=8, lr=0.08, scale_pos_weight=10` | 63.4% | 76.0% | 0.692 | 0.801 | +0.110 |
| Random Forest | `n_estimators=50, max_depth=16, class_weight={0:1, 1:10}` | 71.7% | 42.3% | 0.533 | 0.654 | +0.121 |
| Decision Tree | `max_depth=16, class_weight={0:1, 1:10}` | 28.5% | 61.8% | 0.390 | 0.459 | +0.069 |
| Neural Network | `Keras Sequential 128-64-32, Dropout(0.2), class_weight={0:1, 1:10}` | 31.6% | 39.1% | 0.349 | 0.362 | +0.013 |
| Logistic Regression | `class_weight="balanced"` | 3.1% | 72.4% | 0.060 | 0.061 | +0.001 |

## 5. Dashboard Architecture (`dashboard/app.py`)
- Built with **Plotly** and **Dash**.
- Loads `data/processed/scada_clean.csv` once on startup for fast filtering and charts.
- Loads `dashboard/regression_results.json` (6 regression models) and `dashboard/classification_results.json` (8 fault-detection models + Top 5 charts).
- Loads `models/rf_power_model.joblib` once on startup for the Live Power Output Predictor.
- Uses Dash callbacks (`@app.callback`) and `dcc.Store` to handle turbine/status filters, the "Randomize Real Sample" button, and live model inference.
