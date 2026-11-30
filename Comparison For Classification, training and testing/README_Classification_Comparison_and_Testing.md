# Classification Models Comparison & Testing

A standalone notebook that compares six classification models for detecting **turbine faults** in wind turbine SCADA data and verifies the results with five independent tests. It also generates a testing report automatically.

**Notebook:** `Classification_Comparison_and_Testing.ipynb`
**Project:** Predictive Maintenance (wind turbine SCADA)
**Task:** binary classification, fault (`1`) vs. normal (`0`)

---

## Problem

Each row is a 10-minute SCADA reading. A row is labelled `1` (fault) only if it falls inside the anomaly window of an `anomaly` event, otherwise `0`.

The data is **highly imbalanced**: **1.38% fault** (16,567 of 1,196,747 rows). A model that always predicts "Normal" would score about 98.6% accuracy, so accuracy is **not** used to select models. The notebook uses precision, recall, F1, PR-AUC and MCC instead.

## Data

| File | Description |
|------|-------------|
| `data/raw/scada.csv` | ~1.2M SCADA rows (12 columns) |
| `data/raw/events.csv` | 22 labelled events (anomaly / normal) with start and end row ids |

If `../data/raw/scada.csv` is not found, the notebook clones the project repository (`Predictive-Maintenance-Project`) and reads the files from there.

### Preprocessing and features

- Sensor columns renamed to readable names (wind speed, ambient/gearbox/nacelle temperature, power output)
- IQR clipping of `wind_speed` and `power_output`
- Engineered features: `hour`, gearbox and nacelle temperature differences vs. ambient, `power_per_wind`, and 6-hour (36-row) rolling means per event
- `status_type_id` one-hot encoded
- Leakage / id-like columns removed (`id`, `event_id`, `asset_id`, timestamps, event columns, wind direction)

Result: **17 features**, stored as `float32`.

## Models Compared

| Model | Notes |
|-------|-------|
| Logistic Regression | `StandardScaler` inside a pipeline, `class_weight="balanced"` |
| Decision Tree | `max_depth=16`, class weight 1:10 |
| Random Forest | 50 trees, `max_depth=16`, class weight 1:10 |
| Random Forest (balanced subsample) | same, with `class_weight="balanced_subsample"` |
| Extra Trees | 50 trees, `max_depth=16`, class weight 1:10 |
| Hist Gradient Boosting | 150 iterations, `max_depth=8`, class weight 1:10 |

## Tests

| # | Test | Purpose |
|---|------|---------|
| 1 | Hold-out test set (80/20 stratified) | Accuracy, balanced accuracy, precision, recall, F1, ROC-AUC, PR-AUC, MCC, train-vs-test overfit gap, fit time |
| 2 | ROC and Precision-Recall curves | Ranking quality independent of the threshold |
| 3 | 3-fold stratified cross-validation (30% sample) | Is the model ranking stable? |
| 4 | Threshold tuning | Threshold chosen on a validation split from the training data, applied once to the test set |
| 5 | Group split by `event_id` | Generalisation to events the model never saw |

## Results

### Hold-out test set (random split)

| Model | Precision | Recall | F1 | ROC-AUC | PR-AUC | MCC |
|-------|:---------:|:------:|:--:|:-------:|:------:|:---:|
| **Random Forest** | 0.689 | 0.444 | **0.540** | 0.968 | **0.587** | 0.548 |
| Decision Tree | 0.314 | 0.584 | 0.408 | 0.907 | 0.490 | 0.417 |
| Hist Gradient Boosting | 0.388 | 0.476 | 0.428 | 0.951 | 0.459 | 0.421 |
| Random Forest (balanced subsample) | 0.095 | 0.863 | 0.172 | 0.955 | 0.457 | 0.264 |
| Extra Trees | 0.716 | 0.261 | 0.383 | 0.931 | 0.419 | 0.428 |
| Logistic Regression | 0.031 | 0.740 | 0.059 | 0.790 | 0.067 | 0.103 |

### Cross-validation (3-fold)

Random Forest also ranks first by mean PR-AUC (0.472) with a small standard deviation (about 0.017), so the ranking is stable.

### Threshold tuning (Random Forest)

Tuning the threshold on validation data gave 0.45 instead of 0.50. On the test set this moved precision/recall from 0.703/0.418 to 0.620/0.473, and F1 from 0.524 to 0.537, a small gain.

### Unseen-event test (group split)

| Model | Precision | Recall | F1 | PR-AUC |
|-------|:---------:|:------:|:--:|:------:|
| Logistic Regression | 0.040 | 0.752 | 0.077 | 0.067 |
| Extra Trees | 0.005 | 0.000 | 0.000 | 0.062 |
| Decision Tree | 0.137 | 0.113 | 0.124 | 0.058 |
| Hist Gradient Boosting | 0.097 | 0.021 | 0.034 | 0.058 |
| Random Forest | 0.079 | 0.007 | 0.012 | 0.054 |
| Random Forest (balanced subsample) | 0.056 | 0.297 | 0.094 | 0.045 |

## Key Takeaway

**Random Forest is the best model on the random hold-out split, but none of the models generalise well to unseen events.** When whole events are held out of training, F1 drops to 0.12 or below and PR-AUC to about 0.06 for every model (the fault rate in that test set is about 1.8%, so this is only slightly better than random).

A random row-level split lets neighbouring 10-minute readings of the same event appear in both train and test, which flatters the scores. The unseen-event numbers are the realistic estimate for deployment. This is a single group split on a small number of events, so it is noisy, but the gap is large and consistent across all models.

## How to Run

1. Install dependencies:
   ```bash
   pip install numpy pandas matplotlib seaborn scikit-learn tabulate jupyter
   ```
   (`tabulate` is needed for the Markdown tables in the generated report.)
2. Place `scada.csv` and `events.csv` in `data/raw/`, or let the notebook clone the project repository.
3. Run all cells in order:
   ```bash
   jupyter notebook Classification_Comparison_and_Testing.ipynb
   ```

Also runs in Google Colab.

**Runtime:** on the full 1.2M rows, training the six models takes roughly 7 minutes, and the cross-validation and group-split tests add more. For a quick trial run, set `SAMPLE_FRAC = 0.1` to `0.2` in the imports cell.

## Outputs

Everything is saved to `classification_comparison_outputs/`:

| File | Content |
|------|---------|
| `final_classification_comparison.csv` | Final comparison table across all tests |
| `test1_metrics_comparison.png` | Hold-out metrics bar chart |
| `test2_roc_pr_curves.png` | ROC and PR curves |
| `test4_threshold_tuning.png` | Validation F1 vs. threshold |
| `test4_confusion_matrix.png` | Confusion matrix at the tuned threshold |

The notebook also writes an automatically generated testing document, `classification_testing_report.md`, with the objective, data summary, models, tests, result tables and conclusion.

## Suggested Next Steps

- Repeat the unseen-event test with multiple folds (e.g. leave-events-out CV) for a more reliable estimate
- Add features that compare a turbine to its own normal behaviour so models transfer across events
- Collect more fault events for training
- Evaluate lead time (how early a fault is detected), not only row-level classification
