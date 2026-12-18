"""Feature extraction, local translation registration and independent comparators."""
from base64 import b64decode
from functools import lru_cache
from time import perf_counter_ns

import cv2
import numpy as np
from skimage.feature import local_binary_pattern

from .capture import SIDE, preview

NAMES = ("LBP", "Gabor", "ORB", "SIFT", "NCC", "FFT")
MARGIN = 20
CROP = np.s_[MARGIN:-MARGIN, MARGIN:-MARGIN]


def _time(start):
    return (perf_counter_ns() - start) / 1e6


def _kernel(wavelength, theta):
    k = cv2.getGaborKernel((13, 13), wavelength / 2, theta, wavelength, 0.7,
                           psi=0, ktype=cv2.CV_32F)
    k -= k.mean()
    return k / np.linalg.norm(k)


BANK = [_kernel(lam, direction * np.pi / 4) for lam in (4, 8) for direction in range(4)]


def _describe(image, name):
    if name == "ORB":
        detector = cv2.ORB_create(nfeatures=250, edgeThreshold=15, fastThreshold=12)
    else:
        detector = cv2.SIFT_create(nfeatures=200, contrastThreshold=0.03)
    return detector.detectAndCompute(image, None)


def _power(x):
    window = cv2.createHanningWindow(x.shape[::-1], cv2.CV_32F)
    f = cv2.dft((x.astype(np.float32) - x.mean(dtype=np.float32)) * window,
                flags=cv2.DFT_COMPLEX_OUTPUT)
    power = np.log1p(cv2.magnitude(f[..., 0], f[..., 1]))
    # Remove the shared low-frequency roll-off to compare local spectral peaks.
    return power - cv2.GaussianBlur(power, (7, 7), 1.5)


@lru_cache(maxsize=256)
def _features(encoded):
    a = cv2.imdecode(np.frombuffer(b64decode(encoded), np.uint8), cv2.IMREAD_GRAYSCALE)
    if a is None or a.shape != (SIDE, SIDE):
        raise ValueError("Referans bölgesi geçersiz.")
    ms = {}
    values = {}
    for name in ("ORB", "SIFT"):
        start = perf_counter_ns()
        values[name] = _describe(a, name)
        ms[name] = _time(start)
    start = perf_counter_ns()
    values['LBP'] = np.uint8(local_binary_pattern(a, 8, 1, method='uniform'))
    ms['LBP'] = _time(start)
    start = perf_counter_ns()
    values['Gabor'] = np.stack([
        cv2.filter2D(a, cv2.CV_32F, kernel)[::2, ::2] for kernel in BANK
    ])
    ms['Gabor'] = _time(start)
    start = perf_counter_ns()
    values['FFT'] = _power(a)
    ms['FFT'] = _time(start)
    return a, values, ms


def _histogram(x):
    # One LBP histogram per 8x8 cell using constant-width bins.
    dim = x.shape[0] // 8
    mosaic = x.reshape(dim, 8, dim, 8).transpose(0, 2, 1, 3).reshape(dim**2, 64)
    counts = np.bincount((mosaic + 10 * np.arange(dim**2)[:, None]).ravel(), minlength=10*dim**2)
    return np.sqrt(counts / mosaic.size)


def _cosine(x, y):
    # cv2.norm avoids multithreaded BLAS oversubscription for small individual tiles.
    den = cv2.norm(x) * cv2.norm(y)
    return float(np.clip((x*y).sum() / den, 0, 1)) if den else 0.0


def _match(first, second, name, shift):
    ka, a = first
    kb, b = second
    if a is None or b is None or len(b) < 2:
        return 0.0, []
    norm = cv2.NORM_HAMMING if name == "ORB" else cv2.NORM_L2
    hits = cv2.BFMatcher(norm).knnMatch(a, b, k=2)
    pairs, seen = [], set()
    for hit in hits:
        if len(hit) < 2:
            continue
        best, runner = hit
        idx = best.trainIdx
        if best.distance >= 0.75 * runner.distance or idx in seen:
            continue
        p, q = ka[best.queryIdx].pt, kb[idx].pt
        dx, dy = q[0] - p[0] - shift[0], q[1] - p[1] - shift[1]
        if dx * dx + dy * dy < 4 ** 2:
            pairs.append((p, q))
            seen.add(idx)
    return 2 * len(pairs) / (len(ka) + len(kb)), pairs


@lru_cache(maxsize=192)
def pair(first, second):
    """Read-only cache. Latencies include extraction as timed on first use."""
    a, fa, ta = _features(first)
    b, fb, tb = _features(second)
    scores, ms = {}, {}
    start = perf_counter_ns()
    response = cv2.matchTemplate(b, a[CROP], cv2.TM_CCOEFF_NORMED)
    _, peak, _, (x, y) = cv2.minMaxLoc(response)
    scores["NCC"] = float(np.clip(peak, 0, 1))
    ms["NCC"] = _time(start)
    shift = (x - MARGIN, y - MARGIN)
    end = SIDE - 2 * MARGIN
    start = perf_counter_ns()
    h1 = _histogram(fa["LBP"][CROP])
    h2 = _histogram(fb["LBP"][y:y+end, x:x+end])
    scores["LBP"] = 1 - float(np.linalg.norm(h1 - h2) / np.sqrt(2))
    ms["LBP"] = _time(start)
    start = perf_counter_ns()
    m, l = MARGIN // 2, end // 2
    # Interpolate signed Gabor responses for odd-pixel translations.
    g1 = fa["Gabor"][:, m:-m, m:-m]
    g2 = fb["Gabor"]
    aligned = np.stack([cv2.getRectSubPix(g, (l, l), ((x+l-1)/2, (y+l-1)/2)) for g in g2])
    scores["Gabor"] = _cosine(g1, aligned)
    ms["Gabor"] = _time(start)
    start = perf_counter_ns()
    scores["FFT"] = _cosine(fa["FFT"], fb["FFT"])
    ms["FFT"] = _time(start)
    points = []
    for name in ("ORB", "SIFT"):
        start = perf_counter_ns()
        scores[name], links = _match(fa[name], fb[name], name, shift)
        ms[name] = _time(start)
        points.extend(links)
    for name in NAMES:
        ms[name] += ta.get(name, 0) + tb.get(name, 0)
    return dict(score=float(np.mean(list(scores.values()))), scores=scores, ms=ms,
                registration=scores["NCC"], keypoints=len(fb["ORB"][0])+len(fb["SIFT"][0]),
                matches=points, shift=shift)


def clear_cache():
    pair.cache_clear()
    _features.cache_clear()


def illustrate(current, probe, comparisons, regions):
    grid = np.zeros((2*SIDE, 2*SIDE), np.uint8)
    montage = np.zeros((4*SIDE, 2*SIDE, 3), np.uint8)
    for i, result in enumerate(comparisons):
        a = _features(current['regions'][i]['texture'])[0]
        b = _features(probe['regions'][i]['texture'])[0]
        sy = i * SIDE
        montage[sy:sy+SIDE] = cv2.cvtColor(np.hstack((a, b)), cv2.COLOR_GRAY2BGR)
        for p, q in result["matches"][:20]:
            pt = int(p[0]), sy+int(p[1])
            qt = SIDE+int(q[0]), sy+int(q[1])
            cv2.circle(montage, pt, 3, (213, 91, 110), -1)
            cv2.circle(montage, qt, 3, (159, 235, 44), -1)
            cv2.line(montage, pt, qt, (113, 236, 37), 1, cv2.LINE_AA)
        cv2.line(montage, (0, sy), (2*SIDE, sy), (40, 38, 39), 2)
        x, y = result["shift"]
        # Local normalized cross-correlation; exclude missing aligned borders.
        a = np.float32(a)
        b = np.roll(np.float32(b), (-y, -x), axis=(0, 1))
        def avg(t):
            return cv2.blur(t, (17, 17))
        am, bm = avg(a), avg(b)
        den = np.sqrt(np.maximum(avg(a*a)-am*am, 0)*np.maximum(avg(b*b)-bm*bm, 0))
        rho = (avg(a*b) - am*bm) / np.maximum(den, 1e-6)
        col, row = i % 2 * SIDE, i // 2 * SIDE
        grid[row:row+SIDE, col:col+SIDE] = cv2.resize(np.uint8(np.clip(rho[CROP], 0, 1)*255),
                                                       (SIDE, SIDE))
    heat = cv2.applyColorMap(grid, cv2.COLORMAP_VIRIDIS)
    for i, r in enumerate(regions):
        x, y = i % 2 * SIDE, i // 2 * SIDE
        color = (42, 50, 255) if r["damaged"] else (239, 244, 249)
        cv2.rectangle(heat, (x, y), (x+SIDE-1, y+SIDE-1), color, 2)
        cv2.rectangle(heat, (x, y), (x+32, y+32), color, -1)
        cv2.putText(heat, str(i+1), (x+10, y+23), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (40, 25, 22), 2, cv2.LINE_AA)
    return dict(matches=preview(montage), heatmap=preview(heat))
