# Project Plan and Team Roles

## Team Members
- **Muhammed Khaled** (`MuhammedDev60`)
- **Mossab Mohamed** (`mossaab300`)
- **Mustafa Magdy** (`mostafamagdy31206-cmyk`)
- **Youmna Ashraf** (`youmnaselimm-ops`)
- **Omar Abou Shady** (`omaraboushady`)

## Task Assignment and Roles

| Member | Main Responsibilities | Deliverables |
|---|---|---|
| **Muhammed Khaled** | Data cleaning, SQLite database setup, feature engineering/encoding/scaling, individual regression models, all fault-detection classification models (XGBoost, LightGBM, CatBoost, NN, RF, DT, LR), dashboard classification integration, full project notebook, repo organization | `Data.ipynb`, `Feature_Encoding_Scaling.ipynb`, `Power_Prediction/` (6 notebooks), `Fault_Classification/` (8 notebooks), `dashboard/classification_results.json`, `src/Full_Notebook.ipynb`, `models/rf_power_model.joblib`, `data/` |
| **Mossab Mohamed** | Interactive Plotly/Dash dashboard design and development, KPI cards, charts, regression model results integration | `dashboard/app.py`, `dashboard/README.md`, `dashboard/regression_results.json`, `dashboard/requirements-dashboard.txt` |
| **Mustafa Magdy** | Exploratory data analysis and visualization, regression models comparison notebook | `notebooks/02_eda/Analysis_and_Visualization/`, `notebooks/03_models/Regression_Comparison/` |
| **Youmna Ashraf** | Key operational insights extraction, SQLite database schema & SQL analysis queries | `notebooks/02_eda/5_Key_Insights/`, `sql/schema.sql`, `sql/analysis_queries.sql`, `sql/wind_turbine.sqlite` |
| **Omar Abou Shady** | Statistical EDA (descriptive stats, distributions, skewness, correlations, group-by analysis), classification models comparison notebook | `notebooks/02_eda/Statistical_EDA/`, `notebooks/03_models/Classification_Comparison/` |

## Project Timeline

| Phase | Dates | Main Tasks | Status |
|---|---|---|---|
| **1. Team & Idea Selection** | Oct 13 - Oct 16, 2026 | Form the 5-person team, pick the Predictive Maintenance topic, find and inspect the Kaggle Wind Farm A dataset | Done |
| **2. Planning & Requirements** | Oct 17 - Oct 23, 2026 | Define problem statement, split roles across the team, review similar SCADA studies, list dashboard and model requirements | Done |
| **3. System & DB Design** | Oct 24 - Nov 6, 2026 | Design the 4-table SQLite schema, plan the data cleaning steps, decide on features, target variables, and dashboard layout | Done |
| **4. Data Prep & EDA** | Nov 7 - Nov 21, 2026 | Merge all 22 CSV files (1.19M rows), handle nulls and outliers, build SQLite DB, run statistical EDA, visual EDA, and 5 key insights | Done |
| **5. Modeling & Dashboard** | Nov 22 - Dec 5, 2026 | Train and compare 6 regression models and 8 classification models, save best RF model, build Dash app with live predictor & model comparisons, build full project notebook, clean up GitHub repo | Done |

## Tools Used
- **Language:** Python 3
- **Data & Math:** Pandas, NumPy
- **Database:** SQLite (`sqlite3`)
- **Visualization & App:** Matplotlib, Seaborn, Plotly, Dash
- **Machine Learning:** Scikit-Learn, XGBoost, LightGBM, CatBoost, TensorFlow/Keras, Joblib
- **Environment & Collaboration:** Google Colab, Jupyter Notebooks, Git, GitHub
