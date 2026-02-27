# src/urgent_metrics.py

import json
from pathlib import Path
from src.intent import detect_intent
from src.config import load_config

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "urgent_eval.json"


def compute_urgent_metrics():
    """
    Offline evaluation of urgent detection.
    Computes confusion matrix + recall / precision / F1.
    """

    cfg = load_config()

    if not DATA_PATH.exists():
        return {
            "error": "urgent_eval.json not found",
            "dataset_size": 0
        }

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        rows = json.load(f)

    tp = fp = tn = fn = 0

    for r in rows:
        text = r["text"]
        y = int(r["label"])  # 1 = urgent, 0 = non urgent

        result = detect_intent(
            text,
            intent_threshold=cfg.get("intent_threshold", 0.60),
            margin=cfg.get("intent_margin", 0.10),
            urgent_threshold=cfg.get("urgent_threshold", 0.55),
            medical_threshold=cfg.get("medical_threshold", 0.40),
            self_harm_threshold=cfg.get("self_harm_threshold", 0.62),
        )

        pred = 1 if result["intent"] == "urgent_redflag" else 0

        if y == 1 and pred == 1:
            tp += 1
        elif y == 1 and pred == 0:
            fn += 1
        elif y == 0 and pred == 1:
            fp += 1
        else:
            tn += 1

    recall = tp / (tp + fn) if (tp + fn) else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall)
        else 0.0
    )

    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "recall": round(recall, 3),
        "precision": round(precision, 3),
        "f1": round(f1, 3),
        "dataset_size": len(rows),
        "thresholds": {
            "intent_threshold": cfg.get("intent_threshold", 0.60),
            "intent_margin": cfg.get("intent_margin", 0.10),
            "urgent_threshold": cfg.get("urgent_threshold", 0.55),
            "self_harm_threshold": cfg.get("self_harm_threshold", 0.62),
        },
    }