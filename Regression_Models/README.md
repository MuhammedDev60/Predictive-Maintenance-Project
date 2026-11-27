# Regression Models Comparison

Comparing six regression models to predict wind turbine power output from SCADA sensor data.

## Dataset

[Wind Turbine SCADA Data for Early Fault Detection](https://www.kaggle.com/datasets/azizkasimov/wind-turbine-scada-data-for-early-fault-detection) (Wind Farm A, 1,196,747 rows).

Target: `power_output`

## Models

- Linear Regression
- Ridge
- Lasso
- Decision Tree
- Random Forest
- Gradient Boosting

## Results

| Model | MAE | RMSE | R2 |
|---|---|---|---|
| Random Forest | 4,127 | 8,676 | 0.994 |
| Decision Tree | 4,273 | 9,424 | 0.993 |
| Gradient Boosting | 4,471 | 9,965 | 0.992 |
| Linear Regression | 31,819 | 43,446 | 0.854 |
| Ridge | 31,819 | 43,446 | 0.854 |
| Lasso | 31,819 | 43,446 | 0.854 |

Random Forest gave the best results. The linear models performed the same because the relationship between wind speed and power output is non-linear.

## Files

- `Comparison_of_Regression_Models.ipynb`: data cleaning, feature engineering, training and comparison of all models

## How to run

Open the notebook in Google Colab and run all cells. The dataset is downloaded automatically with `kagglehub`.
