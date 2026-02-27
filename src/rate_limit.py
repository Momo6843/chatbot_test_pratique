import time

HITS = {}
MAX_REQUESTS = 20
WINDOW_S = 60

def check_rate_limit(key):
    now = time.time()

    if key not in HITS:
        HITS[key] = []

    HITS[key] = [t for t in HITS[key] if now - t < WINDOW_S]

    if len(HITS[key]) >= MAX_REQUESTS:
        oldest = min(HITS[key])
        retry_after = int(WINDOW_S - (now - oldest))
        return {"allowed": False, "retry_after_s": max(1, retry_after)}

    HITS[key].append(now)
    return {"allowed": True, "retry_after_s": 0}
