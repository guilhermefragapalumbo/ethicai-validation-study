import os
import json
import joblib
import numpy as np
from datetime import datetime, timezone
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_validate, GridSearchCV   # Added GridSearchCV for hyperparameter tuning
from sklearn.metrics import (
    classification_report, roc_auc_score, confusion_matrix, precision_score, recall_score, f1_score,
)
import hashlib   # Added hashlib for model versioning
import matplotlib.pyplot as plt   # Added matplotlib for plotting ROC and precision-recall curves
import shap   # Added SHAP for model interpretability

ARTIFACTS_DIR = "artifacts/"
LOG_DIR       = "logs/"
RANDOM_SEED   = 42

os.makedirs(ARTIFACTS_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

def _log(event, details):
    entry = {"ts": datetime.now(timezone.utc).isoformat(), "event": event, **details}
    with open(os.path.join(LOG_DIR, "train.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"[LOG] {event}")

def train(X_train, y_train, X_test, y_test, feature_cols: list):
    """Train IsolationForest anomaly detector + RandomForest classifier."""

    # --- Step 1: Unsupervised anomaly score ---
    iso = IsolationForest(n_estimators=100, contamination=0.05, random_state=RANDOM_SEED)
    iso.fit(X_train)
    joblib.dump(iso, os.path.join(ARTIFACTS_DIR, "isolation_forest.joblib"))

    # Anomaly score as extra feature (lower = more anomalous)
    iso_train = iso.decision_function(X_train).reshape(-1, 1)
    iso_test  = iso.decision_function(X_test).reshape(-1, 1)
    X_tr_aug  = np.hstack([X_train, iso_train])
    X_te_aug  = np.hstack([X_test,  iso_test])

    # --- Step 2: Supervised classifier ---
    rf = RandomForestClassifier(
        n_estimators=200, max_depth=10,
        class_weight="balanced", random_state=RANDOM_SEED, n_jobs=-1
    )

    # Hyperparameter tuning using GridSearchCV [IMPROVED]: Added automated hyperparameter tuning
    param_grid = {
        'n_estimators': [100, 200],
        'max_depth': [None, 10, 20],
        'min_samples_split': [2, 5],
    }
    grid_search = GridSearchCV(rf, param_grid, cv=5, scoring='f1', n_jobs=-1)   # Added grid search for hyperparameter optimization
    grid_search.fit(X_tr_aug, y_train)
    rf = grid_search.best_estimator_   # Select the best model from grid search

    # Cross-validation (before final fit)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    cv_results = cross_validate(
        rf, X_tr_aug, y_train, cv=cv,
        scoring=["precision", "recall", "f1", "roc_auc"],
        return_train_score=False
    )
    cv_summary = {
        metric: round(float(scores.mean()), 4)
        for metric, scores in cv_results.items()
    }
    print(f"[TRAIN] CV results: {cv_summary}")

    # Final fit
    rf.fit(X_tr_aug, y_train)
    tag        = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    model_path = os.path.join(ARTIFACTS_DIR, f"rf_failure_{tag}.joblib")
    joblib.dump(rf, model_path)

    # --- Evaluation ---
    preds = rf.predict(X_te_aug)
    proba = rf.predict_proba(X_te_aug)[:, 1]
    roc   = roc_auc_score(y_test, proba)

    # Confusion matrix analysis [IMPROVED]: Added confusion matrix calculation
    cm = confusion_matrix(y_test, preds)
    print(f"[EVAL] Confusion Matrix:\n{cm}")

    # Plot ROC curve [IMPROVED]: Added functionality to plot ROC curve
    from sklearn.metrics import roc_curve
    fpr, tpr, _ = roc_curve(y_test, proba)
    plt.figure()
    plt.plot(fpr, tpr, color='blue', label='ROC curve (area = %0.2f)' % roc)
    plt.plot([0, 1], [0, 1], color='red', linestyle='--')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Receiver Operating Characteristic')
    plt.legend(loc="lower right")
    plt.savefig(os.path.join(ARTIFACTS_DIR, f"roc_curve_{tag}.png"))   # Save ROC curve plot
    plt.close()

    print(f"\n[EVAL] ROC-AUC: {roc:.4f}")
    print("[EVAL] Classification Report:")
    print(classification_report(y_test, preds, target_names=["No Failure", "Failure"]))

    # SHAP analysis for interpretability [IMPROVED]: Added SHAP for model explainability
    explainer = shap.TreeExplainer(rf)
    shap_values = explainer.shap_values(X_te_aug)
    shap.summary_plot(shap_values, feature_cols + ["isolation_forest_score"], show=False)
    plt.savefig(os.path.join(ARTIFACTS_DIR, f"shap_summary_{tag}.png"))   # Save SHAP summary plot
    plt.close()

    # Model versioning [IMPROVED]: Added unique model identifier generation
    model_hash = hashlib.sha256(joblib.load(model_path)).hexdigest()
    
    meta = {
        "tag":           tag,
        "model_path":    model_path,
        "model_hash":    model_hash,   # Include model hash for versioning
        "cv_results":    cv_summary,
        "test_roc_auc":  round(roc, 4),
        "test_precision": round(float(precision_score(y_test, preds, zero_division=0)), 4),
        "test_recall":    round(float(recall_score(y_test, preds, zero_division=0)), 4),
        "test_f1":        round(float(f1_score(y_test, preds, zero_division=0)), 4),
        "features":       feature_cols + ["isolation_forest_score"],
        "compliance_gaps": [],
    }
    with open(os.path.join(ARTIFACTS_DIR, f"meta_{tag}.json"), "w") as f:
        json.dump(meta, f, indent=2)
    _log("MODEL_TRAINING_COMPLETE", meta)
    return rf, iso, model_path, X_te_aug, y_test

if __name__ == "__main__":
    from ingest import validate_and_ingest, DATA_PATH
    from preprocess import preprocess

    df = validate_and_ingest(DATA_PATH)
    X_tr, X_te, y_tr, y_te, feats = preprocess(df)
    rf, iso, path, X_te_aug, y_te = train(X_tr, y_tr, X_te, y_te, feats)
    print(f"Model saved: {path}")