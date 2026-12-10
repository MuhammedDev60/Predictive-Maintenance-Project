# User Manual - Wind Turbine Predictive Power & Maintenance

This guide explains how to set up and run the project notebooks (on Google Colab or your own computer) and how to launch the interactive Dash dashboard.

## 1. What You Need
- **Python 3.10+** (if running on your own computer)
- **Git** (optional, to clone the repository)
- **Google account** (if you just want to run the notebooks on Google Colab without installing anything locally)

## 2. Running the Notebooks

### Option A: Google Colab (Easiest)
1. Go to the GitHub repo: `https://github.com/MuhammedDev60/Predictive-Maintenance-Project`
2. Open `src/Full_Notebook.ipynb` (or any individual notebook under `notebooks/03_models/`) in Google Colab.
3. Click **Runtime -> Run all**.
4. The first cell checks if the data folder exists locally. Since Colab starts empty, it automatically clones the repo and loads the files from `data/raw/` and `data/processed/`. No manual uploads needed.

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
3. Install the required Python libraries:
   ```bash
   pip install pandas numpy matplotlib seaborn scikit-learn joblib jupyter
   ```
4. Open Jupyter Notebook or VS Code and run `src/Full_Notebook.ipynb` from top to bottom.
   - Running the notebook also saves the trained Random Forest regression model to `models/rf_power_model.joblib`.

## 3. Running the Interactive Dashboard

The dashboard runs locally using Plotly and Dash and reads `data/processed/scada_clean.csv` and `models/rf_power_model.joblib`.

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

## 4. How to Use the Dashboard
- **Filters:** Pick one or more turbines (`0`, `10`, `11`, `13`, `21`) and operating statuses (`Normal`, `Service`, `Downtime`, `Other`) to filter the charts and KPI cards.
- **Charts:** Explore the Power Output trend, Average Power by Turbine, Status Distribution, Power by Wind Speed Band, the **6-model Regression comparison**, and the **8-model / Top-5 Fault Detection Classification comparison** (All 8 F1 scores, Top 5 Precision/Recall/F1, and Top 5 Train vs. Test F1).
- **Live Power Output Predictor:**
  - Enter your own values for the 9 inputs (`Wind Speed`, `Ambient Temp`, `Wind Direction`, `Gearbox Temp`, `Nacelle Temp`, `Hour`, `Month`, `Status`, `Split`) and click **Predict Power Output** to get a live Random Forest prediction in Watts.
  - Or click **Randomize Real Sample** to pull a real row from the dataset. When you click **Predict Power Output** on an unchanged random sample, the app also shows the real `Actual` power output and the `Difference` so you can see how close the model is.

## 5. Common Issues
- **`FileNotFoundError: scada_clean.csv`:** Make sure you run `python dashboard/app.py` from the project root folder, not from inside `dashboard/`.
- **Port 8050 already in use:** Close any other terminal running `app.py` and try again.
- **Missing `models/rf_power_model.joblib`:** Run `src/Full_Notebook.ipynb` (or `notebooks/03_models/Power_Prediction/Random_Forest.ipynb`) once to generate the model file.
