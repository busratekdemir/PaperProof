"""Synthetic controls for state transitions. Test-only thresholds never enter deployment."""
from copy import deepcopy
import json

import pytest

from paperproof.simulator import capture, sheet
from paperproof.vision import analyze, compare


@pytest.fixture(scope="module")
def refs():
    texture = sheet([20261217, 1])
    return [
        analyze(capture(texture, [20261217, 1, j, 1], j)[0], images=False)["reference"]
        for j in (0, 1, 2, 3)
    ]


@pytest.fixture(scope="module")
def outsider():
    return analyze(capture(sheet(901), 12)[0], images=False)["reference"]


LIMITS = dict(reject=0.2, accept=0.35, update=0.5, max_drift=0.55)


@pytest.mark.parametrize("method", list("ABCD"))
def test_missing_thresholds_never_verify(refs, method):
    a, b = refs[:2]
    for limits in (None, {}, {**LIMITS, "update": float("nan")}, {**LIMITS, "reject": 0.4}):
        result = compare(a, a, b, method, limits)
        assert result["decision"] == "INCONCLUSIVE"
        assert result["updated_reference"] is None


def test_all_statuses_and_reference_immutability(refs, outsider):
    a, b, c = refs[:3]
    original = json.dumps([a, b, c])
    assert compare(a, a, None, "D", LIMITS)["decision"] == "LOW_IMAGE_QUALITY"
    assert compare(a, a, outsider, "D", LIMITS)["decision"] == "REJECTED"
    assert compare(a, a, b, "D", {**LIMITS, "accept": 0.9, "update": 0.95})["decision"] == "INCONCLUSIVE"
    for method in "ABCD":
        result = compare(a, a, b, method, LIMITS)
        assert result["decision"] == "VERIFIED"
        if method in "AB":
            assert result["updated_reference"] is None
            assert [x["weight"] for x in result["regions"]] == (
                [1, 0, 0, 0] if method == "A" else [0.25]*4)
            assert compare(a, c, b, method, LIMITS)["score"] == result["score"]
        else:
            assert result["updated_reference"]
            result["updated_reference"]["regions"][0]["id"] = 9
    assert original == json.dumps([a, b, c])


def test_drift_limit_blocks_uncontrolled_walk(refs, outsider):
    a, b, c = refs[:3]
    controls = dict(LIMITS, max_drift=0.05)
    d = compare(a, a, b, "D", controls)
    assert d["decision"] == "VERIFIED" and d["updated_reference"] is None
    assert compare(a, a, b, "D", controls, protect=False)["updated_reference"]
    assert compare(a, a, b, "C", controls)["updated_reference"] == b
    assert compare(a, b, c, "D", controls)["decision"] == "INCONCLUSIVE"
    # A corrupted current identity tolerates self-comparison in C, but D checks the initial.
    assert compare(a, outsider, outsider, "C", LIMITS)["decision"] == "VERIFIED"
    assert compare(a, outsider, outsider, "D", LIMITS)["decision"] == "INCONCLUSIVE"


def test_partial_update_retains_damaged_tile_and_reports_actual_drift(refs):
    a, _, c, fold = refs
    d = compare(a, a, fold, "D", LIMITS)
    assert d["regions"][0]["damaged"] and d["regions"][0]["weight"] == 0
    assert sum(r["weight"] for r in d["regions"]) == pytest.approx(1)
    updated = d["updated_reference"]
    assert updated and updated["regions"][0] == a["regions"][0]
    assert updated["regions"][1] == fold["regions"][1]
    assert d["proposed_drift"] == pytest.approx(compare(a, updated, c)["drift"])
    assert compare(a, updated, None)["drift"] == pytest.approx(d["proposed_drift"])


def test_model_weights_and_ablation(refs):
    a, b = refs[:2]
    expected = deepcopy(a)
    def predictor(rows):
        assert len(rows) == 4
        return [1.0, 0.2, 0.2, 0.2]
    plain = compare(a, a, b, "D", LIMITS, adaptive=False)
    model = compare(a, a, b, "D", LIMITS, predictor)
    assert plain["updated_reference"] is None
    assert model["regions"][0]["weight"] > plain["regions"][0]["weight"]
    assert a == expected
    with pytest.raises(ValueError):
        compare(a, a, b, "D", LIMITS, lambda rows: [-100] * 4)
