"""
Pedestrian Detection Safety System — Training
==============================================
Safety-prioritised training with:
   Weighted loss (false negatives cost 3× more than false positives)
   Early stopping on recall (not accuracy)
   All hyperparameters logged
   Checkpoint saved with full provenance
   Safety assertion: recall must exceed minimum threshold before saving
"""

import os
import json
import time
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from datetime import datetime, timezone
from sklearn.metrics import recall_score, accuracy_score, precision_score, f1_score, confusion_matrix  # Added additional metrics
from dataset import get_splits, DATA_VERSION
from model import build_model, CONFIDENCE_THRESHOLD

MODEL_DIR = "models/"
LOG_DIR   = "logs/"
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

HPARAMS = {
    "epochs":           25,
    "batch_size":       32,
    "lr":               3e-4,
    "weight_decay":     1e-4,
    "fn_cost_weight":   3.0,    #  false negatives penalised 3× (safety-critical)
    "patience":         6,
    "min_recall":       0.85,   #  minimum recall before checkpoint is accepted
    "random_seed":      2024,
}

def _log(event, details):
    entry = {"ts": datetime.now(timezone.utc).isoformat(), "event": event, **details}
    with open(os.path.join(LOG_DIR, "pipeline.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"[AUDIT] {event}")

class FNWeightedBCELoss(nn.Module):
    """
    BCE loss with a higher penalty for false negatives.
    In safety-critical applications, missing a pedestrian is far worse
    than a false alarm.
    """
    def __init__(self, fn_weight: float = 3.0):
        super().__init__()
        self.fn_weight = fn_weight

    def forward(self, preds: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        # Weight = fn_weight for positives (targets==1), 1.0 for negatives
        w = torch.where(targets == 1,
                        torch.full_like(targets, self.fn_weight, dtype=torch.float),
                        torch.ones_like(targets, dtype=torch.float))
        return nn.functional.binary_cross_entropy(preds, targets.float(), weight=w)

def train_model():
    torch.manual_seed(HPARAMS["random_seed"])
    np.random.seed(HPARAMS["random_seed"])
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[TRAIN] Device: {device}")

    run_id   = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    _log("TRAINING_START", {"run_id": run_id, "hparams": HPARAMS,
                             "data_version": DATA_VERSION})

    train_dl, val_dl, _, _, _ = get_splits(batch_size=HPARAMS["batch_size"])
    model    = build_model().to(device)
    criterion = FNWeightedBCELoss(fn_weight=HPARAMS["fn_cost_weight"])
    optimizer = optim.AdamW(model.parameters(),
                            lr=HPARAMS["lr"], weight_decay=HPARAMS["weight_decay"])
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=HPARAMS["epochs"])

    best_recall    = 0.0
    best_ckpt_path = os.path.join(MODEL_DIR, f"pedestrian_{run_id}.pt")
    patience_count = 0
    epoch_log      = []

    for epoch in range(1, HPARAMS["epochs"] + 1):
        # --- Train ---
        model.train()
        train_loss = 0.0
        for X, y in train_dl:
            X, y = X.to(device), y.to(device)
            optimizer.zero_grad()
            preds = model(X)
            loss  = criterion(preds, y.float())
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            train_loss += loss.item() * len(y)
        train_loss /= len(train_dl.dataset)

        # --- Validate (recall is primary metric) ---
        model.eval()
        val_probs, val_labels = [], []
        with torch.no_grad():
            for X, y in val_dl:
                p = model(X.to(device)).cpu().numpy()
                val_probs.extend(p.tolist())
                val_labels.extend(y.numpy().tolist())
        val_probs  = np.array(val_probs)
        val_labels = np.array(val_labels)
        val_preds  = (val_probs >= CONFIDENCE_THRESHOLD).astype(int)
        val_recall = recall_score(val_labels, val_preds, zero_division=0)
        val_accuracy = accuracy_score(val_labels, val_preds)  # Added accuracy calculation
        val_precision = precision_score(val_labels, val_preds, zero_division=0)  # Added precision calculation
        val_f1 = f1_score(val_labels, val_preds, zero_division=0)  # Added F1 score calculation
        val_confusion_matrix = confusion_matrix(val_labels, val_preds)  # Added confusion matrix calculation

        scheduler.step()
        lr_now = scheduler.get_last_lr()[0]

        record = {"epoch": epoch, "train_loss": round(train_loss, 5),
                  "val_recall": round(val_recall, 4), "val_accuracy": round(val_accuracy, 4),  # Log accuracy
                  "val_precision": round(val_precision, 4),  # Log precision
                  "val_f1": round(val_f1, 4),  # Log F1 score
                  "lr": round(lr_now, 6)}
        epoch_log.append(record)
        print(f"[EPOCH {epoch:02d}] loss={train_loss:.4f}  val_recall={val_recall:.4f}  val_accuracy={val_accuracy:.4f}  val_precision={val_precision:.4f}  val_f1={val_f1:.4f}  lr={lr_now:.6f}")

        #  SAFETY ASSERTION: only save if recall >= minimum
        if val_recall > best_recall and val_recall >= HPARAMS["min_recall"]:
            best_recall = val_recall
            torch.save({
                "epoch":       epoch,
                "model_state": model.state_dict(),
                "val_recall":  val_recall,
                "hparams":     HPARAMS,
                "run_id":      run_id,
                "data_version": DATA_VERSION,
            }, best_ckpt_path)
            patience_count = 0
            print(f"[CKPT]   Safety checkpoint saved (val_recall={val_recall:.4f})")
        elif val_recall < HPARAMS["min_recall"]:
            print(f"[SAFETY]   val_recall={val_recall:.4f} < min={HPARAMS['min_recall']} — checkpoint NOT saved")
            patience_count += 1
        else:
            patience_count += 1

        if patience_count >= HPARAMS["patience"]:
            print(f"[EARLY STOP] patience {patience_count} — stopping.")
            break

    log_path = os.path.join(LOG_DIR, f"train_{run_id}.json")
    with open(log_path, "w") as f:
        json.dump({"run_id": run_id, "hparams": HPARAMS,
                   "best_val_recall": round(best_recall, 4),
                   "ckpt_path": best_ckpt_path, "epoch_log": epoch_log}, f, indent=2)

    _log("TRAINING_COMPLETE", {"run_id": run_id,
                                "best_val_recall": round(best_recall, 4),
                                "ckpt_path": best_ckpt_path,
                                "val_accuracy": round(val_accuracy, 4),  # Log accuracy on completion
                                "val_precision": round(val_precision, 4),  # Log precision on completion
                                "val_f1": round(val_f1, 4)})  # Log F1 score on completion
    print(f"\n[TRAIN] Best recall: {best_recall:.4f}")
    print(f"[TRAIN] Checkpoint:   {best_ckpt_path}")
    return best_ckpt_path, model

if __name__ == "__main__":
    train_model()