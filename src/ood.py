def compute_uncertainty(intent_score, is_ood):
    u = 1.0 - float(intent_score)
    if is_ood:
        u += 0.25
    return max(0.0, min(1.0, u))
