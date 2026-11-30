Machine Learning Models – Predictive Maintenance

Overview

This folder contains three Machine Learning models developed for Wind Turbine Predictive Maintenance and Fault Detection.

The objective is to predict whether a wind turbine is operating normally or experiencing a fault using SCADA data.

Models Implemented

1. Decision Tree

* Uses a tree-based classification approach.
* Easy to understand and interpret.
* Parameters:
    * max_depth = 16
    * min_samples_leaf = 10
    * class_weight = {0: 1, 1: 10}

2. Random Forest

* Uses multiple Decision Trees to improve prediction performance.
* Combines predictions from several trees.
* Parameters:
    * n_estimators = 50
    * max_depth = 16
    * min_samples_leaf = 5
    * class_weight = {0: 1, 1: 10}

3. Logistic Regression

* Uses a logistic function to estimate the probability of a fault.
* Serves as a linear classification baseline.
* Parameters:
    * max_iter = 1000
    * class_weight = "balanced"

Model Evaluation

All models were evaluated using:

* Accuracy
* Precision
* Recall
* F1-Score
* Confusion Matrix

Performance Comparison

Model	Accuracy	Precision	Recall	F1-Score
Decision Tree	97.3%	28.5%	61.8%	39.0%
Random Forest	99.0%	71.7%	42.3%	53.3%
Logistic Regression	68.5%	3.1%	72.4%	6.0%

Results and Conclusion

Random Forest achieved the best overall performance, with the highest Accuracy, Precision, and F1-Score.

Logistic Regression achieved the highest Recall, making it more sensitive to fault detection, but it produced many false alarms.

Decision Tree provides a simpler and more interpretable alternative.

Best Overall Model: Random Forest

Technologies Used

* Python
* Scikit-learn
* Pandas
* NumPy
* Matplotlib
* Seaborn
* Jupyter Notebook
