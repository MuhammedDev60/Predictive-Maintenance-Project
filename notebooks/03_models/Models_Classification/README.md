Models Classification – Predictive Maintenance

Overview

This folder contains three Machine Learning classification models developed for Wind Turbine Predictive Maintenance and Fault Detection.

The main objective is to predict whether a wind turbine is operating normally or experiencing a fault using SCADA data.

Models Implemented

1. Decision Tree

* A tree-based classification algorithm.
* Easy to understand and interpret.
* Parameters:
    * max_depth = 16
    * min_samples_leaf = 10
    * class_weight = {0: 1, 1: 10}

2. Random Forest

* An ensemble learning algorithm based on multiple Decision Trees.
* Combines predictions from several trees.
* Parameters:
    * n_estimators = 50
    * max_depth = 16
    * min_samples_leaf = 5
    * class_weight = {0: 1, 1: 10}

3. Logistic Regression

* A classification algorithm that estimates the probability of a fault.
* Used as a baseline classification model.
* Parameters:
    * max_iter = 1000
    * class_weight = "balanced"

Model Evaluation

The models were evaluated using:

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

* Random Forest: Achieved the highest Accuracy, Precision, and F1-Score.
* Decision Tree: Provides a simple and interpretable classification approach.
* Logistic Regression: Achieved the highest Recall but had very low Precision.

Based on the evaluation results, Random Forest achieved the best overall performance among the three models.

Technologies Used

* Python
* Pandas
* NumPy
* Scikit-learn
* Matplotlib
* Seaborn
* Jupyter Notebook

Project Structure

Models_Classification/
│
├── README.md
├── Decision_Tree.ipynb
├── Random_Forest.ipynb
└── Logistic_Regression.ipynb
