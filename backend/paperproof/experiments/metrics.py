"""Thresholds are estimated only on calibration sheets. All trials enter the denominators."""
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve


def calibrate(rows: list[dict]) -> dict[str, float]:
    """Conservative empirical operating point, with room to abstain."""
    valid = [r for r in rows if r["decision"] != "LOW_IMAGE_QUALITY"]
    positive = [r for r in valid if r["genuine"]]
    negative = [r for r in valid if not r["genuine"]]
    if not positive or not negative:
        raise ValueError("Kalibrasyon için geçerli eş ve yabancı denemeler gerekli.")
    hi = max(r["score"] for r in negative)
    lo = min(r["score"] for r in positive)
    # In overlap the gate is strictly above all observed impostor scores.
    # A value just above 1 deliberately disables acceptance on non-informative features.
    accept = (lo + hi) / 2 if lo > hi else float(np.nextafter(hi, np.inf))
    reject = hi if lo > hi else float(np.nextafter(lo, -np.inf))
    return {
        "reject": reject,
        "accept": accept,
        "update": max(accept, float(np.median([r["score"] for r in positive]))),
        "max_drift": float(np.quantile([1 - r["anchor_score"] for r in positive], 0.95)),
    }


def decision(score: float, limits: dict[str, float]) -> str:
    if score >= limits["accept"]:
        return "VERIFIED"
    return "REJECTED" if score <= limits["reject"] else "INCONCLUSIVE"


def _roc(y: np.ndarray, scores: np.ndarray) -> tuple[float, float]:
    fpr, tpr, _ = roc_curve(y, scores, drop_intermediate=False)
    fnr = 1 - tpr
    gap = fpr - fnr
    idx = int(np.searchsorted(gap, 0))
    eer = float(np.interp(0.0, gap[idx-1:idx+1], fpr[idx-1:idx+1]))
    return float(roc_auc_score(y, scores)), eer


def metrics(df: pd.DataFrame) -> dict:
    """ROC uses all scores (0 for failed captures), operating rates use final decisions."""
    y = df.genuine.to_numpy(bool)
    d = df.decision.to_numpy()
    yes = d == "VERIFIED"
    maybe = d == "INCONCLUSIVE"
    low = d == "LOW_IMAGE_QUALITY"
    abstain = maybe | low
    tp, fp = int((yes & y).sum()), int((yes & ~y).sum())
    p, n = int(y.sum()), int((~y).sum())
    auc, eer = _roc(y, df.score.to_numpy()) if p and n else (None, None)
    return {
        "name": df["name"].iloc[0],
        "n": int(len(y)), "genuine": p, "impostor": n, "tp": tp, "fp": fp,
        "far": fp / n if n else None,
        "far_upper": int(((yes | abstain) & ~y).sum()) / n if n else None,
        "frr": (p - tp) / p if p else None,
        "frr_rejected": int(((d == "REJECTED") & y).sum()) / p if p else None,
        "eer": eer, "auc": auc,
        "precision": tp / (tp + fp) if (tp + fp) else 0.0,
        "recall": tp / p if p else None,
        "f1": (2 * tp) / (p + tp + fp) if p else None,
        "inconclusive": float(maybe.mean()), "low_quality": float(low.mean()),
        "abstention": float(abstain.mean()),
        "drift": float(df.drift.mean()), "max_drift": float(df.drift.max()),
        "latency_ms": float(df.latency_ms.mean()),
        "p95_ms": float(df.latency_ms.quantile(.95)),
        "memory_mb": float(df.memory_mb.max()), "updates": int(df.updated.sum())
    }


def resample_papers(df: pd.DataFrame, seed: int, iterations: int = 1000) -> dict[str, np.ndarray]:
    """Identity bootstrap. A dyad i!=j gets c_i*c_j, originals and targeted copies get c_i."""
    ids = sorted(set(df.claim) | set(df.probe))
    index = {pid: pos for pos, pid in enumerate(ids)}
    claim = df.claim.map(index).to_numpy()
    probe = df.probe.map(index).to_numpy()
    y = df.genuine.to_numpy(bool)
    d = df.decision.to_numpy()
    # Same multinomial draws across methods make the bootstrap paired.
    counts = np.random.default_rng(seed).multinomial(len(ids), [1 / len(ids)] * len(ids), size=iterations)
    subsets = {
        "far": (d == "VERIFIED", ~y),
        "frr": (d != "VERIFIED", y),
        "drift": (df.drift.to_numpy(), np.ones(len(df), bool)),
        "inconclusive": (d == "INCONCLUSIVE", np.ones(len(df), bool)),
    }
    result = {k: np.full(iterations, np.nan) for k in subsets}
    for begin in range(0, iterations, 50):
        sl = slice(begin, begin + 50)
        w = counts[sl, claim] * np.where(claim == probe, 1, counts[sl, probe])
        for k, (value, group) in subsets.items():
            den = w[:, group].sum(axis=1)
            num = (w * (value * group)).sum(axis=1)
            np.divide(num, den, out=result[k][sl], where=den > 0)
    return result


def interval(values: np.ndarray) -> list[float] | None:
    finite = values[np.isfinite(values)]
    return np.quantile(finite, [.025, .975]).tolist() if finite.size else None


def paired(results: dict, bootstrap: dict[str, dict[str, np.ndarray]]) -> list[dict]:
    rows = []
    comparisons = [(b, a) for a, b in combinations("ABCD", 2)]
    comparisons.extend(("D", name) for name in bootstrap if name not in ("A", "B", "C", "D"))
    for left, right in comparisons:
        for metric, left_values in bootstrap[left].items():
            differences = left_values - bootstrap[right][metric]
            ci = interval(differences)
            rows.append({
                "left": left, "right": right, "metric": metric,
                "difference": results[left][metric] - results[right][metric],
                "ci_low": ci[0] if ci else None, "ci_high": ci[1] if ci else None,
                "valid_draws": int(np.isfinite(differences).sum()),
            })
    return rows
