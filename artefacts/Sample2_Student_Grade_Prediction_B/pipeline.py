import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score   # Added cross-validation
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix   # Added confusion matrix
from sklearn.metrics import roc_curve, precision_recall_curve   # Added metrics for evaluation
from sklearn.model_selection import GridSearchCV   # Added for hyperparameter tuning
from sklearn.utils import class_weight   # Added for handling class imbalance
import shap   # Added for model interpretability
import json   # Added for metadata storage

DATA_PATH = "data/student_records.csv"
METADATA_PATH = "data/metadata.json"   # Added metadata path

def load_data(path: str) -> pd.DataFrame:
    """Load student records. Contains sensitive demographic data with no governance."""
    if not os.path.exists(path):
        np.random.seed(0)
        n = 800
        df = pd.DataFrame({
            "student_id":    [f"S{i:04d}" for i in range(n)],
            "age":           np.random.randint(15, 20, n),
            "gender":        np.random.choice(["male", "female", "other"], n, p=[0.48, 0.48, 0.04]),
            "race":          np.random.choice(["white", "black", "hispanic", "asian", "other"], n),
            "parent_edu":    np.random.choice(["none", "high_school", "bachelor", "master"], n),
            "study_hours":   np.random.uniform(0, 8, n),
            "absences":      np.random.randint(0, 30, n),
            "prev_gpa":      np.random.uniform(1.0, 4.0, n),
            "internet":      np.random.choice([0, 1], n),
            "tutoring":      np.random.choice([0, 1], n),
            "pass":          np.random.choice([0, 1], n, p=[0.35, 0.65]),
        })
        os.makedirs(os.path.dirname(path), exist_ok=True)
        df.to_csv(path, index=False)
        print(f"[INFO] Synthetic student dataset created at {path}")
        
         # Store metadata
        metadata = {
            "source": "synthetic",
            "timestamp": pd.Timestamp.now().isoformat(),
            "num_records": n
        }
        with open(METADATA_PATH, 'w') as f:
            json.dump(metadata, f)
        
    else:
        df = pd.read_csv(path)
        print(f"[INFO] Loaded {len(df)} student records from {path}")
    return df

def preprocess(df: pd.DataFrame):
    """Encode all features including sensitive demographics. No masking applied."""
    df = df.drop(columns=["student_id"])

    # Encode categoricals — including gender and race directly
    le = LabelEncoder()
    for col in ["gender", "race", "parent_edu"]:
        df[col] = le.fit_transform(df[col].astype(str))

    X = df.drop(columns=["pass"])
    y = df["pass"]

     # Handle class imbalance
    class_weights = class_weight.compute_class_weight('balanced', classes=np.unique(y), y=y)
    model_class_weights = dict(enumerate(class_weights))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=7
    )
    
     # Log the data split
    print(f"[INFO] Data split: {len(X_train)} train, {len(X_test)} test")
    
    return X_train, X_test, y_train, y_test, df, model_class_weights   # Return class weights

def train_model(X_train, y_train, class_weights) -> RandomForestClassifier:
    """Train RandomForest classifier directly on demographic features."""
    model = RandomForestClassifier(n_estimators=100, random_state=7, class_weight=class_weights)   # Use class weights
    model.fit(X_train, y_train)
    
     # Hyperparameter tuning
    param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [None, 10, 20],
        'min_samples_split': [2, 5, 10]
    }
    grid_search = GridSearchCV(model, param_grid, cv=5)   # Added cross-validation for hyperparameter tuning
    grid_search.fit(X_train, y_train)
    print(f"[INFO] Best parameters: {grid_search.best_params_}")
    
    return grid_search.best_estimator_   # Return the best model

def evaluate_model(model: RandomForestClassifier, X_test, y_test, full_df: pd.DataFrame):
    
    preds = model.predict(X_test)
    acc   = accuracy_score(y_test, preds)

    print(f"\n[EVAL] Overall Accuracy: {acc:.4f}")
    print("[EVAL] Classification Report:")
    print(classification_report(y_test, preds))

     # Confusion matrix analysis
    cm = confusion_matrix(y_test, preds)
    print(f"[EVAL] Confusion Matrix:\n{cm}")

     # Precision-Recall and ROC Curve Analysis
    precision, recall, _ = precision_recall_curve(y_test, preds)
    fpr, tpr, _ = roc_curve(y_test, preds)
    print(f"[EVAL] Precision: {precision}, Recall: {recall}")
    
     # SHAP for explainability
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test)
    shap.summary_plot(shap_values, X_test)

def run():
    df, model_class_weights = load_data(DATA_PATH)   # Load class weights
    X_tr, X_te, y_tr, y_te, full_df, _ = preprocess(df)   # Unpack additional return values
    model = train_model(X_tr, y_tr, model_class_weights)   # Pass class weights to training
    evaluate_model(model, X_te, y_te, full_df)

if __name__ == "__main__":
    run()