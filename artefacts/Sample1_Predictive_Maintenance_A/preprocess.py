import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

SCALER_PATH  = "artifacts/scaler.joblib"
SENSOR_COLS  = [
    "temperature_c", "vibration_hz", "pressure_bar",
    "rotation_rpm", "current_amps", "voltage_v",
]
TARGET_COL   = "failure_within_24h"
RANDOM_SEED  = 42
WINDOW       = 4   # rolling window size (4 × 15-min = 1-hour window)

os.makedirs("artifacts", exist_ok=True)

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add rolling mean/std features per machine."""
    df = df.sort_values(["machine_id", "timestamp"]).copy()

    for col in SENSOR_COLS:
        grp = df.groupby("machine_id")[col]
        df[f"{col}_roll_mean"] = grp.transform(lambda x: x.rolling(WINDOW, min_periods=1).mean())
        df[f"{col}_roll_std"]  = grp.transform(lambda x: x.rolling(WINDOW, min_periods=1).std().fillna(0))

    return df

def preprocess(df: pd.DataFrame):
    """Engineer features, scale, split into train/test."""
    df = engineer_features(df)
    df = df.dropna()

    base_features  = SENSOR_COLS
    rolled_features = [f"{c}_roll_mean" for c in SENSOR_COLS] + \
                      [f"{c}_roll_std"  for c in SENSOR_COLS]
    all_features    = base_features + rolled_features

    X = df[all_features]
    y = df[TARGET_COL]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_SEED
    )

    # SMOTE for class imbalance
    try:
        from imblearn.over_sampling import SMOTE
        sm = SMOTE(random_state=RANDOM_SEED)
        X_train, y_train = sm.fit_resample(X_train, y_train)
        print(f"[PREPROC] After SMOTE: {len(y_train)} training samples (balanced)")
    except ImportError:
        print("[PREPROC] SMOTE skipped (imbalanced-learn not installed)")

    scaler     = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc  = scaler.transform(X_test)
    joblib.dump(scaler, SCALER_PATH)

    print(f"[PREPROC] Features: {len(all_features)} | Train: {len(y_train)} | Test: {len(y_test)}")
    return X_train_sc, X_test_sc, y_train, y_test, all_features

if __name__ == "__main__":
    from ingest import validate_and_ingest, DATA_PATH
    df = validate_and_ingest(DATA_PATH)
    X_tr, X_te, y_tr, y_te, feats = preprocess(df)
    print(f"Training shape: {X_tr.shape}")
