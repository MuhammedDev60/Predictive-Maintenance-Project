# Requirements Gathering

## 1. Stakeholder Analysis

| Stakeholder | What They Need from the System | How the Project Helps |
|---|---|---|
| **Wind Farm Operators / Engineers** | Track how turbines are performing, spot abnormal gearbox temperatures or downtime early, and check what power output a turbine should produce under current wind conditions. | The Plotly/Dash dashboard shows KPIs, power trends, status breakdowns, and a live Random Forest predictor where they can test any sensor reading. |
| **Maintenance Team** | Know which turbines run hotter than the fleet average and when fault windows happen, without getting flooded by false alarms. | SQL queries (`v_high_gearbox_temp_alerts`, `v_turbine_performance`) and the tuned XGBoost fault classifier (`Test F1 = 0.843`, `Precision = 80.3%`, `Recall = 88.6%`) highlight real issues. |
| **Data Science Team / Instructors (DEPI)** | A clean, reproducible workflow from raw CSVs to SQLite, EDA, regression, classification, and a working app. | Organized notebooks (`notebooks/`, `src/Full_Notebook.ipynb`), SQL scripts (`sql/`), saved model (`models/rf_power_model.joblib`), and `dashboard/app.py`. |

## 2. User Stories & Use Cases

- **US1 (Explore Turbine Performance):** As an operator, I want to filter SCADA data by turbine ID (`0, 10, 11, 13, 21`), date range, status (`Normal`, `Service`, `Downtime`, `Other`), and split (`train` / `prediction`) so I can inspect specific turbines or time periods.
- **US2 (Check Fleet KPIs & Charts):** As an engineer, I want to see total readings, active turbines, average power output, average wind speed, average gearbox temperature, and charts for power trend, power by turbine, status breakdown, and wind speed bands.
- **US3 (Compare Regression Models):** As a data science reviewer, I want to compare the 6 regression models (Linear, Ridge, Lasso, Decision Tree, Random Forest, Gradient Boosting) using MAE, Train/Test RMSE, and R² to see why Random Forest was chosen.
- **US4 (Predict Live Power Output):** As an operator, I want to type sensor values (wind speed, temperatures, wind direction, hour, month, status, split) or click **Randomize Real Sample** to get a predicted power output from the saved Random Forest model and compare it to the actual value.
- **US5 (Detect Fault Windows):** As a maintenance engineer, I want classification models (XGBoost, LightGBM, CatBoost, Random Forest, Decision Tree, Neural Network, Logistic Regression) trained on the full 1.19M-row dataset to detect anomaly windows (`is_fault = 1`) while keeping false alarms low.
- **US6 (Query Data with SQL):** As an analyst, I want the cleaned data stored in a relational SQLite database (`sql/wind_turbine.sqlite`) so I can run SQL queries (`sql/analysis_queries.sql`) without reloading huge CSVs every time.
- **US7 (Run Everything in One Place):** As a teammate or grader, I want a single full notebook (`src/Full_Notebook.ipynb`) that works on both Google Colab and a local computer.

## 3. Functional Requirements

### Data & SQL
- **FR1:** Load and merge all 22 Wind Farm A raw event files (`1,196,747` rows) along with `events.csv` and `features.csv`.
- **FR2:** Clean the data: fill the 11 missing `event_description` values with `"Normal"`, rename raw sensor columns to readable names, parse `time_stamp` as datetime, and apply `1.5 * IQR` clipping to `wind_speed` and `power_output`.
- **FR3:** Export cleaned CSVs (`scada_clean.csv`, `events_clean.csv`, `features_clean.csv`, `dic.csv`) and load them into `sql/wind_turbine.sqlite` with 4 tables (`status_types`, `events`, `features`, `scada_readings`) and 3 views.

### Machine Learning
- **FR4:** Engineer features (`temp_diff = gearbox_temp - ambient_temp`, `hour`, `month`, one-hot `status_type_id`, label-encoded `train_test`, plus 6-hour rolling averages for classification).
- **FR5:** Train and evaluate 6 regression models for `power_output` using an 80/20 split and `StandardScaler` fit on training data only, and save the best Random Forest bundle to `models/rf_power_model.joblib`.
- **FR6:** Train and evaluate 8 classification models (XGBoost, LightGBM, CatBoost, Random Forest, Decision Tree, Neural Network, Logistic Regression) on all 1,196,747 rows using `stratify=y` and class weights to handle the 1.38% fault imbalance.

### Dashboard
- **FR7:** Load `data/processed/scada_clean.csv`, `dashboard/regression_results.json`, `dashboard/classification_results.json`, and `models/rf_power_model.joblib` on startup.
- **FR8:** Update all 5 KPI cards and 4 SCADA charts dynamically whenever the user changes any filter.
- **FR9:** Provide a Live Power Output Predictor form with 9 inputs, a **Randomize Real Sample** button, and a **Predict Power Output** button.

## 4. Non-Functional Requirements

- **Usability:** The dashboard should be simple to read on both desktop and smaller screens, with clear labels and no confusing clutter.
- **Performance:** Filtering 1.19M rows in Dash and running a single Random Forest prediction should respond within a second or two on a normal laptop.
- **Portability:** Notebooks must run both locally and on Google Colab (auto-cloning from GitHub if local files are missing), using only standard Python libraries taught in the DEPI track.
- **Data Integrity:** Outliers are clipped instead of deleted so the 10-minute time series stays complete, and `scada_clean.csv` is validated on dashboard startup (checking required columns and valid timestamps).
- **Repository Limits:** Keep large generated files that exceed GitHub's 100 MB limit (like `scada_final.csv`, ~205 MB) out of Git, while keeping `wind_turbine.sqlite` (~78.3 MB) and `scada_clean.csv` (~83 MB) under the 100 MB limit.
