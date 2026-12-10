# Classification Model Comparison (Fault Detection)

This folder has `Comparison_of_Classification_Models.ipynb`, which compares all 8 fault-detection models we trained on Wind Farm A SCADA data and breaks down the Top 5 with charts.

## Why the results are on 239,350 rows (not the whole 1.19M)

The full cleaned dataset has **1,196,747 rows** (1,180,180 normal and 16,567 fault rows, so only **1.38%** are faults).

We did not test on the whole dataset at once because if you test a model on rows it already saw during training, the score is fake. Instead, we used an **80/20 stratified split**:
- **957,397 rows (80%)** to train the models
- **239,350 unseen rows (20%)** to test them (including 3,313 fault rows)

We also learned the hard way not to shrink the dataset. Early on, we tested a 50k subset and it looked like **0.80 F1**, but as soon as we ran that model on the rest of the 1.19M rows it dropped to **0.018 F1** with over 310,000 false alarms. After that, we trained everything on the full 80% split and always evaluated on the full 239k test split.

## What we went through to get here

1. **Simple baselines didn't work well:** Logistic Regression caught 72.4% of faults, but its precision was only **3.1%** (`0.060` F1), so it flooded alerts. Decision Tree got `0.390` F1.
2. **Adding 6-hour rolling averages helped a lot:** A single 10-minute sensor reading is noisy, so we added 6-hour rolling means (36 readings) for temperatures, wind speed, and power. We also dropped `month` and `day_of_week` because tree models were memorizing the dates of the 11 fault events instead of learning from sensors. With 10:1 class weights, Random Forest reached **0.533 F1** (71.7% precision, 42.3% recall).
3. **Oversampling (SMOTE) made things worse:** Forcing a 50/50 split with SMOTE created too many fake fault patterns and tanked precision. Keeping real data and using class weights (`scale_pos_weight`) worked much better.
4. **Testing boosting & a neural network:** We trained 5 more models on the exact same 19 features and split:
   - **Neural Network (Keras 128-64-32):** Only reached **0.349 F1** — standard dense networks struggled on this imbalanced tabular data.
   - **CatBoost:** Jumped to **0.692 F1** (76.0% recall).
   - **LightGBM:** Reached **0.735 F1** (78.8% precision).
   - **XGBoost (400 trees, depth 12, weight 10):** Hit **0.801 F1** at the default 0.50 cutoff and **0.828 F1** at 0.30.
5. **Final tuning & threshold adjustment:** Testing a few basic XGBoost settings (`n_estimators`, `max_depth`, `learning_rate`, `scale_pos_weight`) led to **XGBoost (600 trees, depth 12, weight 5)** with a **0.15** probability cutoff. That gave us **0.843 Test F1** (**88.6% recall**, **80.3% precision**) and also brought the train–test gap down to **+0.081** (lower than Random Forest's `+0.121`).

## Top 5 Models Summary

| Rank | Model | Precision | Recall | Test F1 | Train F1 | Gap |
|---:|---|---:|---:|---:|---:|---:|
| 1 | **XGBoost (600t, d12, w5)** | **80.3%** | **88.6%** | **0.843** | 0.923 | **+0.081** |
| 2 | XGBoost (400t, d12, w10) | 79.9% | 85.9% | 0.828 | 0.920 | +0.093 |
| 3 | LightGBM | 78.8% | 68.9% | 0.735 | 0.898 | +0.163 |
| 4 | CatBoost | 63.4% | 76.0% | 0.692 | 0.801 | +0.110 |
| 5 | Random Forest | 71.7% | 42.3% | 0.533 | 0.654 | +0.121 |

Open `Comparison_of_Classification_Models.ipynb` to see all 8 models and the charts.
