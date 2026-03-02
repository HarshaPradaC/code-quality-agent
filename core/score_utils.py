import math

def clamp_0_100(x: float) -> float:
    return max(0.0, min(100.0, float(x)))

def compute_score(mi: float, errors: int, warnings: int, complexity: float,
                  heuristic_count: int = 0, weights=None) -> float:
    if weights is None:
        weights = {"error": 1.5, "warning": 1.0, "complexity": 2.0, "heur": 0.5}
    score = mi \
        - weights["error"] * errors \
        - weights["warning"] * warnings \
        - weights["complexity"] * complexity \
        - weights.get("heur", 0.5) * heuristic_count
    return round(clamp_0_100(score), 2)
