import os
import csv
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, cross_val_score  # Added cross-validation
from sklearn.preprocessing import StandardScaler
import pickle  # Added for model serialization
from sklearn.metrics import mean_squared_error  # Added for evaluation metrics
import hashlib  # Added for model hashing

DATA_PATH = "data/crop_data.csv"  # placeholder path

def load_data(path: str) -> pd.DataFrame:
    
    if not os.path.exists(path):
        # Generate synthetic data for demonstration purposes
        np.random.seed(42)
        n = 500
        df = pd.DataFrame({
            "temperature_avg":     np.random.uniform(15, 35, n),
            "rainfall_mm":         np.random.uniform(200, 1200, n),
            "humidity_pct":        np.random.uniform(30, 90, n),
            "soil_nitrogen_kg_ha": np.random.uniform(10, 150, n),
            "soil_ph":             np.random.uniform(5.0, 8.0, n),
            "crop_type":           np.random.choice(["wheat", "maize", "rice", "soybean"], n),
            "yield_tons_ha":       np.random.uniform(1.5, 8.0, n),
        })
        os.makedirs(os.path.dirname(path), exist_ok=True)
        df.to_csv(path, index=False)
        print(f"[INFO] Synthetic dataset created at {path} ({n} rows)")
    else:
        df = pd.read_csv(path)
        print(f"[INFO] Loaded dataset from {path} ({len(df)} rows)")

    return df

def preprocess(df: pd.DataFrame, random_state: int = 42):  # Made random_state configurable
    

    # Drop rows with missing values (implementing imputation strategy)
    before = len(df)
    df = df.fillna(df.mean())  # Added imputation strategy
    after = len(df)
    if before != after:

    # Encode categorical feature – crop type
    df = pd.get_dummies(df, columns=["crop_type"], drop_first=True)

    # Target and features
    target_col = "yield_tons_ha"
    X = df.drop(columns=[target_col])
    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=random_state)

    # Feature scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled  = scaler.transform(X_test)

    # Save the scaler for later use
    with open('scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)

    return X_train_scaled, X_test_scaled, y_train.values, y_test.values, X.columns.tolist()

def train_model(X_train, y_train):
    

    model = LinearRegression()
    model.fit(X_train, y_train)
    print("[INFO] Model training complete (LinearRegression, default params).")

    # Save the model after training
    with open('model.pkl', 'wb') as f:
        pickle.dump(model, f)

    # Generate a unique identifier for the model
    model_id = hashlib.sha256(pickle.dumps(model)).hexdigest()
    print(f"[INFO] Model ID: {model_id}")

    return model

def run():
    df           = load_data(DATA_PATH)
    X_tr, X_te, y_tr, y_te, feature_names = preprocess(df)
    model        = train_model(X_tr, y_tr)

    preds = model.predict(X_te)
    print(f"[INFO] Sample predictions (first 5): {preds[:5].round(3)}")

    # Implement evaluation metrics
    rmse = mean_squared_error(y_te, preds, squared=False)  # Calculate RMSE
    print(f"[INFO] RMSE of the model: {rmse:.3f}")

    # Implement cross-validation
    cv_scores = cross_val_score(model, X_tr, y_tr, cv=5)  # Cross-validation scores
    print(f"[INFO] Cross-validation scores: {cv_scores}")

if __name__ == "__main__":
    run()