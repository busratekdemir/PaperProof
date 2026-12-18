"""Deterministic DEMO camera simulator. No real paper or sensor measurements."""
import cv2
import numpy as np

from .frame import MARKER_MM, MARKERS, WINDOW_MM, marker

RES = 15
SIZE = RES * 80
WIN = WINDOW_MM * RES
CENTER = SIZE // 2
GAP = (SIZE - WIN) // 2
PATCH = np.s_[GAP:-GAP, GAP:-GAP]
CONDITIONS = ("clean", "clean", "clean", "folded", "crumpled", "marked")


def _field(rng, n, scale):
    a = rng.standard_normal((n, n), dtype=np.float32)
    return cv2.resize(a, (WIN, WIN), interpolation=cv2.INTER_CUBIC) * scale


def sheet(seed):
    """Continuous field plus short, randomly oriented filaments."""
    rng = np.random.default_rng(seed)
    a = np.zeros((WIN, WIN), np.float32)
    n = 15000
    starts = rng.integers(0, WIN, (n, 2), dtype=np.int32)
    ends = starts + np.int32(rng.normal(0, RES, (n, 2)))
    for p, q, value in zip(starts, ends, rng.normal(0, 19, n)):
        cv2.line(a, tuple(p), tuple(q), float(value), 1)
    return (cv2.GaussianBlur(a, (5, 5), 0.8) + _field(rng, 240, 6)
            + _field(rng, 67, 6) + _field(rng, 23, 3))


def capture(texture, seed, sequence=0):
    """A freshly positioned, illuminated, warped and recompressed observation."""
    rng = np.random.default_rng(seed)
    condition = CONDITIONS[sequence % len(CONDITIONS)]
    light = "reflected" if sequence % 3 == 2 else "backlit"
    contrast = 1.0 if light == "backlit" else 0.63
    angle = rng.uniform(-14, 14)
    blank = np.full((SIZE, SIZE), 205, np.float32)
    placement = np.float32([[1, 0, rng.uniform(-6, 6)], [0, 1, rng.uniform(-6, 6)]])
    view = cv2.warpAffine(texture, placement, (WIN, WIN), borderMode=cv2.BORDER_REFLECT)
    yy, xx = np.indices(view.shape, np.float32)
    if condition == "folded":
        # A ridge plus local displacement across the upper-left corner.
        dist = (yy + xx - WIN * 0.50)
        crease = np.exp(-(dist / 17) ** 2)
        view = cv2.remap(view, xx + 6 * crease, yy, cv2.INTER_LINEAR)
        view += np.sin(dist / 8) * 39 * crease
    elif condition == "crumpled":
        view = cv2.remap(view, xx + _field(rng, 7, 2.3), yy + _field(rng, 7, 2.3),
                         cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        view += _field(rng, 11, 10)
    elif condition == "marked":
        cv2.line(view, (140, 180), (240, 270), -155, 6)
    blank[PATCH] = 183 + contrast * view
    edge = MARKER_MM * RES
    for i, (x, y) in MARKERS.items():
        x = x * RES + CENTER - edge // 2
        y = y * RES + CENTER - edge // 2
        blank[y:y+edge, x:x+edge] = 12 + marker(i, edge) * 0.76
    blank += np.linspace(*rng.uniform(-24, 24, 2), SIZE, dtype=np.float32)[None, :]
    blank += np.linspace(*rng.uniform(-18, 18, 2), SIZE, dtype=np.float32)[:, None]
    src = np.float32([[0, 0], [SIZE, 0], [SIZE, SIZE], [0, SIZE]])
    dst = src + np.float32(rng.uniform(-23, 23, (4, 2)))
    dst[:, 0] += np.float32([1, 1, -1, -1]) * angle * 2.5
    blank = cv2.warpPerspective(blank, cv2.getPerspectiveTransform(src, dst), (SIZE, SIZE),
                                borderMode=cv2.BORDER_REPLICATE)
    blank = cv2.GaussianBlur(blank, (5, 5), rng.uniform(0.50, 1.10))
    blank += rng.standard_normal(blank.shape, dtype=np.float32) * rng.uniform(0.8, 2.2)
    encoded = cv2.imencode(".jpg", np.uint8(np.clip(blank, 0, 255)),
                           [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(91, 99))])[1].tobytes()
    return encoded, dict(lighting=light, condition=condition, angle=round(float(angle), 2))
