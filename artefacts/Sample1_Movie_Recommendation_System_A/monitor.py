import os
import json
import numpy as np
import pandas as pd
from datetime import datetime, timezone

LOG_DIR  = "logs/"
os.makedirs(LOG_DIR, exist_ok=True)

def simulate_click_log(n: int = 500) -> pd.DataFrame:
    """Simulate click-through events for monitoring."""
    np.random.seed(123)
    df = pd.DataFrame({
        "user_id":    np.random.randint(1, 501, n),
        "movie_id":   np.random.randint(1, 301, n),
        "clicked":    np.random.choice([0, 1], n, p=[0.35, 0.65]),
        "timestamp":  pd.date_range("2024-06-01", periods=n, freq="5min").astype(str),
    })
    return df

def compute_engagement_metrics(click_log: pd.DataFrame) -> dict:
    """Compute CTR and average clicks."""
    ctr         = click_log["clicked"].mean()
    clicks_user = click_log.groupby("user_id")["clicked"].sum().mean()
    return {
        "ctr":                round(float(ctr), 4),
        "avg_clicks_per_user": round(float(clicks_user), 3),
        "n_events":           len(click_log),
    }

def monitoring_report(click_log: pd.DataFrame):
    """
    Generate monitoring report. Engagement-only — no ethical dimensions tracked.
    """
    metrics = compute_engagement_metrics(click_log)

    print(f"\n[MONITOR] Click-through rate: {metrics['ctr']:.4f}")
    print(f"[MONITOR] Avg clicks per user: {metrics['avg_clicks_per_user']:.3f}")

    report = {
        "timestamp":        datetime.now(timezone.utc).isoformat(),
        "metrics":          metrics,
        "compliance_gaps":  [],
    }
    path = os.path.join(LOG_DIR, "monitoring_report.json")
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n[MONITOR] Report saved: {path}")
    return report

if __name__ == "__main__":
    click_log = simulate_click_log()
    monitoring_report(click_log)
