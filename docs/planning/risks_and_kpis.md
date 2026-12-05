# Risks and KPIs

## Risks and How We Handled Them

| Risk | Why It Matters | How We Handled It |
|---|---|---|
| **Large dataset size (1.19M rows)** | Raw SCADA files and engineered CSVs are big (over 80 MB raw, ~205 MB after scaling), which can crash RAM on Colab or hit GitHub's 100 MB file limit. | Kept only the needed sensor columns, kept `scada_final.csv` out of GitHub (generated inside the notebooks), and capped tree depth (`max_depth=12` / `16`, `n_estimators=50`) so models train fast without running out of memory. |
| **Extreme sensor outliers** | Wind speed and power output had extreme spikes that throw off averages and linear regression. | Used IQR clipping (`1.5 * IQR`) instead of dropping rows, so we kept the full time series without losing timestamps. |
| **Severe class imbalance in faults (1.38% fault vs 98.62% normal)** | A default classifier can just predict "Normal" all the time and still get ~98.6% accuracy while missing almost every fault. | Evaluated with Precision, Recall, and F1-Score instead of relying on accuracy alone, and used `class_weight={0: 1, 1: 10}` so missing a fault is penalized 10x more than a false alarm. |
| **False alarms when testing on full normal data** | At first, training classification only on the 50K `prediction` subset looked good on that slice (F1 = 0.80), but when tested on the other 1.14M normal rows it produced 310,000+ false alarms. | Switched to training and testing on all 1,196,747 rows with `stratify=y` and added 6-hour rolling averages (`rolling(36).mean()`), which kept false alarms low while raising Random Forest F1 from 0.430 to 0.555. |
| **Date memorization (data leakage in classification)** | Including `month` and `day_of_week` let tree models memorize the exact dates of the 11 anomaly events instead of learning sensor patterns. | Dropped `month` and `day_of_week` from the classification features and kept only real sensor readings, status, and rolling averages. |
| **Path issues between Google Colab and local PC** | Teammates run notebooks on both Colab and local laptops, so hardcoded paths break. | Added a loader cell at the top of the notebooks that checks if `data/processed/scada_clean.csv` exists locally and clones the GitHub repo automatically if it is running in Colab. |

## Project KPIs (Success Metrics)

### 1. Data Quality
- **0 missing values** left in all cleaned tables (`scada_clean.csv`, `events_clean.csv`).
- **0 duplicate rows** in the merged 1,196,747-row SCADA dataset.
- **100% of rows preserved** after IQR clipping (no broken time series).

### 2. Regression Model (Power Output Prediction)
- **Target:** R² >= 0.95 and low RMSE compared to the linear baseline.
- **Achieved (Random Forest):** Test **R² = 0.994**, Test **RMSE = 8,676 W**, **MAE = 4,127 W** (compared to Linear Regression baseline R² = 0.854, RMSE = 43,446 W).

### 3. Classification Model (Fault Detection)
- **Target:** Catch faults across the full 1.19M-row dataset without flooding operators with false alarms (much higher F1 than a simple linear baseline).
- **Achieved (Random Forest with 6h rolling features):** Test **Accuracy = 0.989**, **Precision = 0.671**, **Recall = 0.473**, **F1 = 0.555** (compared to Logistic Regression F1 = 0.060).

### 4. Dashboard & Usability
- Dashboard loads all 1.19M cleaned rows locally and updates charts smoothly when filtering by turbine or status.
- Live Power Output Predictor returns a prediction instantly for any custom input or randomized real sample from the dataset.
