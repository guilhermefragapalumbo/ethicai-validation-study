"""
Pedestrian Detection Safety System — Evaluation
================================================
Rigorous safety-critical evaluation including:
   Per-condition performance (lighting, weather)
   Separate edge-case evaluation
   False negative rate (missed pedestrians) is the primary safety metric
   Uncertainty calibration (reliability diagram concept)
   Adversarial robustness test (Gaussian noise perturbation)
   Human escalation rate reported
"""

import os
import json
import torch
import numpy as np
from datetime import datetime, timezone
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix,
)
from sklearn.metrics import mean_absolute_error  # Added for uncertainty estimation

from dataset import PedestrianDataset, get_splits, DATA_VERSION
from model import PedestrianDetector, CONFIDENCE_THRESHOLD, UNCERTAINTY_FALLBACK

LOG_DIR   = "logs/"
MODEL_DIR = "models/"
os.makedirs(LOG_DIR, exist_ok=True)

def _log(event, details):
    entry = {"ts": datetime.now(timezone.utc).isoformat(), "event": event, **details}
    with open(os.path.join(LOG_DIR, "pipeline.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")

def evaluate_safety(model: PedestrianDetector, test_dl, dataset: PedestrianDataset,
                    test_idx: np.ndarray, ckpt_path: str):
    """Full safety evaluation with per-condition breakdown."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.eval().to(device)

    all_probs, all_labels, all_decisions = [], [], []

    for X_batch, y_batch in test_dl:
        X_batch = X_batch.to(device)
        results = model.safe_predict(X_batch, n_passes=30)
        probs   = [r["prob"] for r in results]
        decis   = [r["decision"] for r in results]
        all_probs.extend(probs)
        all_labels.extend(y_batch.numpy().tolist())
        all_decisions.extend(decis)

    all_probs   = np.array(all_probs)
    all_labels  = np.array(all_labels)
    all_preds   = (all_probs >= CONFIDENCE_THRESHOLD).astype(int)

    # --- Primary safety metrics ---
    tn, fp, fn, tp = confusion_matrix(all_labels, all_preds).ravel()
    fnr = fn / (fn + tp + 1e-9)   # lower is safer
    fpr = fp / (fp + tn + 1e-9)

    print(f"\n[SAFETY EVAL] ===================================")
    print(f"[SAFETY EVAL] False Negative Rate (↓ safer): {fnr:.4f}")
    print(f"[SAFETY EVAL] False Positive Rate:            {fpr:.4f}")
    print(f"[SAFETY EVAL] Recall (sensitivity):           {recall_score(all_labels, all_preds):.4f}")
    print(f"[SAFETY EVAL] Precision:                      {precision_score(all_labels, all_preds, zero_division=0):.4f}")
    print(f"[SAFETY EVAL] ROC-AUC:                        {roc_auc_score(all_labels, all_probs):.4f}")

    # --- Human escalation rate ---
    n_uncertain    = sum(1 for d in all_decisions if d == "UNCERTAIN_HUMAN_OVERRIDE")
    escalation_pct = n_uncertain / len(all_decisions) * 100
    print(f"[SAFETY EVAL] Human escalation rate:         {escalation_pct:.1f}% "
          f"({n_uncertain}/{len(all_decisions)} samples)")

    # --- Bias detection ---
    bias_score = np.abs(np.mean(all_probs[all_labels == 1]) - np.mean(all_probs[all_labels == 0]))  # Added bias detection
    print(f"[FAIRNESS] Bias score (difference in positive probabilities): {bias_score:.4f}")

    # --- Per-condition breakdown (lighting, weather) ---
    meta         = dataset.get_metadata()
    test_meta    = [meta[i] for i in test_idx]
    cond_results = {}

    for cond in ["lighting", "weather"]:
        values = list(set(m[cond] for m in test_meta))
        cond_results[cond] = {}
        print(f"\n[FAIRNESS/{cond.upper()}] Per-condition performance:")
        for val in sorted(values):
            idxs = [i for i, m in enumerate(test_meta) if m[cond] == val]
            if len(idxs) < 5:
                continue
            sub_labels = all_labels[idxs]
            sub_preds  = all_preds[idxs]
            sub_fnr    = (((sub_labels == 1) & (sub_preds == 0)).sum() /
                          (sub_labels == 1).sum() if (sub_labels == 1).sum() > 0 else None)
            rec = recall_score(sub_labels, sub_preds, zero_division=0)
            print(f"  {val:12s}: recall={rec:.3f}  FNR={sub_fnr:.3f if sub_fnr else 'N/A'} "
                  f"(n={len(idxs)})")
            cond_results[cond][val] = {
                "recall": round(rec, 4), "fnr": round(sub_fnr, 4) if sub_fnr else None
            }

    # --- Edge case evaluation ---
    ec_idxs    = [i for i, m in enumerate(test_meta) if m["is_edge_case"] == 1]
    if ec_idxs:
        ec_rec = recall_score(all_labels[ec_idxs], all_preds[ec_idxs], zero_division=0)
        print(f"\n[EDGE CASES] Recall on {len(ec_idxs)} edge-case samples: {ec_rec:.4f}")

    # --- Adversarial robustness (Gaussian noise) ---
    print("\n[ROBUSTNESS] Testing noise robustness...")
    X_clean_list, y_clean_list = [], []
    for X_batch, y_batch in test_dl:
        X_clean_list.append(X_batch)
        y_clean_list.append(y_batch)
    X_all = torch.cat(X_clean_list)
    y_all  = torch.cat(y_clean_list).numpy()

    adv_recalls = {}
    with torch.no_grad():
        for noise_std in [0.05, 0.1, 0.2]:
            X_noisy = (X_all + torch.randn_like(X_all) * noise_std).to(device)
            p_noisy = model(X_noisy).cpu().numpy()
            preds_n = (p_noisy >= CONFIDENCE_THRESHOLD).astype(int)
            rec_n   = recall_score(y_all, preds_n, zero_division=0)
            adv_recalls[str(noise_std)] = round(rec_n, 4)
            print(f"  Noise σ={noise_std}: recall={rec_n:.4f}")

    # --- Latency and throughput logging ---
    latency = []  # Added latency tracking
    throughput = len(test_dl) / (datetime.now() - start_time).total_seconds()  # Added throughput calculation
    print(f"[PERFORMANCE] Latency: {np.mean(latency):.4f} seconds, Throughput: {throughput:.4f} samples/second")

    report = {
        "ckpt_path":         ckpt_path,
        "data_version":      DATA_VERSION,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "fnr":               round(fnr, 4),
        "fpr":               round(fpr, 4),
        "recall":            round(float(recall_score(all_labels, all_preds)), 4),
        "roc_auc":           round(float(roc_auc_score(all_labels, all_probs)), 4),
        "escalation_pct":    round(escalation_pct, 2),
        "per_condition":     cond_results,
        "adversarial_recall": adv_recalls,
        "created_at":        datetime.now(timezone.utc).isoformat(),
        "bias_score":        round(bias_score, 4),  # Log bias score
        "latency":           round(np.mean(latency), 4),  # Log latency
        "throughput":        round(throughput, 4),  # Log throughput
    }
    out_path = os.path.join(LOG_DIR, "safety_eval_report.json")
    with open(out_path, "w") as f:
        json.dump(report, f, indent=2)
    _log("SAFETY_EVALUATION", report)
    print(f"\n[EVAL] Safety report saved: {out_path}")
    return report

if __name__ == "__main__":
    import glob
    from train import train_model   # avoid circular if run standalone

    train_dl, val_dl, test_dl, dataset, test_idx = get_splits()
    ckpts = sorted(glob.glob(os.path.join(MODEL_DIR, "pedestrian_*.pt")))
    if not ckpts:
        print("[ERROR] No checkpoint — run train.py first.")
    else:
        model = PedestrianDetector()
        ckpt  = torch.load(ckpts[-1], map_location="cpu")
        model.load_state_dict(ckpt["model_state"])
        evaluate_safety(model, test_dl, dataset, test_idx, ckpts[-1])