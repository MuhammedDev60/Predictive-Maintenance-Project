# Wind Turbine Power Output Prediction (Regression)

## 1. Problem Definition
* **Goal:** Predict wind turbine electrical power output based on real-time SCADA sensor readings and operational status.
* **Problem Type:** Supervised Regression.
* **Target Variable:** `power_output` (originally `sensor_50`, measured in Watts, ranging from `-5,367` to `371,256`).
* **Main Evaluation Metric:** **RMSE** (Root Mean Squared Error), as it penalizes large prediction errors in the same unit as power output. **MAE** and **$R^2$** are tracked alongside it for interpretability.

---

## 2. Dataset & Preprocessing
* **Source:** Wind Farm A SCADA Dataset (`azizkasimov/wind-turbine-scada-data-for-early-fault-detection`) — **1,196,747 rows** across 22 event files.
* **Cleaning:**
  * Zero missing values or duplicate rows in the SCADA sensor data; missing `event_description` values filled with `"Normal"`.
  * Applied IQR clipping (`1.5 × IQR`) to `wind_speed` and `power_output` to cap extreme sensor outliers.
* **Feature Engineering:**
  * Extracted time features: `hour`, `month`, `day_of_week`.
  * Created thermal differentials: `temp_diff` (`gearbox_temp - ambient_temp`) and `nacelle_temp_diff` (`nacelle_temp - ambient_temp`).
  * Cyclical encoding for wind angle: `wind_dir_sin` and `wind_dir_cos`.
  * One-hot encoded turbine operational state (`status_name`).
* **Leakage Prevention:** Dropped `power_per_wind` (derived directly from the target) as well as IDs, timestamps, and anomaly labels (`id`, `event_id`, `asset_id`, `time_stamp`, `train_test_train`, `event_label`, `status_type_id`).

---

## 3. Train/Test Split & Baseline
* **Split:** Standardized **80/20** train/test split (`random_state=42`) across all 6 models.
* **Scaling:** `StandardScaler` fit strictly on `X_train` and applied to `X_test` (`wind_speed`, `ambient_temp`, `wind_direction`, `gearbox_temp`, `nacelle_temp`, `temp_diff`) to prevent data leakage.
* **Baseline Model:** Ordinary Least Squares **Linear Regression**, which established a baseline of **43,446 RMSE** and **0.854 $R^2$**.

---

## 4. Model Comparison

| Model | Key Hyperparameters | MAE | RMSE | $R^2$ | Train RMSE |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Random Forest** *(Winner)* | `n_estimators=50, max_depth=12, n_jobs=-1` | **4,127** | **8,676** | **0.994** | **7,863** |
| **Decision Tree** | `max_depth=12` | 4,273 | 9,424 | 0.993 | 8,451 |
| **Gradient Boosting** | `n_estimators=100, max_depth=5, lr=0.1, subsample=0.8` | 4,471 | 9,965 | 0.992 | 9,573 |
| **Ridge Regression** | `alpha=1.0` | 31,819 | 43,446 | 0.854 | — |
| **Linear Regression** *(Baseline)* | Default | 31,819 | 43,446 | 0.854 | — |
| **Lasso Regression** | `alpha=1.0` | 31,819 | 43,446 | 0.854 | — |

---

## 5. Hyperparameter Tuning & Fixes

### Decision Tree — Fixing Overfitting
* **Initial Test (`max_depth=24`):** Achieved `0.997` $R^2$ and `5,968` Test RMSE, but Train RMSE was `2,346` (over 2.5× gap), indicating heavy memorization of 10-minute sensor intervals.
* **Fix (`max_depth=12`):** Reduced depth to 12. Train RMSE (`8,451`) and Test RMSE (`9,424`) aligned closely, eliminating overfitting while keeping $R^2$ at `0.993`.

### Gradient Boosting — Fixing Underfitting
* **Initial Test (`n_estimators=50, max_depth=3, subsample=0.5`):** Underfit the 1.19M-row dataset, yielding `12,690` RMSE and `0.988` $R^2$.
* **Fix (`n_estimators=100, max_depth=5, subsample=0.8`):** Increased tree count, depth, and sample size, dropping RMSE by ~21% down to `9,965` (`0.992` $R^2$) with minimal train/test gap (`9,573` vs `9,965`).

---

## 6. Key Findings
* **Non-Linear Physics:** Linear, Ridge, and Lasso all plateaued at the exact same `0.854` $R^2$ and `43,446` RMSE. Regularization didn't help because the bottleneck is **underfitting**, not overfitting—a straight line cannot capture a wind turbine's S-shaped power curve or zero-output idling states.
* **Tree Ensembles Dominate:** Switching to tree-based models cut RMSE by **~80%** (from `43,446` down to `8,676`).
* **Training Speed vs. Accuracy:** Standard `GradientBoostingRegressor` was the slowest model because it builds trees sequentially on a single CPU core, whereas `RandomForestRegressor` leveraged parallel processing (`n_jobs=-1`) to achieve the lowest error (`8,676` RMSE, ~8% lower error than a single Decision Tree) with almost no overfitting (`7,863` Train vs `8,676` Test).