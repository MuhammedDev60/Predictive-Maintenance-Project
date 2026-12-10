# Project Proposal - Wind Turbine Predictive Power & Maintenance

## Project Idea
Wind turbines generate a lot of sensor data every 10 minutes (wind speed, temperatures, power output, status). When a part starts failing, like a gearbox overheating or a turbine dropping into downtime, catching it late costs a lot of money and stops power generation.

In this project, we use SCADA sensor data from Wind Farm A to do two main things:
1. Predict how much power a turbine should be producing based on its sensor readings (Regression).
2. Detect fault windows early before or during an anomaly event (Classification).

We also built an interactive dashboard so an operator can explore the turbines, check model results, and test live power output predictions.

## Dataset
- **Source:** [Wind Turbine SCADA Data for Early Fault Detection (Kaggle)](https://www.kaggle.com/datasets/azizkasimov/wind-turbine-scada-data-for-early-fault-detection)
- **Subset used:** Wind Farm A
- **Size:** 1,196,747 rows across 22 event files (11 anomaly events and 11 normal events)
- **Turbines:** 5 turbines (`0`, `10`, `11`, `13`, `21`)
- **Time range:** October 2013 to September 2023 (10-minute intervals)
- **Main columns used:** `wind_speed`, `ambient_temp`, `wind_direction`, `gearbox_temp`, `nacelle_temp`, `power_output`, `status_type_id`, plus event metadata from `events.csv` and sensor info from `features.csv`.

## Objectives
- Clean and combine all 22 SCADA event CSV files into one usable dataset and store it in a SQLite database.
- Run statistical and visual EDA to understand the power curve, turbine statuses, temperature behavior, and sensor correlations.
- Train and compare 6 regression models to predict `power_output`.
- Train and compare 8 classification models to detect fault windows across the full dataset.
- Save the best regression model and connect it to a Plotly/Dash dashboard where anyone can monitor the farm and run live predictions.

## Scope
**What is included:**
- Data cleaning, null handling, column renaming, and IQR outlier clipping (`Data.ipynb`).
- SQLite database with 4 tables (`status_types`, `events`, `features`, `scada_readings`) and SQL analysis queries.
- Feature engineering (`hour`, `month`, `temp_diff`, and 6-hour rolling averages for classification), encoding, and scaling.
- Regression models: Linear Regression, Ridge, Lasso, Decision Tree, Random Forest, Gradient Boosting.
- Classification models: Logistic Regression, Decision Tree, Random Forest, XGBoost (2 configs), LightGBM, CatBoost, and a Keras Neural Network.
- One full notebook (`src/Full_Notebook.ipynb`) that runs the whole workflow from loading data to saving the model, working on both Google Colab and a local PC.
- Interactive Plotly/Dash web dashboard with regression & classification model comparisons and a live Random Forest power predictor.

**What is out of scope:**
- Wind Farm B and C (we focused on Wind Farm A so we could analyze all 1.19M rows deeply).
- Cloud deployment or live SCADA streaming (the app runs locally on cleaned historical SCADA data).
