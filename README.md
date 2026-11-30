# Predictive-Maintenance-Project
Data: https://www.kaggle.com/datasets/azizkasimov/wind-turbine-scada-data-for-early-fault-detection/data

```
Team Members:
Muhammed Khaled
Mossab Mohamed
Mustafa Magdy
Youmna Ashraf
Omar Abou Shady
```
## Project Structure

```text
Predictive-Maintenance-Project/
├── data/
│   ├── raw/                        # scada.csv, events.csv, features.csv
│   ├── processed/                  # scada_clean.csv, events_clean.csv, features_clean.csv, dic.csv
│   └── data_dictionary.md
├── sql/
│   ├── schema.sql                  # 4 SQLite tables + indexes + 3 views
│   ├── analysis_queries.sql        # 12 SQL analysis queries
│   └── wind_turbine.sqlite         # Pre-built SQLite database
├── notebooks/
│   ├── 01_data_preparation/        # Data.ipynb, Feature_Encoding_Scaling.ipynb
│   ├── 02_eda/                     # Statistical_EDA, Analysis_and_Visualization, 5_Key_Insights
│   └── 03_models/
│       ├── Power_Prediction/       # 6 regression notebooks
│       ├── Regression_Comparison/  # Comparison of all 6 regression models
│       └── Models_Classification/  # Logistic Regression, Decision Tree, Random Forest + comparison
├── src/
│   └── Full_Notebook.ipynb         # Full pipeline (cleaning -> EDA -> regression -> classification)
├── dashboard/
│   ├── app.py                      # Plotly/Dash monitoring dashboard
│   ├── regression_results.json     # Benchmark metrics for the 6 regression models
│   └── requirements-dashboard.txt
└── docs/                           # Planning, literature review, and final docs
```

---

## 1. What You Need & Library Versions

- **Python 3.10+** (if running on your own computer)
- **Git** (optional, to clone the repository)
- **Google account** (if you just want to run the notebooks on Google Colab without installing anything locally)

### Libraries & Versions Used
Tested with the following versions:

| Library | Version Used | Required Spec (`dashboard/requirements-dashboard.txt`) | Used In |
|---|---|---|---|
| `pandas` | `3.1.1` | `>=2.0,<3` (or `3.x`) | Notebooks & Dashboard |
| `numpy` | `2.4.6` | — | Notebooks & Dashboard |
| `scikit-learn` | `1.9.1` | `>=1.3,<2` | Regression & Classification Models |
| `matplotlib` | `3.11.2` | — | Notebooks (EDA & model charts) |
| `seaborn` | `0.13.2` | — | Notebooks (boxplots, heatmaps, barplots) |
| `plotly` | `7.2.0` | `>=5.0,<7` (or `7.x`) | Interactive Dashboard |
| `dash` | `4.5.2` | `>=2.0,<5` | Interactive Dashboard |
| `sqlite3` | Python Built-in | — | Database queries (`sql/wind_turbine.sqlite`) |

---

## 2. Running the Notebooks

### Option A: Google Colab (Easiest)
1. Go to the GitHub repo: `https://github.com/MuhammedDev60/Predictive-Maintenance-Project`
2. Open `src/Full_Notebook.ipynb` (or any individual notebook under `notebooks/03_models/`) in Google Colab.
3. Click **Runtime -> Run all**.
4. The first cell checks if the `data/` folder exists locally. Since Colab starts empty, it automatically clones the repo and loads the files from `data/raw/` and `data/processed/`. No manual uploads needed.

### Option B: On Your Own Computer
1. Clone the repository and open the project folder:
   ```bash
   git clone https://github.com/MuhammedDev60/Predictive-Maintenance-Project.git
   cd Predictive-Maintenance-Project
   ```
2. Create and activate a virtual environment (Windows PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(macOS / Linux: `python3 -m venv .venv && source .venv/bin/activate`)*
3. Install the required Python libraries:
   ```bash
   pip install pandas numpy matplotlib seaborn scikit-learn jupyter
   ```
4. Open Jupyter Notebook or VS Code and run `src/Full_Notebook.ipynb` from top to bottom.

---

## 3. Running the Interactive Dashboard

The dashboard runs locally using Plotly and Dash and reads `data/processed/scada_clean.csv`.

1. Make sure you are in the project root folder (the folder that has `data/` and `dashboard/`).
2. Install the dashboard libraries:
   ```bash
   pip install -r dashboard/requirements-dashboard.txt
   ```
3. Start the app:
   ```bash
   python dashboard/app.py
   ```
4. Open your browser and go to:
   ```text
   http://127.0.0.1:8050
   ```
5. To stop the dashboard, press `Ctrl + C` in the terminal.

---

## 4. How to Use the Dashboard

- **Filters:** Pick one or more turbines (`0`, `10`, `11`, `13`, `21`), a date range, operating statuses (`Normal`, `Service`, `Downtime`, `Other`), and data splits (`train`, `prediction`) to filter the charts and KPI cards.
- **Charts:** Explore the Power Output trend, Average Power by Turbine, Status Distribution, Power by Wind Speed Band, and the 6-model Regression comparison.

---

## 5. Common Issues

- **`FileNotFoundError: scada_clean.csv`:** Make sure you run `python dashboard/app.py` from the project root folder, not from inside `dashboard/`.
- **Port 8050 already in use:** Close any other terminal running `app.py` and try again.
