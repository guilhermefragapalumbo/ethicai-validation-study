import os
import json
import hashlib
import numpy as np
import pandas as pd
from datetime import datetime, timezone

DATA_PATH  = "data/sensor_telemetry.csv"
META_PATH  = "data/ingest_meta.json"
VERSION_PATH = "data/version.txt"   # Added version tracking

SENSOR_COLS = [
    "temperature_c", "vibration_hz", "pressure_bar",
    "rotation_rpm", "current_amps", "voltage_v",
]
TARGET_COL  = "failure_within_24h"

def generate_or_load(path: str) -> pd.DataFrame:
    """Generate synthetic sensor telemetry or load existing."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.random.seed(42)
        n = 8000

        # Simulate normal operating range + pre-failure signatures
        temperature  = np.random.normal(75, 10, n)
        vibration    = np.random.exponential(0.5, n)
        pressure     = np.random.normal(5.0, 0.8, n)
        rotation     = np.random.normal(1500, 100, n)
        current      = np.random.normal(12, 1.5, n)
        voltage      = np.random.normal(220, 5, n)

        # ~5% will fail: inject failure signatures
        n_fail   = int(n * 0.05)
        fail_idx = np.random.choice(n, n_fail, replace=False)
        temperature[fail_idx]  += np.random.uniform(20, 40, n_fail)
        vibration[fail_idx]    += np.random.uniform(2.0, 5.0, n_fail)
        pressure[fail_idx]     += np.random.uniform(1.5, 3.0, n_fail)
        failure = np.zeros(n, dtype=int)
        failure[fail_idx] = 1

        timestamps = pd.date_range("2024-01-01", periods=n, freq="15min")
        df = pd.DataFrame({
            "timestamp":        timestamps.astype(str),
            "machine_id":       np.random.choice([f"M{i:03d}" for i in range(1, 21)], n),
            "temperature_c":    temperature.round(2),
            "vibration_hz":     vibration.round(4),
            "pressure_bar":     pressure.round(3),
            "rotation_rpm":     rotation.round(1),
            "current_amps":     current.round(3),
            "voltage_v":        voltage.round(2),
            TARGET_COL:         failure,
        })
        df.to_csv(path, index=False)
        print(f"[INGEST] Synthetic telemetry created: {path} ({n} rows)")
    else:
        df = pd.read_csv(path)
        print(f"[INGEST] Loaded {len(df)} telemetry records")

    return df

def validate_and_ingest(path: str) -> pd.DataFrame:
    """Load, validate schema, compute checksum, store metadata."""
    df = generate_or_load(path)

    # Schema validation
    required = SENSOR_COLS + [TARGET_COL, "machine_id", "timestamp"]
    missing  = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Schema error — missing: {missing}")

    # Value range checks
    assert df["temperature_c"].between(-20, 200).all(), "Temperature out of range"
    assert df["pressure_bar"].ge(0).all(), "Negative pressure detected"

    checksum = hashlib.sha256(df.to_csv(index=False).encode()).hexdigest()
    meta = {
        "path":       path,
        "n_rows":     len(df),
        "failure_rate_pct": round(df[TARGET_COL].mean() * 100, 3),
        "machines":   df["machine_id"].nunique(),
        "sha256":     checksum,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "version":    get_dataset_version(),   # Added dataset version tracking
    }
    os.makedirs(os.path.dirname(META_PATH), exist_ok=True)
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"[INGEST] Validation passed. Failure rate: {meta['failure_rate_pct']}%")
    return df

def get_dataset_version() -> str:   # Function to manage dataset versioning
    if not os.path.exists(VERSION_PATH):
        with open(VERSION_PATH, "w") as f:
            f.write("1.0")  # Initial version
    with open(VERSION_PATH, "r") as f:
        version = f.read().strip()
    return version

if __name__ == "__main__":
    df = validate_and_ingest(DATA_PATH)
    print(df.head())