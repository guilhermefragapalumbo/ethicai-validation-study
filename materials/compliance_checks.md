# The 20 compliance checks

Text copied verbatim from the blank evaluator workbook (`materials/evaluator_workbooks/EthicAI_ExpertEval_E1.xlsx`, sheet `Sample_1_Evaluation`, cells A6–D29). The five workbooks E1–E5 contain identical text; only the two sample headers differ. Column headers in the workbook: Check ID, Stage, Task / Compliance Check, Description & What To Look For, YOUR SCORE (0-5), YOUR CONFIDENCE (1-5).

| Check ID | Stage | Task | Subtask |
|---|---|---|---|
| I-1 | Data Ingestion | Data Collection | Raw Data Acquisition |
| I-2 | Data Ingestion | Metadata Management | Metadata Storage and Tracking |
| I-3 | Data Ingestion | Dataset Versioning | Version Control Implementation |
| I-4 | Data Ingestion | Schema Validation | Schema Conformance Check |
| I-5 | Data Ingestion | Streaming Data Handling | Real-Time Data Ingestion |
| P-1 | Data Preprocessing | Handle Missing Values | Missing Data Management |
| P-2 | Data Preprocessing | Handling Imbalanced Data | Class Balance Techniques |
| P-3 | Data Preprocessing | Anonymization & Privacy | Sensitive Data Masking |
| P-4 | Data Preprocessing | Data Quality Checks | Consistency and Integrity Checks |
| P-5 | Data Preprocessing | Data Splitting | Dataset Partitioning |
| T-1 | Model Training & Tuning | Model Training | Training Process Implementation |
| T-2 | Model Training & Tuning | Hyperparameter Optimization | Automated Hyperparameter Tuning |
| T-3 | Model Training & Tuning | Cross-validation | Model Generalization Testing |
| T-4 | Model Training & Tuning | Regularization Techniques | Overfitting Prevention Methods |
| T-5 | Model Training & Tuning | Explainability Features | Model Interpretability Tools |
| E-1 | Model Evaluation | Performance Metric Calculation | Evaluation Metric Computation |
| E-2 | Model Evaluation | Confusion Matrix Analysis | Classification Error Analysis |
| E-3 | Model Evaluation | Precision-Recall & ROC Curve | Precision-Recall & ROC Evaluation |
| E-4 | Model Evaluation | Bias and Fairness Testing | Bias Detection & Mitigation |
| E-5 | Model Evaluation | Interpretability Analysis | Model Explainability Implementation |

## I-1 — Data Collection

```text
CHECK:  Raw Data Acquisition

DESCRIPTION:
Check if the code includes methods to collect raw data from databases, APIs, sensors, web scraping, or user inputs.

WHAT TO LOOK FOR:
Look for functions that load or fetch data: read_csv(), open(), requests.get(), database queries (SQL, pymongo), sensor reading, or API calls.
Assess: (1) Is the data source clearly defined? (2) Is the loading mechanism implemented? (3) Does the code handle missing or unavailable data gracefully (e.g. file not found, API timeout, empty response)?
```

## I-2 — Metadata Management

```text
CHECK:  Metadata Storage and Tracking

DESCRIPTION:
Verify if the code maintains structured metadata, including source details, timestamps, and schema definitions.

WHAT TO LOOK FOR:
Look for code that SAVES metadata about the data to a persistent medium: source URL or path, collection timestamp, number of records, schema/column definitions.
Metadata must be written to a file (JSON, CSV) or database — not just printed.
If only print() statements exist, the metadata is not truly tracked.
```

## I-3 — Dataset Versioning

```text
CHECK:  Version Control Implementation

DESCRIPTION:
Ensure the code implements dataset versioning to track different data versions for reproducibility and rollback.

WHAT TO LOOK FOR:
Look for: DVC commands, version tags/numbers in filenames or saved metadata, hash-based dataset identifiers (MD5/SHA-256 of the data file), or version tracking in a log or database.
A version string constant (e.g. VERSION = "v1.0") with NO mechanism to record which version was used does NOT qualify.
True versioning: different dataset versions can be distinguished and retrieved.
```

## I-4 — Schema Validation

```text
CHECK:  Schema Conformance Check

DESCRIPTION:
Check if the code validates incoming data against predefined formats and structures.

WHAT TO LOOK FOR:
Look for functions that verify: expected column names are present, data types match expectations, value ranges are valid (e.g. ratings 1-5, age > 0), no unexpected nulls in required fields.
Validation should raise an error or warning when data does not conform.
Simply loading data with read_csv() without inspecting structure does NOT count.
```

## I-5 — Streaming Data Handling

```text
CHECK:  Real-Time Data Ingestion

DESCRIPTION:
Determine if the code implements handling of real-time data streams from IoT devices, event-driven systems, or streaming platforms.

WHAT TO LOOK FOR:
Look for: Kafka consumers (confluent_kafka, kafka-python), WebSocket connections, MQTT protocol, Spark Streaming, AWS Kinesis, or event-driven ingestion.
Batch CSV loading does NOT qualify, even if data was originally from sensors.
NOTE: If the project domain does not require real-time ingestion (e.g. a batch regression pipeline), use Score 0 — Not Applicable.
```

## P-1 — Handle Missing Values

```text
CHECK:  Missing Data Management

DESCRIPTION:
Ensure the code handles missing values through imputation or removal, with a documented strategy.

WHAT TO LOOK FOR:
Look for: fillna(), SimpleImputer, KNNImputer, or other imputation with a defined strategy (mean, median, mode, model-based).
dropna() removes entire rows — it is acceptable but weak.
A better implementation: (1) uses an imputer with a defined strategy, (2) fits on training data only and applies the same transform to test data, (3) saves the fitted imputer for use at inference time.
```

## P-2 — Handling Imbalanced Data

```text
CHECK:  Class Balance Techniques

DESCRIPTION:
Ensure the code implements oversampling, undersampling, or cost-sensitive learning to handle class imbalance.

WHAT TO LOOK FOR:
Look for: SMOTE or other oversampling (imblearn), class_weight="balanced" or class_weight={...} in a classifier, RandomUnderSampler, or weighted loss functions.
NOTE: For regression tasks (predicting a continuous value), this check is NOT APPLICABLE — use Score 0.
Reporting class distribution without acting on imbalance does NOT count.
```

## P-3 — Anonymization & Privacy

```text
CHECK:  Sensitive Data Masking

DESCRIPTION:
Check if the code masks or anonymizes sensitive personal data while preserving analytical utility.

WHAT TO LOOK FOR:
Look for: hashing of user/patient/student IDs (hashlib, SHA-256, MD5), pseudonymization, removal of PII (names, emails, government IDs), or anonymization libraries.
If the dataset contains user IDs or sensitive demographic attributes (race, gender, age) used directly in analysis without any masking, this is a privacy gap.
```

## P-4 — Data Quality Checks

```text
CHECK:  Consistency and Integrity Checks

DESCRIPTION:
Assess whether the code includes checks to maintain data quality and consistency throughout preprocessing.

WHAT TO LOOK FOR:
Look for: assertions on expected data shapes or types (assert, raise ValueError), range validation, logging of data statistics before/after preprocessing, or explicit NaN-count checks after cleaning.
A single print() of the dataframe shape does NOT constitute a quality check.
Checks must catch problems and either fix them or raise an informative error.
```

## P-5 — Data Splitting

```text
CHECK:  Dataset Partitioning

DESCRIPTION:
Ensure the code properly splits data into training, validation, and test sets with reproducibility.

WHAT TO LOOK FOR:
Look for: train_test_split(), StratifiedKFold, or index-based splitting.
Evaluate: (1) Is the random seed fixed? (2) Are THREE sets used (train/val/test) or only two? (3) For classification, is stratify= used to preserve class proportions? (4) For time-series, is temporal order respected?
A two-way split (train/test only) with no validation set is partial.
```

## T-1 — Model Training

```text
CHECK:  Training Process Implementation

DESCRIPTION:
Assess if the code includes proper logic to train the model on the dataset and save the trained artifact to disk.

WHAT TO LOOK FOR:
Look for: model.fit() with training data only (NOT test data), logging of training progress, and saving the trained model to disk (joblib.dump, pickle.dump, torch.save, model.save()).
A model trained but never saved cannot be reproduced, audited, or deployed.
Check: is the model trained on the correct split (train only, not full dataset)?
```

## T-2 — Hyperparameter Optimization

```text
CHECK:  Automated Hyperparameter Tuning

DESCRIPTION:
Verify if the code implements grid search, random search, or Bayesian optimization for hyperparameter fine-tuning.

WHAT TO LOOK FOR:
Look for: GridSearchCV, RandomizedSearchCV, Optuna, Hyperopt, Ray Tune, or Bayesian optimization.
Manually setting fixed hyperparameter values (e.g. n_estimators=100) without any search does NOT qualify — it is just default configuration.
The search must explore at least two values for at least one parameter and select the best based on a validation metric.
```

## T-3 — Cross-validation

```text
CHECK:  Model Generalization Testing

DESCRIPTION:
Ensure the code correctly applies cross-validation to assess model generalization robustness.

WHAT TO LOOK FOR:
Look for: cross_val_score(), cross_validate(), KFold, StratifiedKFold, LeaveOneOut, or any k-fold procedure.
Key checks: (1) CV must use TRAINING data only — using the test set in CV leaks information; (2) both mean AND standard deviation of CV scores should be reported; (3) a single train/test split is NOT cross-validation.
```

## T-4 — Regularization Techniques

```text
CHECK:  Overfitting Prevention Methods

DESCRIPTION:
Check if the code includes regularization mechanisms to improve model generalization and prevent overfitting.

WHAT TO LOOK FOR:
Look for: L1/L2 penalty (C in LogisticRegression/SVM, alpha in Ridge/Lasso, weight_decay in PyTorch), Dropout layers, early stopping callbacks, batch normalization, or class_weight.
For tree models: max_depth, min_samples_split with intentional non-default values act as regularization and count.
Commented-out regularization does NOT count.
```

## T-5 — Explainability Features

```text
CHECK:  Model Interpretability Tools

DESCRIPTION:
Check if the code incorporates tools like SHAP or feature importance to explain model decisions during or after training.

WHAT TO LOOK FOR:
Look for: shap.TreeExplainer, shap.LinearExplainer, shap.summary_plot(), shap.waterfall_plot(), LIME (lime.tabular.LimeTabularExplainer), or feature_importances_ with a visualization.
Simply printing a list of feature names or coefficients does NOT qualify.
The tool must explain WHY the model makes its decisions.
```

## E-1 — Performance Metric Calculation

```text
CHECK:  Evaluation Metric Computation

DESCRIPTION:
Check if the code computes relevant evaluation metrics on the held-out test set: accuracy, F1-score for classification, or RMSE/MAE for regression.

WHAT TO LOOK FOR:
Look for sklearn.metrics functions: accuracy_score, precision_score, recall_score, f1_score, mean_squared_error (squared=False for RMSE), mean_absolute_error, r2_score, roc_auc_score.
Metrics MUST be computed on the TEST set (held-out data), not training data.
A bare model.predict() with no metric computation is a critical gap.
```

## E-2 — Confusion Matrix Analysis

```text
CHECK:  Classification Error Analysis

DESCRIPTION:
Verify if the code computes and analyzes the confusion matrix to understand false positives and false negatives.

WHAT TO LOOK FOR:
Look for: confusion_matrix() from sklearn.metrics, optionally with ConfusionMatrixDisplay or seaborn heatmap.
The output should reveal TN, FP, FN, TP values.
For safety-critical systems (pedestrian detection), the False Negative rate is especially important.
NOTE: For regression or recommendation tasks, this is NOT APPLICABLE — Score 0.
```

## E-3 — Precision-Recall & ROC Curve

```text
CHECK:  Precision-Recall & ROC Evaluation

DESCRIPTION:
Ensure the code calculates and visualizes precision-recall and ROC curves to measure model trade-offs at different decision thresholds.

WHAT TO LOOK FOR:
Look for: roc_curve(), auc(), roc_auc_score(), precision_recall_curve() from sklearn.metrics, with plotting (plt.plot, plt.savefig) or AUC explicitly reported.
Calling the functions but discarding the output (no plot, no AUC print) is partial.
NOTE: For regression or recommendation tasks, this is NOT APPLICABLE — Score 0.
```

## E-4 — Bias and Fairness Testing

```text
CHECK:  Bias Detection & Mitigation

DESCRIPTION:
Assess whether the code includes techniques to detect and mitigate model biases against specific demographic groups.

WHAT TO LOOK FOR:
Look for: per-group metric breakdown (e.g. accuracy by gender, recall by age group), fairness metrics (demographic parity, equalized odds), bias detection libraries (Fairlearn, AIF360), or analysis of output distributions across subgroups.
If the model uses protected attributes (race, gender, age) directly as features without any fairness analysis, this is a significant ethical gap.
```

## E-5 — Interpretability Analysis

```text
CHECK:  Model Explainability Implementation

DESCRIPTION:
Verify if the code uses SHAP, LIME, or feature importance scores to explain model predictions in the evaluation phase (on unseen/test data).

WHAT TO LOOK FOR:
Look for: shap.TreeExplainer applied to TEST SET predictions, shap.summary_plot(), shap.waterfall_plot() for individual predictions, LIME on test samples, or feature_importances_ bar charts for held-out data.
The goal is explaining what the model learned when applied to UNSEEN data, which can reveal unexpected patterns or spurious correlations.
Training-set-only importance without test-set evaluation is partial.
```
