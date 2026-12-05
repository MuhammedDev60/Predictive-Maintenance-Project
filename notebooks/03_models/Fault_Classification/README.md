# Fault Classification Models (8 Models)

All 8 fault-detection classification models trained on the exact same **1,196,747** Wind Farm A SCADA readings, **19 engineered features**, and **80/20 stratified split** (`239,350` unseen test rows; `3,313` fault rows).

| Rank | Notebook | Model | Precision | Recall | Test F1 | Train F1 | Overfit Gap |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `XGBoost_600t_d12_w5.ipynb` | **XGBoost (600t, d12, w5)** | **80.3%** | **88.6%** | **0.843** | 0.923 | **+0.081** |
| 2 | `XGBoost_400t_d12_w10.ipynb` | XGBoost (400t, d12, w10) | 79.9% | 85.9% | 0.828 | 0.920 | +0.093 |
| 3 | `LightGBM.ipynb` | LightGBM | 78.8% | 68.9% | 0.735 | 0.898 | +0.163 |
| 4 | `CatBoost.ipynb` | CatBoost | 63.4% | 76.0% | 0.692 | 0.801 | +0.110 |
| 5 | `Random_Forest.ipynb` | Random Forest | 71.7% | 42.3% | 0.533 | 0.654 | +0.121 |
| 6 | `Decision_Tree.ipynb` | Decision Tree | 28.5% | 61.8% | 0.390 | 0.459 | +0.069 |
| 7 | `Neural_Network.ipynb` | Neural Network | 31.6% | 39.1% | 0.349 | 0.362 | +0.013 |
| 8 | `Logistic_Regression.ipynb` | Logistic Regression | 3.1% | 72.4% | 0.060 | 0.061 | +0.001 |

See `../Classification_Comparison/Comparison_of_Classification_Models.ipynb` for full charts and the Top-5 model deep-dive comparison.
