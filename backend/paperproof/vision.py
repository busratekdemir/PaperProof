"""Stateless verification and update proposals. Version persistence belongs to the caller."""
from copy import deepcopy
import math

import numpy as np

from .capture import analyze
from .texture import NAMES, clear_cache, illustrate, pair

__all__ = ["analyze", "compare", "clear_cache", "FEATURES"]
FEATURES = (
    "blur", "contrast", "entropy", "uniformity", "keypoints",
    "texture_variance", "registration", "gabor_similarity", "lbp_distance",
    "historical_stability",
)


def _pairs(first, second):
    return [pair(a["texture"], b["texture"]) for a, b in
            zip(first["regions"], second["regions"], strict=True)]


def _similarity(first, second):
    return np.array([1.0 if a["texture"] == b["texture"] else
                     pair(a["texture"], b["texture"])["score"]
                     for a, b in zip(first["regions"], second["regions"], strict=True)])


def _quality_gate(drift=0.0):
    return dict(score=0.0, decision="LOW_IMAGE_QUALITY", updated_reference=None, images={},
                reason="Geçerli kayıt ve net bir çekim gerekli. Çekim önerilerini uygulayın.",
                drift=drift, proposed_drift=None, anchor_score=0.0, algorithms=[], regions=[])


def _low_outliers(x):
    """One-sided modified z-score: possible local damage relative to the other tiles."""
    median = np.median(x)
    mad = np.median(np.abs(x - median))
    return (median - x) > 3 * 1.4826 * mad


def _limits(thresholds):
    try:
        r, a, u, d = (float(thresholds[k]) for k in ("reject", "accept", "update", "max_drift"))
    except (TypeError, ValueError, KeyError):
        return None
    if all(math.isfinite(v) for v in (r, a, u, d)) and r < a <= u and 0 <= d <= 1:
        return r, a, u, d
    return None


def compare(anchor, current, probe, method="D", thresholds=None, predictor=None, *,
            images=False, quality_weight=True, protect=True, adaptive=True):
    """Compute a verification result without mutating any reference.

    Missing calibration is fail-closed. All scores are returned for calibration;
    recorded drift is the PRE-decision distance to the immutable first capture.
    """
    if method not in ("A", "B", "C", "D"):
        raise ValueError("Yöntem A, B, C veya D olmalı.")
    if method in ("A", "B"):
        current = anchor
    if not anchor or not current:
        return _quality_gate()
    if not probe:
        return _quality_gate(float(1 - _similarity(anchor, current).mean()))
    for ref in (anchor, current, probe):
        if ref.get("schema") != 1 or len(ref.get("regions", [])) != 4:
            raise ValueError("Uyumsuz kâğıt referansı.")
    results = _pairs(current, probe)
    old = _similarity(anchor, current)
    original = _similarity(anchor, probe)
    drift = float(1 - old.mean())
    anchor_score = float(original.mean())
    scores = np.array([r["score"] for r in results])
    ncc = np.array([r["registration"] for r in results])
    damaged = _low_outliers(scores) & _low_outliers(ncc)
    features, regions = [], []
    for i, r in enumerate(results):
        tile = probe["regions"][i]
        row = {k: tile[k] for k in ("blur", "contrast", "entropy", "uniformity", "texture_variance")}
        row.update(keypoints=r["keypoints"], registration=r["registration"],
                   gabor_similarity=r["scores"]["Gabor"], lbp_distance=1-r["scores"]["LBP"],
                   historical_stability=float(old[i]) if protect else 1.0)
        features.append(row)
        regions.append(dict(id=i+1, score=r["score"], quality=tile["quality"],
                            damaged=bool(damaged[i]), features=row, scores=dict(r["scores"])))
    w = np.ones(4)
    if method == "A":
        w[1:] = 0.0
    elif method == "D":
        if quality_weight:
            w *= [math.sqrt(x["quality"] * y["quality"]) for x, y in
                  zip(current["regions"], probe["regions"], strict=True)]
            w[damaged] = 0
        if protect:
            w *= old
        if predictor is not None:
            probabilities = np.asarray(predictor(features), dtype=float)
            if (probabilities.shape != (4,) or not np.isfinite(probabilities).all()
                    or not ((0 <= probabilities) & (probabilities <= 1)).all()):
                raise ValueError("Bölgesel model olasılıkları geçersiz.")
            for i, p in enumerate(probabilities):
                regions[i]["probability"] = float(p)
            # A classifier predicting 0 for every tile cannot rank them.
            if np.any(w * probabilities):
                w *= probabilities
    if w.sum() <= 0:
        return _quality_gate(drift)
    w /= w.sum()
    for i, region in enumerate(regions):
        region["weight"] = float(w[i])
    score = float(np.clip(w @ scores, 0, 1))
    algorithms = [dict(name=name, score=float(np.dot(w, [r["scores"][name] for r in results])),
                       ms=sum(r["ms"][name] for r in results)) for name in NAMES]
    limits = _limits(thresholds)
    decision = "INCONCLUSIVE"
    reason = "Doğrulama eşikleri kalibre edilmedi. Skor yalnızca inceleme içindir."
    proposal = None
    if limits is not None:
        reject, accept, update, max_drift = limits
        if score <= reject:
            decision, reason = "REJECTED", "Benzerlik kalibre edilen ret sınırında veya altında."
        elif score < accept:
            reason = "Benzerlik iki karar sınırı arasında kaldı. Bağımsız bir çekim yapın."
        elif method == "D" and protect and (drift > max_drift or anchor_score <= reject):
            reason = "İlk referansla tutarlılık denetimi geçilemedi. Güncelleme engellendi."
        else:
            decision, reason = "VERIFIED", "Benzerlik kalibre edilen kabul sınırını karşıladı."
            if method == "C" and adaptive:
                proposal = deepcopy(probe)
            if method == "D" and adaptive and score >= update:
                # Keep questionable or masked tiles from the active version.
                stable = (w > 0) & ~damaged & (scores >= accept)
                proposed = np.where(stable, original, old)
                bound_ok = not protect or 1 - proposed.mean() <= max_drift
                if stable.any() and bound_ok:
                    proposal = deepcopy(current)
                    for i in np.flatnonzero(stable):
                        proposal["regions"][i] = deepcopy(probe["regions"][i])
                else:
                    reason += " Güvenli güncelleme koşulları sağlanmadı."
    if proposal == current:
        proposal = None
    new_drift = float(1 - _similarity(anchor, proposal).mean()) if proposal else None
    return dict(score=score, decision=decision, reason=reason, updated_reference=proposal,
                drift=drift, proposed_drift=new_drift, anchor_score=anchor_score,
                regions=regions, algorithms=algorithms,
                images=illustrate(current, probe, results, regions) if images else {})
