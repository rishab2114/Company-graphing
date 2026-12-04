"""Small, reproducible statistics for Experiment 1 (stdlib only).

Every function returns None instead of a number when the input cannot
support one, following the ``None``-not-0 convention in benchmark.py.
"""

from __future__ import annotations

import math
import platform
import random
from statistics import mean, stdev

# Two-sided 90% t quantiles (t_0.95) for df 1..30; df > 30 uses the df=30 value,
# which is slightly conservative.
_T95 = (6.314, 2.920, 2.353, 2.132, 2.015, 1.943, 1.895, 1.860, 1.833, 1.812,
        1.796, 1.782, 1.771, 1.761, 1.753, 1.746, 1.740, 1.734, 1.729, 1.725,
        1.721, 1.717, 1.714, 1.711, 1.708, 1.706, 1.703, 1.701, 1.699, 1.697)

BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 0
MIN_N = 6  # below this, no interval is computed and the result is "inconclusive"


def t_quantile_90(df: int) -> float:
    if df < 1:
        raise ValueError("df must be at least 1")
    return _T95[min(df, 30) - 1]


def t_interval_90(values: list[float]) -> tuple[float, float] | None:
    n = len(values)
    if n < 2:
        return None
    m, s = mean(values), stdev(values)
    half = t_quantile_90(n - 1) * s / math.sqrt(n)
    return (m - half, m + half)


def bootstrap_ci_90(values: list[float], resamples: int = BOOTSTRAP_RESAMPLES,
                    seed: int = BOOTSTRAP_SEED) -> tuple[float, float] | None:
    """Percentile bootstrap of the mean. Draws use ``int(rng.random() * n)``
    so results do not depend on ``random.choices`` internals."""
    n = len(values)
    if n == 0:
        return None
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        means.append(sum(values[int(rng.random() * n)] for _ in range(n)) / n)
    means.sort()
    lo = means[int(math.floor(0.05 * resamples))]
    hi = means[int(math.ceil(0.95 * resamples)) - 1]
    return (lo, hi)


def sign_test(diffs: list[float]) -> dict:
    """Two-sided exact sign test; ties (diff == 0) are dropped."""
    wins = sum(1 for d in diffs if d > 0)
    losses = sum(1 for d in diffs if d < 0)
    n = wins + losses
    if n == 0:
        return {"wins": 0, "losses": 0, "ties": len(diffs), "n_eff": 0, "p": None}
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return {"wins": wins, "losses": losses, "ties": len(diffs) - n, "n_eff": n,
            "p": min(1.0, 2 * tail)}


def binomial_upper_p(successes: int, n: int, p0: float) -> float | None:
    """P(X >= successes) for X ~ Binomial(n, p0)."""
    if n == 0:
        return None
    return sum(math.comb(n, i) * p0 ** i * (1 - p0) ** (n - i) for i in range(successes, n + 1))


def cohen_kappa(a: list[str], b: list[str]) -> dict:
    if len(a) != len(b):
        raise ValueError("kappa needs paired labels of equal length")
    n = len(a)
    if n == 0:
        return {"kappa": None, "agreement": None, "n": 0}
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    cats = set(a) | set(b)
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    kappa = None if pe >= 1 else (po - pe) / (1 - pe)
    return {"kappa": kappa, "agreement": po, "n": n}


def median(values: list[float]) -> float | None:
    v = sorted(values)
    if not v:
        return None
    mid = len(v) // 2
    return v[mid] if len(v) % 2 else (v[mid - 1] + v[mid]) / 2


def environment() -> dict:
    return {"python": platform.python_version(), "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
            "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_method": "percentile"}
