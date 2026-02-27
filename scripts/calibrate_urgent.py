import json
from pathlib import Path

from src.config import load_config, save_config
from src.intent import detect_intent

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "urgent_eval.json"

def evaluate_threshold(cfg, urgent_threshold):
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        rows = json.load(f)

    tp = fp = tn = fn = 0
    for r in rows:
        text = r["text"]
        y = int(r["label"])

        pred_intent = detect_intent(
            text,
            threshold=cfg.get("intent_threshold", 0.60),
            margin=cfg.get("intent_margin", 0.10),
            urgent_threshold=urgent_threshold,
        )["intent"]
        pred = 1 if pred_intent == "urgent_redflag" else 0

        if y == 1 and pred == 1: tp += 1
        elif y == 1 and pred == 0: fn += 1
        elif y == 0 and pred == 1: fp += 1
        else: tn += 1

    recall = tp/(tp+fn) if (tp+fn) else 0.0
    precision = tp/(tp+fp) if (tp+fp) else 0.0
    f1 = (2*precision*recall/(precision+recall)) if (precision+recall) else 0.0
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn, "recall": recall, "precision": precision, "f1": f1}

def main():
    cfg = load_config()

    # Grid search: prioritize recall, then precision, then F1
    candidates = [round(x, 2) for x in [0.40,0.42,0.44,0.46,0.48,0.50,0.52,0.54,0.56,0.58,0.60,0.62,0.64,0.66,0.68,0.70]]
    results = []
    for t in candidates:
        m = evaluate_threshold(cfg, t)
        results.append((t, m))

    # Choose best by: max recall, then max precision, then max f1
    results.sort(key=lambda x: (x[1]["recall"], x[1]["precision"], x[1]["f1"]), reverse=True)
    best_t, best_m = results[0]

    cfg["urgent_threshold"] = best_t
    save_config(cfg)

    print("Best urgent_threshold:", best_t)
    print("Metrics:", best_m)
    print("config.json updated.")

if __name__ == "__main__":
    main()
