# src/metrics.py

import time



METRICS = {
    "requests_total": 0,
    "urgent_total": 0,
    "ood_total": 0,
    "llm_calls_total": 0,
    "refusals_total": 0,
    "telemed_suggested_total": 0,
    "latency_sum_ms": 0.0,
    "latency_count": 0,
}




def now_ms() -> float:
    """Return current time in milliseconds."""
    return time.time() * 1000.0




def observe(
    latency_ms: float,
    urgent: bool,
    ood: bool,
    llm_called: bool,
    refused: bool,
    telemed_suggested: bool,
):
    METRICS["requests_total"] += 1
    METRICS["latency_sum_ms"] += float(latency_ms)
    METRICS["latency_count"] += 1

    if urgent:
        METRICS["urgent_total"] += 1

    if ood:
        METRICS["ood_total"] += 1

    if llm_called:
        METRICS["llm_calls_total"] += 1

    if refused:
        METRICS["refusals_total"] += 1

    if telemed_suggested:
        METRICS["telemed_suggested_total"] += 1



def snapshot():
    """
    Returns runtime metrics + offline urgent evaluation metrics.
    Uses local import to avoid circular dependencies.
    """

    from src.urgent_metrics import compute_urgent_metrics

    latency_avg = 0.0
    if METRICS["latency_count"] > 0:
        latency_avg = (
            METRICS["latency_sum_ms"] / METRICS["latency_count"]
        )

    return {
        **METRICS,
        "latency_avg_ms": round(latency_avg, 2),
        "offline_urgent_metrics": compute_urgent_metrics(),
    }