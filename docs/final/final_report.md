# Final Project Report

## 1. Project Summary
Our graduation project is a **Predictive Power & Maintenance** system for wind turbines using real SCADA sensor data from **Wind Farm A** (1,196,747 rows, 5 turbines, 22 events over 10 years).

We covered the full data science workflow we learned in DEPI:
- Cleaned and merged 22 raw CSV files and loaded them into a 4-table SQLite database.
- Ran statistical and visual EDA to understand the turbine power curve, status behavior, and temperature differences.
- Trained and compared 6 regression models to predict turbine `power_output`.
- Trained and compared 8 fault-detection classification models on all 1.19M rows (3 baseline models + 5 new boosting/neural-network models).
- Connected the best Random Forest regression model (`models/rf_power_model.joblib`) and both the 6-model regression and 8-model classification benchmarks to an interactive Plotly/Dash dashboard with a live power predictor.

## 2. Key EDA Findings
- **Non-linear Power Curve:** Power output does not grow in a straight line with wind speed. It stays near 0 at very low wind, rises steeply between ~4 and 12 m/s, and flattens out at high wind speeds. This is why tree models beat linear regression by a wide margin.
- **Operating Status Impact:** `status_type_id = 0` (Normal) produces the bulk of power. `status_type_id = 4` (Downtime) appears in 12.1% of fault-window rows compared to only 1.0% of normal rows, making it the single strongest signal for fault classification.
- **Thermal Stress:** `temp_diff` (`gearbox_temp - ambient_temp`) gives a cleaner picture of gearbox heating than raw gearbox temperature alone because it removes outside weather changes.

## 3. Final Model Results

### Power Output Prediction (Regression)
- **Best model:** Random Forest (`R² = 0.994`, `RMSE = 8,676 W`, `MAE = 4,127 W`).
- Decision Tree (`R² = 0.993`) and Gradient Boosting (`R² = 0.992`) were close behind.
- Linear Regression, Ridge, and Lasso all stopped at `R² = 0.854` (`RMSE = 43,446 W`) because they cannot fit the S-shaped power curve.

### Fault Detection (Classification — 8 Models)
All 8 models were evaluated on the exact same 80/20 stratified split (`239,350` unseen test rows, `3,313` fault rows) using 19 engineered features:
- **Best model:** **XGBoost (`n_estimators=600, max_depth=12, lr=0.1, scale_pos_weight=5, th=0.15`)** — **Test F1 = `0.843`**, **Recall = `88.6%`**, **Precision = `80.3%`**, and the lowest Train–Test gap among the Top 5 (**`+0.081`**).
- **Runner-up:** **XGBoost (`n_estimators=400, max_depth=12, lr=0.1, scale_pos_weight=10, th=0.30`)** — **Test F1 = `0.828`** (`79.9%` precision, `85.9%` recall, `+0.093` gap; `0.801` at default `0.50` cutoff).
- **Other Top-5 models:** **LightGBM** (`F1 = 0.735`, `78.8%` prec., `68.9%` rec.), **CatBoost** (`F1 = 0.692`, `63.4%` prec., `76.0%` rec.), and **Random Forest** (`F1 = 0.533`, `71.7%` prec., `42.3%` rec.).
- **Remaining baselines:** **Decision Tree** (`F1 = 0.390`), **Neural Network (Keras 128-64-32)** (`F1 = 0.349`), and **Logistic Regression (balanced)** (`F1 = 0.060`, `3.1%` precision).

## 4. Challenges We Ran Into and How We Solved Them
1. **False alarms in our first classification test:**
   - At first, we tested classification only on the 50,593 rows labeled `train_test == "prediction"`. The F1 score looked great (`0.802`), but when we ran that model on the other 1.14 million normal rows, it fired over 310,000 false alarms (precision dropped to `0.009`).
   - **Fix:** We trained and evaluated on all 1,196,747 rows with a stratified 80/20 split so the model sees the real ratio of normal vs fault data.
2. **Low fault F1 on single 10-minute snapshots:**
   - Looking at one 10-minute reading by itself makes it hard to tell if a turbine is actually overheating or just having a normal spike.
   - **Fix:** Added 6-hour rolling averages (`rolling(36, min_periods=1).mean()` per event) for the main sensors. That lifted Random Forest F1 from `0.430` to `0.555` and Precision from `0.548` to `0.671`.
3. **Class imbalance (`1.38%` faults) & SMOTE test:**
   - Default `1:1` weights missed too many faults, `class_weight="balanced"` (`1:71`) caused too many false alarms, and full 50/50 SMOTE hurt precision badly.
   - **Fix:** Kept real data, used moderate class weights (`scale_pos_weight=5` in XGBoost), and tuned the probability cutoff to `0.15` — lifting Test F1 from `0.533` (Random Forest) to **`0.843`** while shrinking the train–test gap to **`+0.081`**.
4. **Preventing date memorization:**
   - Keeping `month` and `day_of_week` let tree models memorize when the 11 anomaly events happened instead of learning from sensors, so we dropped those columns from classification.

## 5. Limitations and Future Work
- **Only 11 anomaly events:** Even though there are 1.19M rows, all fault rows come from 11 anomaly events across 5 turbines. Adding Wind Farm B and Wind Farm C would give more fault types and better generalization.
- **Random split vs event-level split:** With only 11 anomaly events, a stratified row split measures how well the model recognizes fault patterns in this farm, whereas testing on completely unseen turbines or future years would need more events.
- **Dashboard predictor:** Right now the live predictor in the dashboard runs the Random Forest regression model (`power_output`). A next step would be adding a second tab for live fault probability using the saved classification model.

## 6. Presentation Outline (for Dec 4 Defense)
1. **Title & Team:** Project name, 5 team members, and each member's role.
2. **Problem & Dataset:** Why predictive maintenance matters for wind farms + Wind Farm A stats (1.19M rows, 5 turbines, 22 events).
3. **Data Cleaning & SQLite DB:** Handling nulls, renaming sensors, IQR clipping (Before vs After boxplots), and the 4-table SQLite schema.
4. **EDA & 5 Key Insights:** Power curve, status breakdown, gearbox temperature difference, correlation heatmap.
5. **Regression Results:** 6-model comparison table + why Random Forest (`R² = 0.994`) beat linear models (`R² = 0.854`).
6. **Classification Journey & Results:** Showing the progression from `0.018` (50k subset trap) → `0.060` (Logistic Regression) → `0.533` (6h rolling + RF) → **`0.843` F1** (Tuned XGBoost `600t, d12, w5`) across all 8 tested models.
7. **Live Demo:** Walkthrough of the Plotly/Dash dashboard and testing the Live Power Output Predictor with a real randomized sample.
8. **Limitations & Q&A.**
