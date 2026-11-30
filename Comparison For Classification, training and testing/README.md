# Wind Turbine Fault Classification: Training & Testing

A notebook that trains and compares three classifiers to detect **fault (anomaly) periods** in wind turbine SCADA data, as part of a predictive-maintenance project.

**Notebook:** `Classification_Training_Testing.ipynb`

---

## Problem

Given 10-minute SCADA readings (wind speed, temperatures, power output, turbine status), classify each row as:

| Class | Meaning |
|-------|---------|
| `0` | Normal operation |
| `1` | Fault (row falls inside a labelled anomaly event) |

The data is **highly imbalanced**: about **1.4% fault** rows vs. 98.6% normal (16,567 of 1,196,747 rows), so accuracy alone is misleading. The notebook focuses on precision, recall, F1, and PR-AUC.

## Data

Two processed files are used (found automatically in `data/processed`, or cloned from the project repository):

| File | Description |
|------|-------------|
| `scada_clean.csv` | ~1.2M SCADA rows (12 columns) |
| `events_clean.csv` | 22 labelled events (11 anomaly, 11 normal) with start/end row ids |

The target is built by marking rows inside an `anomaly` event's `[event_start_id, event_end_id]` range as faults.

## Feature Engineering

- **Time:** hour of day
- **Temperature differences:** gearbox − ambient, nacelle − ambient
- **Power efficiency:** power output relative to wind speed
- **Wind direction:** sine/cosine encoding
- **Rolling means:** 6-hour (36-row) rolling averages per event for gearbox temp, nacelle temp, temp difference, wind speed and power output
- **Status type:** one-hot encoded

This gives **19 features**. Numeric features are standardised with `StandardScaler` (fit on the training set only).

## Models

| Model | Key settings |
|-------|--------------|
| Decision Tree | `max_depth=16`, `min_samples_leaf=10`, class weight 1:10 |
| Random Forest | 50 trees, `max_depth=16`, `min_samples_leaf=5`, class weight 1:10 |
| Logistic Regression | `class_weight="balanced"`, `max_iter=1000` |

Data is split 80/20 with a stratified split (`random_state=42`).

## Notebook Contents

**Training and comparison**
1. Imports and configuration
2. Data loading
3. Target creation and class distribution
4. Feature engineering
5. Train/test split and scaling
6. Model training
7. Metrics: accuracy, precision, recall, F1, classification reports
8. Performance bar charts
9. Confusion matrices
10. Feature importances / coefficients

**Testing section**
1. ROC-AUC and PR-AUC, plus prediction time
2. ROC and Precision-Recall curves
3. Train vs. test comparison (overfitting check)
4. Threshold sensitivity and F1-optimal thresholds
5. Stratified 5-fold cross-validation (scaling inside a Pipeline)
6. **Unseen-event test**: whole events are held out of training
7. Random split vs. unseen-event comparison
8. Conclusions

## Results (random 80/20 split)

| Model | Fault precision | Fault recall | Fault F1 |
|-------|:---------------:|:------------:|:--------:|
| Decision Tree | 0.28 | 0.62 | 0.39 |
| Random Forest | 0.72 | 0.42 | 0.53 |
| Logistic Regression | 0.03 | 0.72 | 0.06 |

Random Forest gives the best precision/F1 balance; Logistic Regression catches the most faults but with very many false alarms.

### Important caveat

A random row-level split puts rows from the **same fault event** in both train and test. Neighbouring 10-minute rows are nearly identical, so these scores are likely **optimistic**. The unseen-event test (holding out whole `event_id`s) is the more realistic estimate of real-world performance, and in testing it produced much lower scores than the random split. Use those numbers when judging production readiness.

## How to Run

1. Clone the repository and install dependencies:
   ```bash
   pip install numpy pandas matplotlib seaborn scikit-learn jupyter
   ```
2. Make sure `scada_clean.csv` and `events_clean.csv` are in `data/processed/` (the notebook will try to clone them from the repository if not found).
3. Open the notebook and run all cells in order:
   ```bash
   jupyter notebook Classification_Training_Testing.ipynb
   ```

Also runs in Google Colab.

**Runtime note:** the cross-validation and unseen-event cells train every model several times. If they are too slow, increase `STEP` (default `6`) to use fewer rows.

## Repository Structure (suggested)

```
.
├── data/
│   └── processed/
│       ├── scada_clean.csv
│       └── events_clean.csv
├── Classification_Training_Testing.ipynb
└── README.md
```

## Possible Next Steps

- Add more fault events or per-turbine normalisation so the model generalises to unseen events
- Choose the decision threshold on a separate validation set
- Try gradient boosting (e.g. XGBoost / LightGBM) and time-aware features
- Add lead-time evaluation (how early a fault is detected)
