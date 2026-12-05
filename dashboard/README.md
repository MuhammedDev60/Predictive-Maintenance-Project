# Wind Turbine Predictive Power & Maintenance Dashboard

A Plotly/Dash dashboard for exploring the team's **cleaned Wind Farm A SCADA data**. This is Mossab's dashboard component of the graduation project. It uses the existing cleaned dataset and **does not** re-run preprocessing, train a model, or modify the database.

## 1. Project folder structure

Keep the dashboard and cleaned CSV in the following locations:

```text
Graduation_Project/
├── data/
│   └── processed/
│       └── scada_clean.csv
└── dashboard/
    ├── app.py
    ├── requirements-dashboard.txt
    ├── regression_results.json
    ├── classification_results.json
    └── README.md
```

**Important:** The CSV must be at `data/processed/scada_clean.csv` **relative to the project root**, which is the folder containing both `data` and `dashboard`. The CSV is supplied by the team's existing data-preparation work; it is not included in the GitHub handoff ZIP.

## 2. Run the dashboard with Anaconda Prompt (Windows)

Open **Anaconda Prompt**. Run the following three commands **one at a time**.

**Command 1 — Go to your project root.** Replace the example path with the location of the folder containing `dashboard` **and** `data` on your computer:

```bat
cd /d "C:\path\to\Graduation_Project"
```

For example, if the `dashboard` folder is directly on `C:\Users\IT\Desktop\dashboard`, the project root is `C:\Users\IT\Desktop`, and the cleaned CSV must be at `C:\Users\IT\Desktop\data\processed\scada_clean.csv`:

```bat
cd /d "C:\Users\IT\Desktop"
```

**Command 2 — Install the required libraries:**

```bat
python -m pip install -r dashboard\requirements-dashboard.txt
```

**Command 3 — Start the dashboard:**

```bat
python dashboard\app.py
```

Open **http://127.0.0.1:8050/** in your browser (or use the address displayed in Anaconda Prompt). **Leave Anaconda Prompt open** while using the dashboard. Press `Ctrl + C` in the prompt to stop it.

> If you work in a separate Conda environment, activate that environment **before** Commands 2 and 3. Creating a new environment is not required by this dashboard.

## 3. Dashboard features

**KPI cards:**
- Number of SCADA readings
- Number of distinct turbines
- Average power output
- Average wind speed
- Average gearbox temperature

**Interactive filters:**
- Turbine ID
- Date range (inclusive)
- Turbine status
- Train/prediction data split

**Plotly charts:**
- Average power by month
- Average power by turbine
- Distribution of SCADA readings by status
- Average power by wind-speed band

**Regression model comparison (this week's update):**
- Model comparison table for six regression models with reported test MAE, RMSE, R², and train RMSE for all six models
- Test RMSE comparison chart and summary of the lowest-RMSE model
- Test metrics and the first three training RMSE values come from the team's regression notebooks. Training RMSE for Linear Regression (43,064.40), Ridge (43,064.40), and Lasso (43,064.41) was **calculated separately** from the cleaned dataset, reproducing each notebook's 80/20 split (`random_state=42`), feature engineering, scaling, and model settings.
- The original Lasso settings emitted a scikit-learn convergence warning during reproduction; the numbers are retained without changing the model settings.
- Evaluation metrics are fixed and are **not** recalculated when the user changes dashboard filters.
- The baseline was Linear Regression; the best reported test RMSE was Random Forest (8,676 W)

**Fault detection classification comparison (8 models & Top 5):**
- Loaded from `dashboard/classification_results.json` (1,196,747 rows, 19 features, 80/20 stratified split, 239,350 unseen test rows)
- 4 KPI cards summarizing the top model: **XGBoost (600t, d12, w5)** — Test F1 `0.843`, Recall `88.6%`, Precision `80.3%`, Train–Test gap `+0.081`
- Horizontal bar chart of Test Fault F1 across all 8 models (`XGBoost 600t d12 w5`, `XGBoost 400t d12 w10`, `LightGBM`, `CatBoost`, `Random Forest`, `Decision Tree`, `Neural Network`, `Logistic Regression`)
- Side-by-side Top 5 charts: Precision/Recall/Test F1 and Train F1 vs. Test F1 (overfitting check)
- Full 8-model comparison table

**Live Power Output Predictor:**
- Loads `models/rf_power_model.joblib` (Random Forest regression model + fitted `StandardScaler`)
- Allows entering custom sensor readings or clicking **Randomize Real Sample** to compare predicted vs. actual power output in Watts

Changing the filters updates the operational SCADA KPI cards and charts.

## 4. Notes on interpretation

- SCADA reading counts are **not** counts of confirmed turbine failures.
- Measurement labels say **source units** because this dashboard does not assume engineering units not established in the provided source documentation.
- The wind-speed bands follow the team's existing notebook analysis.
- Empty filter results are handled by the application.

## 5. Troubleshooting

- **`The system cannot find the path specified`**: Check the folder location in Command 1. The example path must be replaced with your real project path.
- **`FileNotFoundError: ... scada_clean.csv`**: Confirm that `data/processed/scada_clean.csv` exists alongside `dashboard/` under the same project root.
- **`ModuleNotFoundError: No module named 'dash'`**: Run Command 2 with the same Python/Conda environment used in Command 3.
- **Port 8050 is already in use**: Stop any previous instance of the dashboard with `Ctrl + C` before starting another.

## 6. Team / GitHub integration

Commit the `dashboard/` folder to the team's existing project repository. The team must provide the cleaned CSV separately at the documented path. Do not upload an Anaconda environment or repeat the notebook's preprocessing as part of this dashboard component.

## 7. Regression evidence and remaining integration

`dashboard/regression_results.json` contains the six regression models' reported test metrics and training RMSE values. For Linear, Ridge, and Lasso, training RMSE was independently calculated using the cleaned SCADA data (not a value printed by the original notebooks). Notebook sources:
- `Random_Forest.ipynb`, `Decision_Tree.ipynb`, `Gardiant_boost.ipynb`
- `Ridge.ipynb`, `Linear_Regression.ipynb`, `Lasso.ipynb`
- `Power Prediction/README.md` (source of problem framing and hyperparameter discussion)

`dashboard/classification_results.json` contains the reported metrics for all 8 fault-detection models (`notebooks/03_models/Fault_Classification/` and `notebooks/03_models/Classification_Comparison/Comparison_of_Classification_Models.ipynb`).
The trained Random Forest power-prediction model is loaded from `models/rf_power_model.joblib` for live inference inside the dashboard.

The regression MAE/RMSE are in Watts according to the provided regression README.
The original operational KPI labels remain `source units` because the SCADA
notebook's data dictionary has not established all engineering units.

**GitHub update:** Commit `dashboard/app.py`, `dashboard/regression_results.json`,
`dashboard/README.md`, and (only if changed) `dashboard/requirements-dashboard.txt`.
The cleaned SCADA CSV is still needed at `data/processed/scada_clean.csv`.
