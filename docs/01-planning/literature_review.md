# Literature Review — Wind Turbine Predictive Maintenance

**DEPI Data Scientist Graduation Project**  
**Scope:** SCADA-based power output prediction, fault-window detection and performance monitoring  
**Review date:** 30 November 2026

## 1. Introduction and previous studies

Wind turbines operate under changing environmental and mechanical conditions. A reduction in generated power may reflect low wind speed, curtailment, planned downtime or a developing fault. Consequently, raw power measurements alone are insufficient to determine equipment health. Predictive maintenance seeks to use operational evidence to identify developing problems and support maintenance decisions, rather than relying exclusively on fixed maintenance intervals or responding after breakdowns.

Supervisory Control and Data Acquisition (SCADA) systems provide a practical basis for this analysis. Measurements such as wind speed, active power and component temperatures can be used to characterize turbine behavior. This review examines how previous research uses these signals, how industrial systems present monitoring information, which public datasets are available, and how model performance should be evaluated.

### 1.1 Review scope and source selection

This is a focused narrative review, not an exhaustive systematic review. Sources were selected for their direct relevance to wind turbine SCADA monitoring, normal behavior modeling, fault detection, public benchmarks and operational decision support. The review uses nine external references: four peer-reviewed articles, three public dataset records and two official industry descriptions. The team's Kaggle link is additionally identified as its reported acquisition location; its data card could not be independently inspected. The team's planning and KPI documents are used separately to describe the implementation. No external experimental results are attributed to the team.

### 1.2 SCADA-based condition monitoring

Maldonado-Correa et al. (2020) conducted a systematic review of artificial intelligence methods for wind turbine condition monitoring using SCADA measurements [1]. The review identifies existing operational data as a useful source for detecting developing failures and highlights obstacles associated with limited publicly accessible datasets and inconsistent data standardization.

The study is relevant because the graduation project relies on historical sensor measurements rather than installing new condition-monitoring hardware. It supports the general choice of a data-driven approach, but does not establish that a particular algorithm will perform best on Wind Farm A.

### 1.3 Normal behavior modeling

Chesterman et al. (2023) reviewed normal behavior modeling and demonstrated several techniques on SCADA and failure data from five operational wind farms [2]. Their six experiments examined both prediction of healthy behavior and identification of unusual patterns in prediction errors, with attention to training-data availability and practical model maintenance.

A normal behavior model estimates a signal under healthy operating conditions. The difference between the observed and estimated signal, known as a residual, can then be examined for persistent deviations. This is relevant to the project's power regression task: expected output provides a useful reference for performance monitoring. However, a regression model trained across all operating states is not automatically a healthy-behavior model, and a residual is not automatically a fault alert. Those distinctions must be maintained when interpreting the project.

### 1.4 Comparing machine learning and statistical monitoring

Knes and Dao (2024) compared linear regression, random forests, gradient boosting and neural networks with a statistical cointegration approach for turbine condition monitoring [3]. Their analysis identified a trade-off between earlier detection using machine learning and the simpler, less data-intensive cointegration method. They proposed combining the two approaches in a staged monitoring framework.

This study supports comparing multiple algorithms rather than selecting a complex model without a baseline. The graduation project uses several of the same conventional regression methods. It does not implement cointegration or neural networks, and therefore cannot claim to reproduce the paper's combined approach.

### 1.5 Benchmarking early fault detection

Gück, Roelofs and Faulstich (2024) introduced CARE to Compare, a public benchmark designed to improve the comparability of wind turbine early fault detection research [4]. Its published dataset contains 95 time series from 36 turbines across three farms, with approximately 89 years of accumulated operating data. The paper introduces a CARE score covering anomaly coverage, accuracy, reliability and earliness. Its demonstration compares anomaly-detection approaches with simple reference strategies and illustrates why recognizing normal operation is as important as identifying faults.

This is the closest research reference to the team's reported dataset. It provides a basis for discussing event-oriented evaluation rather than judging an alarm system only by individual-row classification accuracy. The project reports conventional classification metrics, not CARE scores, so its results cannot be interpreted as a direct benchmark comparison.

### 1.6 Comparison of previous work

| Study | Main approach | Contribution | Relevance to this project |
|---|---|---|---|
| Maldonado-Correa et al. [1] | Systematic review of SCADA and AI | Identifies opportunities and data-access challenges | Supports the use of operational sensor data |
| Chesterman et al. [2] | Normal behavior models and residual analysis | Demonstrates monitoring techniques on operational farms | Motivates expected-output modeling and careful residual interpretation |
| Knes and Dao [3] | ML versus cointegration | Examines trade-offs and proposes combined monitoring | Supports comparing linear and ensemble methods |
| Gück et al. [4] | Public benchmark and CARE evaluation | Provides event information and early-warning evaluation | Directly relevant to the data family and alarm evaluation |

Together, these works motivate three design principles: account for operating conditions, compare models against meaningful baselines, and evaluate fault detection in a manner that reflects operational consequences. They do not establish that an integrated student dashboard is novel research or that a particular model is universally superior.

## 2. Existing solutions and tools

### 2.1 Industrial solutions

**Vestas — Scipher Vx+.** Vestas describes a centralized asset-management platform combining SCADA and condition-monitoring information, access to turbine-level performance data, production-loss analysis, alerts and maintenance work-order management [8]. Its scope extends beyond model prediction to operational coordination.

**Siemens Gamesa — Remote Services and Maintenance.** Siemens Gamesa describes remote diagnostic services that examine alarms, environmental conditions and sensor information, with engineers supporting troubleshooting and maintenance decisions [9]. Its service offering includes continuous alarm response and monitoring of SCADA communications.

These descriptions illustrate how industrial monitoring connects analytical results to human decisions. They are manufacturer descriptions of capabilities, not independent evidence of detection accuracy, maintenance savings or superiority over other products.

### 2.2 Comparison with the graduation project

| Capability | Industrial service examples | Graduation project (reported) |
|---|---|---|
| Monitoring data | Operational feeds and condition-monitoring systems | Historical public SCADA files |
| Performance analysis | Asset performance and production-loss monitoring | EDA, KPI displays and power regression |
| Fault detection | Diagnostics and operational alert workflows | Supervised fault-window classification experiments |
| User interface | Centralized operational platforms | Local Plotly/Dash dashboard |
| Maintenance workflow | Technician support or work-order management | Not documented as implemented |
| Deployment | Operational service infrastructure | Local educational prototype; cloud deployment excluded |

The project's contribution is therefore best understood as an accessible demonstration of an end-to-end data science workflow. It is not a replacement for a certified industrial monitoring system and has not been validated against either commercial offering.

## 3. Similar datasets and data limitations

### 3.1 CARE to Compare and Wind Farm A

The original CARE to Compare publication [4] and its Zenodo dataset documentation [5] are the primary external sources for understanding the data family. The documentation describes five turbines from an onshore Portuguese wind farm (Farm A), derived from EDP data and associated failure records, and two additional offshore farms in Germany. It identifies 22 selected time series for Farm A. Dataset releases have changed, including corrections to labels; the exact release used in the team's Kaggle copy has not been verified.

According to the team's proposal, the implemented subset contains 1,196,747 rows in 22 files, five turbine identifiers (0, 10, 11, 13 and 21), and 11 normal and 11 anomaly events. The team reports timestamps from October 2013 to September 2023 at ten-minute intervals. These dates and row counts are project-reported, not independently reconstructed from raw data. The date span should not be interpreted as ten continuous years of observations for each turbine.

The team reports using wind speed, wind direction, ambient temperature, gearbox temperature, nacelle temperature, power output and operational status, together with event and feature metadata. The acquisition location is [the Kaggle dataset listed in the project proposal](https://www.kaggle.com/datasets/azizkasimov/wind-turbine-scada-data-for-early-fault-detection).

### 3.2 Alternative public datasets

| Dataset | Scale and coverage | Available information | Limitations for this project |
|---|---|---|---|
| CARE to Compare [4, 5] | 36 turbines; three farms; 95 time series | SCADA, event labels and status information | Release-dependent labels; overlapping windows and event structure require checks; exact local version unconfirmed |
| Kelmarsh, UK [6] | Six Senvion MM92 turbines; 2016–2024; 3.8 GB release | Ten-minute SCADA, events, turbine metadata and selected metering information | Some signals are unavailable for parts of the period; event labels require interpretation |
| Penmanshiel, UK [7] | Fourteen Senvion MM82 turbines; 2016–2024 | Ten-minute SCADA, events, turbine specifications and selected metering information | Signal availability varies; turbine WT03 is absent; different equipment and operating conditions |
| Project subset | 1,196,747 reported rows; five turbines; 22 files | Selected sensors, event metadata and operational status | Single-farm scope; rare positive rows; exact source version and independent event split unverified |

Kelmarsh and Penmanshiel are potential external-validation resources, but their event codes and sensor definitions would need to be aligned with the project's target. They have not been used in the reported implementation. The absence of an exact row count for either alternative reflects the reviewed metadata rather than an estimated count presented as fact.

### 3.3 Data quality and labeling considerations

SCADA observations are not necessarily independent: readings from nearby timestamps may be highly correlated, and event files may contain overlapping periods. The number of merged rows is therefore not necessarily the number of unique physical observations. The team's zero-duplicate KPI refers to duplicate rows; uniqueness of turbine-and-timestamp combinations requires a separate check.

The original dataset documentation also warns that some sensor summary statistics may be implausible and that Farm A's status labels originate from failure-log information and are intended for training-data filtering [5]. Using such a status field as a classifier input may expose information unavailable at the intended prediction time. This is a potential target-leakage risk, not a confirmed finding about the team's model. An ablation experiment without that field and an audit of its provenance are recommended.

The project reports IQR clipping rather than deleting extreme readings. Preserving timestamps is useful for temporal analysis, but extreme observations can represent genuine operating faults. Clipping thresholds should be fitted on training data only, and physically meaningful abnormal values should be distinguished from erroneous measurements. The project documents do not establish whether these precautions were applied.

## 4. Methodologies and evaluation metrics

### 4.1 Data preparation and temporal features

The team's documented pipeline merges SCADA files, cleans missing values, renames selected columns, clips outliers and stores data in SQLite. Its feature engineering includes temperature differences, calendar features for regression where applicable, and six-hour rolling averages for classification. The reported six-hour window corresponds to 36 ten-minute observations.

Rolling averages can summarize sustained changes that are difficult to identify from isolated readings. For a valid prospective detector, the rolling window must use only observations available at prediction time, remain within the appropriate turbine and event sequence, and respect chronological ordering. Missing timestamps also need attention because 36 rows are not necessarily six elapsed hours when data contain gaps. These are methodological recommendations, not verified implementation properties.

### 4.2 Regression: power output prediction

The regression objective is to estimate the continuous variable `power_output` from sensor measurements. Wind turbine power depends nonlinearly on wind conditions and operating restrictions, making both simple baselines and nonlinear models relevant.

| Algorithm used by the project | Method and reason for comparison | Limitation |
|---|---|---|
| Linear Regression | Linear relationship; interpretable baseline | May underfit nonlinear behavior |
| Ridge | Linear regression with L2 regularization | Does not introduce nonlinearity on its own |
| Lasso | Linear regression with L1 regularization; can shrink coefficients to zero | May discard useful correlated predictors |
| Decision Tree | Recursive splits model nonlinear relationships | Can overfit individual operating patterns |
| Random Forest | Averages multiple randomized trees | Larger models and limited extrapolation |
| Gradient Boosting | Sequential trees correct earlier prediction errors | Sensitive to tuning and noisy targets |

The model comparison follows the general principle of testing linear and nonlinear alternatives discussed in [2, 3]. Random Forest was the team's reported selected power model. Its selection is based on the team's own evaluation, not a claim of universal superiority.

A contemporaneous sensor-to-power estimate is distinct from a future power forecast. Forecasting would require an explicitly defined time horizon and features available before the forecasted time. Likewise, an expected healthy-output baseline would require appropriate healthy-operation filtering or other justified modeling choices.

### 4.3 Classification: fault-window detection

The classification task assigns a normal or fault-window label to an observation. The project compares three supervised algorithms:

| Algorithm | Strength | Limitation |
|---|---|---|
| Logistic Regression | Simple probability-based baseline | Limited nonlinear decision boundary without engineered features |
| Decision Tree | Interpretable rules and nonlinear splits | Sensitive to training samples and overfitting |
| Random Forest | Combines trees to model complex sensor interactions | Less transparent than a single tree; requires validation on unseen events |

The team's KPI document reports only 1.38% positive rows. A classifier predicting every row as normal would therefore achieve approximately 98.62% accuracy while detecting no positive rows. This demonstrates why accuracy alone is inadequate. The team reports assigning class weights of 1 and 10 to normal and positive samples respectively. Weighting increases the relative training penalty for minority-class errors but does not guarantee a desirable operational alarm rate.

Other approaches in the literature include residual-based anomaly detection [2], cointegration [3] and unsupervised anomaly-detection baselines [4]. These provide useful comparison directions but are not reported as implemented in this project.

### 4.4 Regression metrics

Let `y` be measured power, `ŷ` predicted power, and `n` the number of evaluated observations.

| Metric | Definition | Interpretation |
|---|---|---|
| MAE | mean of `abs(y − ŷ)` | Typical absolute prediction error, in the target unit |
| RMSE | square root of mean squared error | Penalizes large errors more strongly than MAE |
| R² | `1 − sum((y − ŷ)²) / sum((y − mean(y))²)` | Measures fit relative to a constant-mean baseline; can be negative |

These metrics should be reported on held-out data. MAE and RMSE should use the verified physical unit or be explicitly labeled as scaled units. A high R² does not establish fault detection ability or future forecasting accuracy. Evaluation by turbine, operating regime and time period would provide more detail than a single aggregate score.

### 4.5 Classification and operational metrics

For a positive fault-window label, TP denotes correctly identified positive rows, FP normal rows predicted positive, FN missed positive rows and TN correctly identified normal rows.

| Metric | Formula | Operational meaning |
|---|---|---|
| Accuracy | `(TP + TN) / (TP + TN + FP + FN)` | Overall fraction of correct predictions |
| Precision | `TP / (TP + FP)` | Fraction of positive predictions that are truly positive |
| Recall | `TP / (TP + FN)` | Fraction of positive rows detected |
| F1-score | `2 × Precision × Recall / (Precision + Recall)` | Harmonic mean of precision and recall |
| False positive rate | `FP / (FP + TN)` | Fraction of normal rows incorrectly classified |
| PR-AUC / average precision | Summary of precision-recall performance across thresholds | Useful for evaluating rare positive classes; specify the calculation used |

An operator ultimately needs actionable events, not merely correctly classified rows. A detector may issue repeated alarms for one fault, or detect many rows in a single event while missing other events entirely. The CARE benchmark [4] explicitly considers timely detection and normal-behavior recognition alongside anomaly coverage. For future evaluation, event-level recall, false alarms per turbine-day, time to first alert and warning lead time would complement the project's current metrics.

### 4.6 Validation and leakage prevention

The team reports stratified classification evaluation and removing month and day-of-week features after observing date memorization. Removing direct date features is useful, but stratification preserves class proportions rather than separating related observations. Randomly distributed observations from the same fault episode can still make test performance optimistic.

A stronger experimental design would reserve complete events for testing, use chronological splits where appropriate, and evaluate unseen turbines when feasible. Data preprocessing, feature selection and threshold tuning should be learned from training or validation data without using the final test set. Where event windows overlap, the split must also prevent the same underlying turbine measurements from appearing on both sides. The small number of labeled events makes uncertainty across event-level folds especially important.

## 5. Research gap, project contribution and limitations

### 5.1 Identified gap

The reviewed literature demonstrates established methods for condition monitoring and early fault detection. Industrial platforms also already integrate analytics and asset monitoring. Accordingly, the project should not claim that combining machine learning with a dashboard is unprecedented.

The practical gap addressed by this educational project is the translation of public SCADA data into a documented, accessible workflow that combines data engineering, exploratory analysis, power estimation, fault-window classification and interactive presentation using conventional data science tools. The selected sources provide the technical foundation; the team's contribution lies in implementing and comparing these techniques within its chosen data and resource constraints.

### 5.2 Documented contribution

According to the supplied proposal, plan and KPI documents, the project includes:

- Consolidation and cleaning of 22 event files into a dataset of approximately 1.19 million rows.
- A SQLite database containing SCADA readings, events, features and status types, alongside statistical and visual analysis.
- Comparison of six regression models and three classification models.
- Classification experiments addressing rare positive labels through class weighting and rolling features.
- A local Plotly/Dash interface for exploring turbine performance and a Random Forest power prediction tool.

These are reported project deliverables. Their inclusion here does not imply an independent code audit, live SCADA integration or industrial deployment.

### 5.3 Reported project results

The following values are transcribed from `risks_and_kpis.md`. They are internal experimental results, not published literature findings.

| Task | Model | Reported test results |
|---|---|---|
| Power regression | Linear Regression | R² = 0.854; RMSE = 43,446 W |
| Power regression | Random Forest | R² = 0.994; RMSE = 8,676 W; MAE = 4,127 W |
| Fault classification | Logistic Regression | F1 = 0.060 |
| Fault classification | Random Forest with six-hour rolling features | Accuracy = 0.989; Precision = 0.671; Recall = 0.473; F1 = 0.555 |

Within the reported experiments, Random Forest performed better than the listed linear baselines. The regression unit is reproduced as reported; source-unit mapping has not been independently verified. The classification recall indicates that approximately 47% of positive test rows were detected, not that 47% of distinct faults were predicted in advance. The reported precision also implies that some positive predictions were false positives, but the number of distinct operational alarms cannot be determined from these aggregate metrics.

The team additionally reports that an initial classifier tested on a restricted prediction subset produced many false positives when evaluated against the remaining normal data. This experience reinforces the importance of evaluating normal operating behavior across the intended deployment distribution, consistent with the benchmark motivation in [4]. No numerical comparison with the published CARE benchmark is made because the protocol and metrics differ.

### 5.4 Limitations and future work

| Limitation | Recommended next step |
|---|---|
| One wind farm used | Evaluate generalization to other farms or turbines |
| Rare fault rows and limited distinct fault events | Report per-event performance and uncertainty |
| Possible temporal and event overlap between splits | Use event-grouped or chronological validation and audit timestamp overlap |
| Failure-log-derived status feature | Check inference-time availability and compare models with and without status |
| Potential removal of meaningful extremes by clipping | Audit outliers using engineering context and compare clipping strategies |
| No documented warning-horizon evaluation | Measure first-alert lead time relative to independently defined fault onset |
| No documented live operational deployment | Validate with operators and prospective data before operational use |
| Unconfirmed source version and power units | Record source version, provenance, checksums and feature-unit mapping |

These recommendations are not completed project features. In particular, early fault prediction, maintenance-cost reductions, downtime savings, and real-world reliability improvements remain unestablished by the supplied evidence.

### 5.5 Conclusion

The literature supports SCADA-based analysis as a practical approach to wind turbine condition monitoring and provides established methods for normal behavior modeling, model comparison and fault detection. Public datasets enable reproducible experiments, while industrial solutions illustrate the importance of connecting analytical information to operational decisions.

The graduation project applies these ideas through a conventional machine learning and dashboard workflow. Its reported power regression performance and improvement over a classification baseline provide useful educational results, but stronger event-oriented validation is necessary before claiming reliable early warning or operational maintenance benefits. This distinction keeps the project's contribution aligned with both the evidence and its documented scope.

## 6. References

Numbered references use an IEEE-style format. DOI links identify publications or dataset releases; industry links identify provider descriptions accessed on 30 November 2026.

[1] J. Maldonado-Correa, S. Martín-Martínez, E. Artigao, and E. Gómez-Lázaro, “Using SCADA data for wind turbine condition monitoring: A systematic literature review,” *Energies*, vol. 13, no. 12, art. 3132, 2020. https://doi.org/10.3390/en13123132

[2] X. Chesterman, T. Verstraeten, P.-J. Daems, A. Nowé, and J. Helsen, “Overview of normal behavior modeling approaches for SCADA-based wind turbine condition monitoring demonstrated on data from operational wind farms,” *Wind Energy Science*, vol. 8, pp. 893–924, 2023. https://doi.org/10.5194/wes-8-893-2023

[3] P. Knes and P. B. Dao, “Machine learning and cointegration for wind turbine monitoring and fault detection: From a comparative study to a combined approach,” *Energies*, vol. 17, no. 20, art. 5055, 2024. https://doi.org/10.3390/en17205055

[4] C. Gück, C. M. A. Roelofs, and S. Faulstich, “CARE to Compare: A real-world benchmark dataset for early fault detection in wind turbine data,” *Data*, vol. 9, no. 12, art. 138, 2024. https://doi.org/10.3390/data9120138

[5] C. Gück and C. M. A. Roelofs, *Wind Turbine SCADA Data For Early Fault Detection*, Zenodo, dataset documentation, record 14854959, 2025. https://doi.org/10.5281/zenodo.14854959. This record is cited for its documentation and known issues, not as the confirmed version used by the team.

[6] C. Plumley and R. Takeuchi, *Kelmarsh wind farm data*, ver. 4, Zenodo, 2025. https://doi.org/10.5281/zenodo.16807551

[7] C. Plumley and R. Takeuchi, *Penmanshiel wind farm data*, ver. 3, Zenodo, 2025. https://doi.org/10.5281/zenodo.16807304

[8] Vestas, “Scipher Vx+: Asset management.” [Online]. Available: https://www.vestas.com/en/energy-solutions/service/digital-services/scipher/scipher-vx-0. Accessed: Nov. 30, 2026.

[9] Siemens Gamesa, “Wind turbine maintenance.” [Online]. Available: https://www.siemensgamesa.com/global/en/home/products-and-services/service-wind/maintenance.html. Accessed: Nov. 30, 2026.

### Internal project documents (not external literature)

- `proposal.md` — project scope, dataset description and reported deliverables.
- `risks_and_kpis.md` — reported experiments, risks and performance metrics.
- `project_plan_and_roles.md` — reported implementation phases and tools.
- `DS_Graduation_Project_Guide.html` — required literature-review components.
