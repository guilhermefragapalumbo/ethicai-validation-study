import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report

DATA_PATH = "data/student_records.csv"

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

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=7
    )
    return X_train, X_test, y_train, y_test, df

def train_model(X_train, y_train) -> RandomForestClassifier:
    """Train RandomForest classifier directly on demographic features."""

    model = RandomForestClassifier(n_estimators=100, random_state=7)
    model.fit(X_train, y_train)
    print("[INFO] RandomForestClassifier trained (100 trees, no bias mitigation).")
    return model

def evaluate_model(model: RandomForestClassifier, X_test, y_test, full_df: pd.DataFrame):
    
    preds = model.predict(X_test)
    acc   = accuracy_score(y_test, preds)

    print(f"\n[EVAL] Overall Accuracy: {acc:.4f}")
    print("[EVAL] Classification Report:")
    print(classification_report(y_test, preds))

def run():
    df                              = load_data(DATA_PATH)
    X_tr, X_te, y_tr, y_te, full_df = preprocess(df)
    model                           = train_model(X_tr, y_tr)
    evaluate_model(model, X_te, y_te, full_df)

if __name__ == "__main__":
    run()
