"""Full CPU experiment. The test partition remains untouched until all gates are frozen."""
from __future__ import annotations

from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import shutil
from time import perf_counter
import uuid

import pandas as pd
import psutil

from .dataset import Capture, Dataset, paths, read_dataset, split_papers, trials
from .metrics import calibrate, decision, interval, metrics, paired, resample_papers
from .models import FEATURES, ROOT, fit
from .plots import charts, csv

METHODS = ("A", "B", "C", "D")
ABLATIONS = {
    "D−kalite": {"quality_weight": False},
    "D−AutoML": {"predictor": None},
    "D−uyarlama": {"adaptive": False},
    "D−koruma": {"protect": False},
}
ALGORITHMS = ("LBP", "Gabor", "ORB", "SIFT", "NCC", "FFT")
NAMES = [*METHODS, *ABLATIONS, *ALGORITHMS]


def _reader():
    from .. import vision

    @lru_cache(maxsize=96)
    def prepared(shot: Capture):
        start = perf_counter()
        ref = vision.analyze(shot.read(), images=False)["reference"]
        if ref is None and shot.sequence == 0:
            raise ValueError(f"{shot.paper_id} kayıt karesi yetersiz. Kaydı yeniden çekin.")
        return ref, (perf_counter() - start) * 1000
    return prepared


def _region_rows(group: Dataset, seed: int) -> tuple[list[dict], int]:
    """Use earlier genuine shots as teacher-forced history only on train and tune."""
    from .. import vision

    prepared = _reader()
    rows = []
    invalid = 0
    for claim, shot in trials(group, seed):
        ref, _ = prepared(group[claim][0])
        probe, _ = prepared(shot)
        if probe is None:
            invalid += 1
            continue
        history = [s for s in group[claim] if s.sequence < shot.sequence and not s.photocopy]
        current = next(r for r, _ in map(prepared, reversed(history)) if r is not None)
        result = vision.compare(ref, current, probe, method="D", images=False)
        for region in result["regions"]:
            rows.append({**region["features"], "match": shot.genuine(claim)})
    prepared.cache_clear()
    vision.clear_cache()
    return rows, invalid


def _score(group: Dataset, seed: int, predictor, limits: dict | None = None) -> dict[str, list]:
    from .. import vision

    prepared = _reader()
    scores = defaultdict(list)
    process = psutil.Process()
    step = 0
    previous = None
    for claim, shot in trials(group, seed):
        anchor, _ = prepared(group[claim][0])
        probe, elapsed = prepared(shot)
        if previous != claim:
            current = dict.fromkeys([*METHODS, *ABLATIONS], anchor)
            previous = claim
            step = 0
        step += 1
        base = dict(
            claim=claim, probe=shot.paper_id, genuine=shot.genuine(claim), step=step,
            sequence=shot.sequence, lighting=shot.lighting, condition=shot.condition,
            angle=shot.angle, session=shot.session,
        )
        for name in current:
            method = name[0]
            options = {"predictor": predictor if method == "D" else None, **ABLATIONS.get(name, {})}
            thresholds = limits[name] if limits is not None else None
            if limits is not None:
                # Time the cold comparison for each method. Do not reward shared vision caches.
                vision.clear_cache()
            start = perf_counter()
            result = vision.compare(anchor, current[name], probe, method=method,
                                    thresholds=thresholds, images=False, **options)
            latency = elapsed + (perf_counter() - start) * 1000
            memory = process.memory_info().rss / (1024 ** 2)
            updated = result["updated_reference"] is not None
            if updated:
                current[name] = result["updated_reference"]
            scores[name].append({
                **base, "name": name, "score": result["score"], "decision": result["decision"],
                "anchor_score": result["anchor_score"], "updated": updated,
                "drift": result["proposed_drift"] if updated else result["drift"],
                "latency_ms": latency, "memory_mb": memory,
            })
            if method == "B":
                by_name = {a["name"]: a for a in result["algorithms"]}
                for alg in ALGORITHMS:
                    if probe is None:
                        score, time, status = 0.0, 0.0, "LOW_IMAGE_QUALITY"
                    else:
                        score, time = by_name[alg]["score"], by_name[alg]["ms"]
                        status = decision(score, limits[alg]) if limits else "INCONCLUSIVE"
                    scores[alg].append({
                        **base, "name": alg, "score": score, "decision": status, "anchor_score": score,
                        "updated": False, "drift": 0.0, "latency_ms": time, "memory_mb": memory,
                    })
    prepared.cache_clear()
    vision.clear_cache()
    return dict(scores)


def _statistics(scores, seed):
    frames = {n: pd.DataFrame(scores[n]) for n in NAMES}
    results, bootstrap = {}, {}
    for name, frame in frames.items():
        results[name] = metrics(frame)
        bootstrap[name] = resample_papers(frame, seed)
        results[name]["ci"] = {k: interval(v) for k, v in bootstrap[name].items()}

    strata = []
    for name in METHODS:
        for factor in ("lighting", "condition", "angle", "session"):
            for level, part in frames[name].groupby(factor):
                if str(level):
                    strata.append({"factor": factor, "level": level, **metrics(part)})
    return results, paired(results, bootstrap), strata


@contextmanager
def _lock(runs: Path):
    """Auto-released even when a training process is interrupted (macOS/Linux)."""
    import fcntl
    with (runs / ".experiment.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("Bu veri türü için bir deney zaten çalışıyor.") from error
        yield


def _publish(summary: dict, out: Path, reports: Path) -> None:
    # Copy only the artifacts owned by this run. Never touch independent chain exports.
    reports.mkdir(parents=True, exist_ok=True)
    summary["files"] = sorted(p.name for p in out.iterdir() if p.is_file()) + ["summary.json"]
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    # Summary is the commit marker. Only complete models and plots become discoverable.
    for name in summary["files"]:
        temp = reports / f".{name}.{summary['run_id']}.tmp"
        shutil.copyfile(out / name, temp)
        os.replace(temp, reports / name)


def run_experiment(mode: str = "demo", root: Path = ROOT, seed: int = 42) -> dict:
    root = Path(root).resolve()
    data_dir, models, reports = paths(mode, root)
    runs = root / "experiments" / mode
    runs.mkdir(parents=True, exist_ok=True)
    with _lock(runs):
        start = perf_counter()
        run_id = uuid.uuid4().hex
        manifest = data_dir / "manifest.csv"
        manifest_bytes = manifest.read_bytes() if manifest.is_file() else b""
        data = read_dataset(mode, root)
        groups = split_papers(data, seed)
        warnings = []
        if mode == "demo":
            warnings.append("DEMO • Yapay lif dokuları. Gerçek kâğıt başarısı veya hipotez kanıtı değildir.")
        if len(data) < 100:
            warnings.append("100 kâğıttan az veri. Pilot bulgular ve güven aralıkları genelleme için yetersiz.")
        if len(groups["test"]) < 5:
            warnings.append("Çok az bağımsız test kâğıdı var. Bootstrap aralıkları tek değere daralabilir.")
        train, missing_train = _region_rows(groups["train"], seed)
        tune, missing_tune = _region_rows(groups["tune"], seed)
        if missing_train + missing_tune:
            warnings.append(f"Eğitim/seçimde {missing_train + missing_tune} düşük kaliteli çift özellik üretmedi.")
        predictor, board, best = fit(train, tune, models / run_id, seed)
        validation = _score(groups["calibration"], seed, predictor)
        limits = {name: calibrate(validation[name]) for name in NAMES}
        test = _score(groups["test"], seed, predictor, limits)
        results, comparisons, strata = _statistics(test, seed)
        if manifest.read_bytes() != manifest_bytes:
            raise ValueError("Deney sırasında manifest değişti. Yeni veriyle tekrar çalıştırın.")
        summary = {
            "mode": mode, "label": "DEMO" if mode == "demo" else "GERÇEK",
            "run_id": run_id, "created_at": datetime.now(timezone.utc).isoformat(),
            "papers": len(data), "images": sum(map(len, data.values())), "seed": seed,
            "splits": {k: len(g) for k, g in groups.items()},
            "thresholds": limits, "methods": [results[k] for k in METHODS],
            "ablations": [results[k] for k in ABLATIONS], "algorithms": [results[k] for k in ALGORITHMS],
            "leaderboard": board, "best_model": best, "features": list(FEATURES),
            "train_regions": len(train), "tune_regions": len(tune),
            "warnings": warnings, "bootstrap_draws": 1000, "paired": comparisons,
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "platform": platform.machine(), "python": platform.python_version(),
            "packages": {k: version(k) for k in ["autogluon.tabular", "opencv-contrib-python-headless",
                                                   "scikit-learn", "pandas", "numpy", "scipy"]},
        }
        out = runs / run_id
        out.mkdir()
        csv([{"paper_id": pid, "split": split, "family_id": shots[0].family, "sequence": s.sequence,
              "sha256": s.digest} for split, group in groups.items() for pid, shots in group.items()
             for s in shots], out, "partitions")
        csv([{"name": k, **v} for k, v in limits.items()], out, "thresholds")
        csv([r for name in NAMES for r in validation[name]], out, "calibration")
        frame = csv([r for name in NAMES for r in test[name]], out, "trials")
        csv(comparisons, out, "paired")
        csv(strata, out, "conditions")
        csv([{"name": name, "metric": k, "low": v[0], "high": v[1]}
             for name, rec in results.items() for k, v in rec["ci"].items() if v], out, "bootstrap")
        charts(summary, frame, out)
        summary["duration_s"] = perf_counter() - start
        _publish(summary, out, reports)
        return summary
