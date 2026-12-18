"""No downloadable corpus is needed to test experiment isolation and statistics."""
from __future__ import annotations

import csv
from pathlib import Path
import shutil

import cv2
import numpy as np
import pandas as pd
import pytest

from paperproof.experiments import load_bundle, load_calibration, load_predictor
from paperproof.experiments.dataset import paths, read_dataset, split_papers, trials
from paperproof.experiments.metrics import calibrate, decision, metrics, resample_papers
from paperproof.experiments.models import FEATURES, feature_frame, fit
from paperproof.experiments.runner import _statistics, NAMES, _publish


def fixture_dataset(root: Path, n=10, copies=False):
    raw = root / "datasets" / "raw"
    raw.mkdir(parents=True)
    rows = []
    for i in range(n):
        for j in range(3 if copies else 2):
            name = f"p{i}_{j}.png"
            img = np.random.default_rng(10 * i + j).integers(0, 255, (32, 32), dtype=np.uint8)
            assert cv2.imwrite(str(raw / name), img)
            rows.append([f"P{i}", name, j, "backlit", "clean" if j != 2 else "photocopy", ""])
    manifest = raw / "manifest.csv"
    with manifest.open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["paper_id", "path", "sequence", "lighting", "condition", "family_id"])
        writer.writerows(rows)
    return manifest


def test_split_before_pairs_and_no_enrollment_probes(tmp_path):
    manifest = fixture_dataset(tmp_path, n=11)
    # Two related sheets must move together even when assigned different identities.
    lines = manifest.read_text().splitlines()
    for i in range(1, 5):
        lines[i] += "household"
    manifest.write_text("\n".join(lines))
    data = read_dataset("real", tmp_path)
    split = split_papers(data, 42)
    assert split == split_papers(dict(reversed(data.items())), 42)
    seen = set()
    for name, group in split.items():
        assert not seen.intersection(group)
        assert ("P0" in group) == ("P1" in group)
        seen.update(group)
        cases = list(trials(group, 42))
        assert all(k in group and s.paper_id in group and s.sequence > 0 for k, s in cases)
        assert {shot.genuine(k) for k, shot in cases} == {False, True}
    assert seen == set(data)


def test_photocopies_are_targeted_negative_only(tmp_path):
    manifest = fixture_dataset(tmp_path, copies=True)
    data = read_dataset("real", tmp_path)
    copies = [(k, s) for k, s in trials(data, 17) if s.photocopy]
    assert len(copies) == 10
    assert all(k == s.paper_id and not s.genuine(k) for k, s in copies)
    manifest.write_text(manifest.read_text().replace("clean", "photocopy", 1))
    with pytest.raises(ValueError, match="asıl"):
        read_dataset("real", tmp_path)


def test_reject_corrupt_duplicate_and_unnumbered_images(tmp_path):
    manifest = fixture_dataset(tmp_path)
    raw = manifest.parent
    shutil.copy(raw / "p0_0.png", raw / "p1_1.png")
    with pytest.raises(ValueError, match="yinelenmiş"):
        read_dataset("real", tmp_path)
    (raw / "p1_1.png").write_bytes(b"")
    with pytest.raises(ValueError, match="okunamadı"):
        read_dataset("real", tmp_path)
    manifest.write_text(manifest.read_text().replace("p1_1.png", "../outside.png"))
    with pytest.raises(ValueError, match="dışında"):
        read_dataset("real", tmp_path)


def test_require_ten_families_independent_data_modes(tmp_path):
    raw = fixture_dataset(tmp_path, n=9).parent
    data = read_dataset("real", tmp_path)
    with pytest.raises(ValueError, match="yetersiz"):
        split_papers(data, 42)
    synthetic = tmp_path / "datasets" / "synthetic"
    synthetic.mkdir()
    shutil.copy(raw / "p0_0.png", synthetic / "dup.png")
    with pytest.raises(ValueError, match="DEMO"):
        read_dataset("real", tmp_path)
    assert load_calibration("real", tmp_path) is None
    assert load_bundle("demo", tmp_path) == ({}, None)
    with pytest.raises(ValueError):
        paths("../../demo", tmp_path)


def test_thresholds_abstain_under_overlap_and_do_not_use_low_quality():
    def row(score, y, status="INCONCLUSIVE"):
        return {"genuine": y, "score": score, "anchor_score": score, "decision": status}
    valid = [row(.7, True), row(.8, False), row(.9, True), row(.2, False)]
    limits = calibrate(valid)
    assert decision(.8, limits) == "INCONCLUSIVE"
    assert decision(.2, limits) == "REJECTED"
    assert decision(.9, limits) == "VERIFIED"
    assert limits["update"] >= limits["accept"]
    assert calibrate(valid + [row(0, True, "LOW_IMAGE_QUALITY")]) == limits
    assert calibrate([row(1, False), row(1, True)])["accept"] > 1
    with pytest.raises(ValueError):
        calibrate([row(.8, True)])


def _cases(name="A"):
    return [dict(name=name, claim=c, probe=p, genuine=c == p, decision=d, score=s,
                 latency_ms=2., memory_mb=40., updated=False, drift=0.,
                 lighting="backlit", condition="clean", angle="", session="")
            for c, p, d, s in [
                ("a", "a", "VERIFIED", .9),
                ("a", "b", "VERIFIED", .8),
                ("b", "b", "LOW_IMAGE_QUALITY", 0),
                ("b", "a", "REJECTED", .1),
                ("b", "b", "INCONCLUSIVE", .52),
                ("a", "b", "INCONCLUSIVE", .47),
            ]]


def test_no_dropping_uncertain_or_bad_frames():
    values = metrics(pd.DataFrame(_cases()))
    assert values["n"] == 6
    assert values["far"] == 1 / 3 and values["far_upper"] == 2 / 3
    assert values["frr"] == 2 / 3 and values["frr_rejected"] == 0
    assert values["inconclusive"] == 2 / 6 and values["low_quality"] == 1 / 6
    assert values["recall"] == 1 / 3 and values["precision"] == .5
    assert values["auc"] == 5 / 9


def test_bootstrap_uses_paper_not_photograph_and_pairs_draws():
    df = pd.DataFrame(_cases())
    again = pd.concat([df, df], ignore_index=True)
    x, y = resample_papers(df, 7), resample_papers(again, 7)
    np.testing.assert_equal(x["frr"], y["frr"])
    assert set(x["frr"]) == {0., 2/3, 1.}
    results, deltas, _ = _statistics({name: _cases(name) for name in NAMES}, 7)
    assert all(row["difference"] == row["ci_low"] == row["ci_high"] == 0 for row in deltas)


def test_feature_whitelist_and_missing_values():
    rows = [dict.fromkeys(FEATURES, 1.) | {
        "paper_id": "never", "session": 32, "angle": 33, "path": "private.jpg", "background": 45,
    }]
    frame = feature_frame(rows)
    assert tuple(frame.columns) == FEATURES and len(frame.columns) == 10
    rows[0]["blur"] = np.nan
    with pytest.raises(ValueError):
        feature_frame(rows)


def test_train_three_real_automl_candidates_reload_without_cross_mode(tmp_path):
    rng = np.random.default_rng(1)
    # Fixture only. No scores from here are published to project reports.
    def sample(n):
        return [{**dict(zip(FEATURES, rng.normal(size=10) + .2 * (i % 2))), "match": i % 2}
                for i in range(n)]

    _, models, reports = paths("demo", tmp_path)
    run_id = "0" * 32
    predictor, board, best = fit(sample(80), sample(36), models / run_id, 123)
    assert len(board) == 3 and best in {row["model"] for row in board}
    out = tmp_path / "experiment"
    out.mkdir()
    reports.mkdir(parents=True)
    (reports / "chain.json").write_text("{}")
    limits = {"D": {"accept": .8, "reject": .2, "max_drift": .15, "update": .95}}
    _publish({"mode": "demo", "run_id": run_id, "features": list(FEATURES), "thresholds": limits}, out, reports)
    x = sample(4)
    np.testing.assert_allclose(load_predictor("demo", tmp_path)(x), predictor(x))
    assert load_bundle("demo", tmp_path)[0] == limits
    assert load_predictor("real", tmp_path) is None
    assert (reports / "chain.json").read_text() == "{}"


def test_full_demo_pipeline_preserves_low_quality_and_writes_artifacts(tmp_path):
    from paperproof.experiments import run_experiment
    from paperproof.simulator import capture, sheet

    base = tmp_path / "datasets" / "synthetic"
    base.mkdir(parents=True)
    with (base / "manifest.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["paper_id", "path", "sequence", "lighting", "condition"])
        for i in range(1, 11):
            paper = sheet([20261217, i])
            for j in range(2):
                name = f"s{i}_{j}.jpg"
                photo, meta = capture(paper, [20261217, i, j, 1], j)
                (base / name).write_bytes(photo)
                writer.writerow([f"S{i}", name, j, meta["lighting"], meta["condition"]])
    test = split_papers(read_dataset("demo", tmp_path), 42)["test"]
    # A decodable but unframed test image must count for both claimed identities.
    bad = next(iter(test.values()))[1].path
    assert cv2.imwrite(str(bad), np.full((800, 800), 255, np.uint8))
    result = run_experiment(mode="demo", root=tmp_path)
    assert result["splits"] == dict(train=4, tune=2, calibration=2, test=2)
    assert all(m["low_quality"] == 0.5 and m["frr"] >= 0.5 for m in result["methods"])
    assert len(result["algorithms"]) == 6 and len(result["ablations"]) == 4
    assert set(result["files"]) >= {"summary.json", "methods.png", "methods.csv", "methods.svg",
                                     "leaderboard.csv", "paired.csv", "bootstrap.csv", "roc.csv"}
    assert load_bundle("demo", tmp_path)[0] == result["thresholds"]
    assert load_bundle("real", tmp_path) == ({}, None)
