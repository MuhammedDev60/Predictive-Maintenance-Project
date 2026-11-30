# Wind Turbine Fault Classification: Training, Comparison & Testing

A notebook that trains three classifiers to detect **fault (anomaly) periods** in wind turbine SCADA data, compares them, and then tests them in depth, including on fault events the models have never seen.

**Notebook:** `Classification_Training_Testing_Full.ipynb`
**Project:** Predictive Maintenance (wind turbine SCADA)

---

## Problem

Each row is a 10-minute SCADA reading. A row is labelled:

| Class | Meaning |
|-------|---------|
| `0` | Normal operation |
| `1` | Fault (row falls inside the window of a labelled anomaly event) |

The data is **highly imbalanced**: **1.38% fault** (16,567 of 1,196,747 rows). Accuracy alone is misleading, so the notebook focuses on precision, recall, F1 and PR-AUC.

## Data

Two processed files are used, expected in `data/processed/`:

| File | Description |
|------|-------------|
| `scada_clean.csv` | ~1.2M SCADA rows (12 columns) |
| `events_clean.csv` | 22 labelled events (11 anomaly, 11 normal) with start/end row ids |

The notebook searches a few common folders for these files. If it cannot find them it tries to clone the project repository (`MuhammedDev60/Predictive-Maintenance-Project`).

## Feature Engineering

- **Time:** hour of day
- **Temperature differences:** gearbox − ambient, nacelle − ambient
- **Power efficiency:** power output relative to wind speed
- **Wind direction:** sine/cosine encoding
- **Rolling means:** 6-hour (36-row) means per event for gearbox temp, nacelle temp, temp difference, wind speed and power output
- **Status type:** one-hot encoded

This gives **19 features**. Numeric features are standardised with `StandardScaler` (fit on the training set only).

## Models

| Model | Key settings |
|-------|--------------|
| Decision Tree | `max_depth=16`, `min_samples_leaf=10`, class weight 1:10 |
| Random Forest | 50 trees, `max_depth=16`, `min_samples_leaf=5`, class weight 1:10 |
| Logistic Regression | `class_weight="balanced"`, `max_iter=1000` |

Data is split 80/20, stratified, `random_state=42`.

## Notebook Structure

**Part 1: Training and comparison**
1. Imports and configuration
2. Data loading
3. Target creation and class distribution
4. Feature engineering
5. Train/test split and scaling
6. Model training
7. Metrics and classification reports
8. Performance bar charts
9. Confusion matrices
10. Feature importances / coefficients

**Part 2: Testing the models**
1. ROC-AUC and PR-AUC, plus prediction time
2. ROC and Precision-Recall curves
3. Train vs. test comparison (overfitting check)
4. Threshold sensitivity and F1-optimal thresholds
5. Stratified 5-fold cross-validation (scaling inside a Pipeline)
6. Unseen-event test: whole events are held out of training
7. Random split vs. unseen-event comparison
8. Conclusions

## Results

### Random 80/20 hold-out split

| Model | Fault precision | Fault recall | F1 | ROC-AUC | PR-AUC |
|-------|:---------------:|:------------:|:--:|:-------:|:------:|
| Decision Tree | 0.28 | 0.62 | 0.39 | 0.907 | 0.496 |
| **Random Forest** | 0.72 | 0.42 | **0.53** | 0.972 | **0.597** |
| Logistic Regression | 0.03 | 0.72 | 0.06 | 0.795 | 0.071 |

For reference, a random classifier would get a PR-AUC of about 0.014 (the fault rate).

### Train vs. test (overfitting check, F1)

| Model | Train | Test | Gap |
|-------|:-----:|:----:|:---:|
| Decision Tree | 0.450 | 0.390 | 0.060 |
| Random Forest | 0.641 | 0.533 | 0.108 |
| Logistic Regression | 0.058 | 0.060 | -0.002 |

Random Forest shows the largest gap but is still the best model on the test set.

### Threshold sensitivity

The F1-optimal threshold differs from the default 0.5: about 0.44 for Random Forest (F1 0.557), 0.82 for Decision Tree (F1 0.490) and 0.83 for Logistic Regression (F1 0.161). These thresholds were picked on the test set, so the F1 values are slightly optimistic.

### Stratified 5-fold cross-validation (mean ± std, subsampled)

| Model | Precision | Recall | F1 | PR-AUC |
|-------|:---------:|:------:|:--:|:------:|
| Decision Tree | 0.158 ± 0.015 | 0.434 ± 0.017 | 0.231 ± 0.017 | 0.260 ± 0.019 |
| Random Forest | 0.739 ± 0.027 | 0.184 ± 0.008 | 0.295 ± 0.010 | 0.367 ± 0.011 |
| Logistic Regression | 0.032 ± 0.001 | 0.730 ± 0.027 | 0.060 ± 0.002 | 0.071 ± 0.004 |

Standard deviations are small, so the model ranking is stable across splits. CV scores are lower than the hold-out scores because the CV uses only every 6th row for speed.

### Unseen-event test (leave events out, 5 folds)

| Model | Random-split F1 | Unseen-event F1 | Unseen-event PR-AUC | Drop in F1 |
|-------|:---------------:|:---------------:|:-------------------:|:----------:|
| Decision Tree | 0.390 | 0.065 | 0.029 | 0.324 |
| Random Forest | 0.533 | 0.016 | 0.048 | 0.516 |
| Logistic Regression | 0.060 | 0.052 | 0.050 | 0.008 |

## Key Takeaway

**Random Forest is the best model on the random split, but none of the models generalise to unseen fault events.** When entire events are held out, Random Forest's F1 falls from 0.53 to 0.02, and every model ends up with a PR-AUC of only about 0.03–0.05.

A random row-level split puts neighbouring 10-minute readings of the same event into both train and test, so the first results are **optimistic**. The unseen-event numbers are the realistic estimate of performance on new faults. Before this approach is used for real predictive maintenance, it needs more fault events and/or features that compare each turbine with its own normal behaviour.

## How to Run

1. Install dependencies:
   ```bash
   pip install numpy pandas matplotlib seaborn scikit-learn jupyter
   ```
2. Put `scada_clean.csv` and `events_clean.csv` in `data/processed/`.
3. Open the notebook and run all cells in order:
   ```bash
   jupyter notebook Classification_Training_Testing_Full.ipynb
   ```

Also runs in Google Colab.

**Runtime:** the cross-validation and unseen-event cells train every model several times. To speed them up, increase `STEP` (default `6`) in the cross-validation cell so fewer rows are used.

## Repository Structure (suggested)

```
.
├── data/
│   └── processed/
│       ├── scada_clean.csv
│       └── events_clean.csv
├── Classification_Training_Testing_Full.ipynb
└── README.md
```

## Possible Next Steps

- Add more fault events, or per-turbine normalisation, so models generalise to unseen events
- Choose the decision threshold on a separate validation set instead of the test set
- Try gradient boosting (HistGradientBoosting / XGBoost / LightGBM) and time-aware features
- Evaluate lead time: how early before a failure the model raises an alarm
