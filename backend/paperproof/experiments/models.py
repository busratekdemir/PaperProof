"""Train only on explicitly selected texture features and a separate tuning partition."""
from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd

from .dataset import paths

FEATURES = (
    "blur", "contrast", "entropy", "uniformity", "keypoints",
    "texture_variance", "registration", "gabor_similarity",
    "lbp_distance", "historical_stability",
)
ROOT = Path(__file__).resolve().parents[3]


def feature_frame(rows: list[dict]) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=FEATURES, dtype=float)
    if frame.empty or not np.isfinite(frame.to_numpy()).all():
        raise ValueError("Öğrenme için eksik veya geçersiz bölge özellikleri.")
    return frame


def _labeled(rows: list[dict]) -> pd.DataFrame:
    data = feature_frame(rows)
    data["match"] = [int(row["match"]) for row in rows]
    if set(data["match"]) != {0, 1}:
        raise ValueError("AutoML için her bölümde geçerli eş ve yabancı çiftler gerekli.")
    return data


class RegionPredictor:
    def __init__(self, model):
        self.model = model
        self.model.persist(models="best")

    def __call__(self, rows: list[dict]) -> list[float]:
        if not rows:
            return []
        return self.model.predict_proba(feature_frame(rows))[1].astype(float).tolist()


def fit(training: list[dict], tuning: list[dict], path: Path, seed: int):
    from autogluon.tabular import TabularPredictor

    train = _labeled(training)
    tune = _labeled(tuning)
    predictor = TabularPredictor(
        label="match", eval_metric="roc_auc", problem_type="binary",
        path=str(path), verbosity=1, positive_class=1,
    ).fit(
        train_data=train, tuning_data=tune, num_bag_folds=0, num_stack_levels=0,
        fit_weighted_ensemble=False, num_cpus=2, num_gpus=0,
        hyperparameters={
            "RF": {"n_estimators": 96, "random_state": seed},
            "XT": {"n_estimators": 96, "random_state": seed},
            "KNN": {"weights": "distance", "n_neighbors": min(5, len(train))},
        },
    )
    # Resolve equal AUCs by model name, never by wall-clock jitter or test metrics.
    board = predictor.leaderboard(silent=True).sort_values(["score_val", "model"], ascending=[False, True])
    if len(board) < 2:
        raise ValueError("AutoML en az iki modeli başarıyla eğitemedi.")
    leaderboard = board[["model", "score_val", "fit_time", "pred_time_val"]].to_dict("records")
    predictor.set_model_best(leaderboard[0]["model"], save_trainer=True)
    return RegionPredictor(predictor), leaderboard, predictor.model_best


@lru_cache(maxsize=3)
def _load(path: Path) -> RegionPredictor:
    from autogluon.tabular import TabularPredictor
    return RegionPredictor(TabularPredictor.load(str(path), verbosity=0))


def _snapshot(mode: str, root: Path):
    _, models, reports = paths(mode, Path(root))
    summary = reports / "summary.json"
    if not summary.is_file():
        return None
    info = json.loads(summary.read_text(encoding="utf-8"))
    run_id = info.get("run_id", "")
    if (info.get("mode") != mode or info.get("features") != list(FEATURES)
            or not re.fullmatch("[a-f0-9]{32}", run_id)):
        return None
    model_path = models / run_id
    if not (model_path / "predictor.pkl").is_file():
        return None
    return info["thresholds"], model_path


def load_calibration(mode: str, root: Path = ROOT) -> dict | None:
    snapshot = _snapshot(mode, root)
    return snapshot[0] if snapshot else None


def load_predictor(mode: str, root: Path = ROOT) -> RegionPredictor | None:
    snapshot = _snapshot(mode, root)
    return _load(snapshot[1]) if snapshot else None


def load_bundle(mode: str, root: Path = ROOT):
    """Read the published run once, even if a new experiment finishes concurrently."""
    snapshot = _snapshot(mode, root)
    return (snapshot[0], _load(snapshot[1])) if snapshot else ({}, None)
