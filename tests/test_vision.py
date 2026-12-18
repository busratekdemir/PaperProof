"""Camera, ROI isolation, registration, feature extractors and quality checks."""
import base64
import json
from pathlib import Path

import cv2
import numpy as np
import pytest
import pymupdf

from paperproof.frame import ARUCO, MARKERS
from paperproof.simulator import capture, sheet
from paperproof.vision import FEATURES, analyze, clear_cache, compare


@pytest.fixture(scope="module")
def photo():
    return capture(sheet(1), 11)[0]


def photo_bytes(a):
    return cv2.imencode(".png", a)[1].tobytes()


def pixels(source):
    return cv2.imdecode(np.frombuffer(source, np.uint8), cv2.IMREAD_COLOR)


@pytest.mark.parametrize("bad", [b"", b"not an image", b"\xff\xd8\xff", b"%PDF-1.4"])
def test_invalid_file_rejected(bad):
    with pytest.raises(ValueError):
        analyze(bad)


def test_template_is_metric_and_decodable():
    pdf = Path(__file__).resolve().parents[1] / "docs" / "kalibrasyon.pdf"
    with pymupdf.open(pdf) as doc:
        assert len(doc) == 1
        frame = doc[0].get_pixmap(dpi=300, colorspace=pymupdf.csGRAY)
        page = np.frombuffer(frame.samples, np.uint8).reshape(frame.height, frame.width)
    scale = 25.4 / 300
    assert np.allclose(np.array(page.shape) * scale, [297, 210], atol=0.1)
    found, ids, _ = cv2.aruco.ArucoDetector(ARUCO).detectMarkers(page)
    assert sorted(ids.ravel().tolist()) == sorted(MARKERS)
    for p, n in zip(found, ids.ravel(), strict=True):
        assert np.allclose(p[0].mean(axis=0)*scale - [105, 148.5], MARKERS[n], atol=0.1)
        assert np.allclose(np.ptp(p[0], axis=0)*scale, 8, atol=0.1)
    # The uncut PDF itself must not be accepted as a blank paper.
    assert analyze(photo_bytes(page))["reference"] is None


def test_missing_frame_returns_actionable_quality():
    result = analyze(photo_bytes(np.full((720, 720, 3), 218, np.uint8)))
    assert not result["quality"]["ok"] and result["quality"]["tips"]
    assert result["reference"] is None


@pytest.mark.parametrize("defect,tip", [
    ("dark_text", "yazı"), ("color", "yazı"), ("glare", "Pozlamayı"),
    ("blur", "odaklayın"), ("too_far", "yaklaşın"), ("shadow", "Gölgeyi"),
])
def test_flawed_capture_cannot_supply_identity(photo, defect, tip):
    a = pixels(photo)
    area = np.s_[340:860, 340:860]
    if defect == "glare":
        a[area] = 255
    if defect == "dark_text":
        cv2.putText(a, "P-001", (480, 440), cv2.FONT_HERSHEY_SIMPLEX, 1, (50, 50, 50), 2)
    if defect == "color":
        cv2.line(a, (370, 370), (700, 810), (0, 255, 255), 5)
    if defect == "blur":
        a[area] = cv2.GaussianBlur(a[area], (25, 25), 6)
    if defect == "too_far":
        a = cv2.resize(a, (440, 440))
    if defect == "shadow":
        a[340:860, 340:600] //= 3
    result = analyze(photo_bytes(a))
    assert result["reference"] is None
    assert tip in " ".join(result["quality"]["tips"])


def test_outside_frame_and_external_id_never_enter_identity(photo):
    a = pixels(photo)
    ref = analyze(photo_bytes(a), images=False)["reference"]
    assert ref
    a[:30] = (17, 90, 188)
    cv2.putText(a, "P-001", (465, 140), cv2.FONT_HERSHEY_SIMPLEX, 2, (30, 30, 30), 3)
    result = analyze(photo_bytes(a))
    assert result["reference"] == ref
    assert set(ref) == {"schema", "regions"}
    assert [r["id"] for r in ref["regions"]] == [1, 2, 3, 4]
    for r in ref["regions"]:
        assert pixels(base64.b64decode(r["texture"])).shape[:2] == (192, 192)


def test_registration_and_orientation(photo):
    first = analyze(photo)
    assert set(first["images"]) == {"original", "texture", "processed", "regions"}
    assert first["quality"]["ok"] and first["quality"]["resolution"] > 12
    rotated = analyze(photo_bytes(cv2.rotate(pixels(photo), cv2.ROTATE_90_CLOCKWISE)))
    ref = first["reference"]
    result = compare(ref, ref, rotated["reference"], images=True)
    assert result["score"] > 0.75
    assert set(result["images"]) == {"matches", "heatmap"}
    for text in result["images"].values():
        assert pixels(base64.b64decode(text.split(",")[1])).size > 0
    json.dumps(result, allow_nan=False)


def test_six_measured_algorithms_and_model_inputs(photo):
    clear_cache()
    first = analyze(photo)["reference"]
    same = analyze(capture(sheet(1), 13, 1)[0])["reference"]
    outsider = analyze(capture(sheet(3), 14)[0])["reference"]
    good = compare(first, first, same, "B")
    other = compare(first, first, outsider, "B")
    assert set(a["name"] for a in good["algorithms"]) == {"ORB", "SIFT", "NCC", "LBP", "FFT", "Gabor"}
    for positive, negative in zip(good["algorithms"], other["algorithms"], strict=True):
        assert 1 >= positive["score"] > negative["score"] >= 0
        assert positive["ms"] > 0
    for region in good["regions"]:
        assert set(region["features"]) == set(FEATURES)
        assert all(np.isfinite(x) for x in region["features"].values())
    clear_cache()
    assert compare(first, first, same, "B")["score"] == pytest.approx(good["score"])
