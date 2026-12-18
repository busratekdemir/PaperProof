"""Calibrated planar capture. Only four fixed, inset texture tiles reach matching."""
import base64
import io

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from .frame import ARUCO, MARKERS, MARKER_MM, PPMM, PATCHES, SIZE_MM, corners

# Sensing limits in 8-bit camera values and millimetres, not identity thresholds.
FIELD = 38 * PPMM
SIDE = SIZE_MM * PPMM
MIN_RES = 8  # pixels/mm before rectification
MAX_RESIDUAL_MM = 0.5
MAX_CLIPPED = 0.01
MIN_TEXTURE = 1.5
MIN_DETAIL = 1.0
MIN_UNIFORMITY = 0.55


def _decode(data):
    if not data or len(data) > 32 * 1024 * 1024:
        raise ValueError("Boş dosya veya 32 MB sınırı aşıldı.")
    try:
        with Image.open(io.BytesIO(data), formats=("JPEG", "PNG", "WEBP")) as im:
            if im.width * im.height > 52_000_000 or min(im.size) < 48:
                raise ValueError("Görsel boyutu desteklenmiyor.")
            arr = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))
            return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError, cv2.error) as exc:
        raise ValueError("JPEG, PNG veya WebP biçiminde geçerli bir fotoğraf seçin.") from exc


def preview(img):
    if max(img.shape) > 960:
        scale = 960 / max(img.shape)
        img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 91])[1]
    return "data:image/jpeg;base64," + base64.b64encode(jpg).decode("ascii")


def locate_markers(color):
    """Unrectified image points and their known positions on the template."""
    gray = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY)
    scale = min(1.0, 2200 / max(gray.shape))
    if scale < 1:
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    options = cv2.aruco.DetectorParameters()
    options.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    found, ids, _ = cv2.aruco.ArucoDetector(ARUCO, options).detectMarkers(gray)
    if ids is None or sorted(ids.ravel().tolist()) != sorted(MARKERS):
        return None
    points = np.concatenate([p[0] / scale for p in found])
    target = np.concatenate([corners(int(i)) for i in ids.ravel()])
    return points, target


def _perspective(color):
    matches = locate_markers(color)
    if matches is None:
        return None, 0.0, None
    points, target = matches
    H, _ = cv2.findHomography(points, target)
    if H is None:
        return None, 0.0, None
    error = np.linalg.norm(cv2.perspectiveTransform(points[None], H)[0] - target, axis=1)
    edges = points.reshape(-1, 4, 2)
    sizes = np.linalg.norm(edges - np.roll(edges, 1, axis=1), axis=2) / MARKER_MM
    resolution = float(sizes.min())
    residual = float(error.max())
    if residual > MAX_RESIDUAL_MM or sizes.max() > 2 * resolution:
        return None, resolution, residual
    to_field = np.float64([[PPMM, 0, FIELD/2], [0, PPMM, FIELD/2], [0, 0, 1]]) @ H
    # Rectify only the inset: the mask cut edge lies another 3 mm away.
    rectified = cv2.warpPerspective(color, to_field, (FIELD, FIELD))
    return rectified, resolution, residual


def _quality(x):
    f = x.astype(np.float32)
    coarse = cv2.resize(f, (6, 6), interpolation=cv2.INTER_AREA)
    uniformity = max(0.0, 1 - float(np.ptp(coarse)) / max(float(f.mean()), 1))
    clipped = float(np.mean((x >= 250) | (x <= 5)))
    blur = float(cv2.Laplacian(cv2.GaussianBlur(f, (3, 3), 0.6), cv2.CV_32F).var())
    texture = float((f - cv2.GaussianBlur(f, (13, 13), 2.5)).std())
    score = ((1 - clipped) * uniformity * blur / (blur + MIN_DETAIL)
             * texture / (texture + MIN_TEXTURE)) ** 0.25
    return dict(score=score, blur=blur, exposure=clipped, uniformity=uniformity,
                texture=texture)


def _ink(color, gray):
    # Reject conspicuous ink and strong colour boundaries; no inpainting or
    # comparison of silhouettes. Faint pencil still requires visual screening.
    chroma = cv2.cvtColor(color, cv2.COLOR_BGR2YCrCb)[:, :, 1:].astype(np.float32)
    chromatic = np.max(abs(chroma - np.median(chroma[::8, ::8], axis=(0, 1))), axis=2)
    background = cv2.GaussianBlur(gray, (37, 37), 7)
    mask = ((gray < 0.65 * background) | (gray < 0.5 * np.median(gray))
            | (chromatic > 32))
    _, _, stats, _ = cv2.connectedComponentsWithStats(np.uint8(mask))
    return bool(np.any(stats[1:, cv2.CC_STAT_AREA] >= 5))


def _enhance(gray):
    f = gray.astype(np.float32)
    low = cv2.GaussianBlur(f, (37, 37), 7)
    norm = np.uint8(np.clip(128 + 4 * (f - low), 0, 255))
    local = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8)).apply(norm)
    filtered = cv2.GaussianBlur(local, (3, 3), 0.65)
    enhanced = cv2.addWeighted(filtered, 1.5, cv2.GaussianBlur(filtered, (9, 9), 2), -0.5, 0)
    return filtered, enhanced


def _tiles(gray, texture):
    overlay = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    tiles = []
    for i, (cx, cy) in enumerate(PATCHES, 1):
        x, y = (FIELD - SIDE) // 2 + cx * PPMM, (FIELD - SIDE) // 2 + cy * PPMM
        sl = np.s_[y:y + SIDE, x:x + SIDE]
        raw = gray[sl]
        tile = texture[sl]
        q = _quality(raw)
        p = np.bincount(raw.ravel(), minlength=256) / raw.size
        p = p[p > 0]
        enc = cv2.imencode(".png", tile)[1]
        tiles.append(dict(id=i, texture=base64.b64encode(enc).decode("ascii"),
                          quality=q["score"], blur=q["blur"], contrast=float(raw.std()),
                          entropy=float(-(p * np.log2(p)).sum()), uniformity=q["uniformity"],
                          texture_variance=q["texture"] ** 2))
        cv2.rectangle(overlay, (x, y), (x+SIDE, y+SIDE), (154, 122, 22), 3)
        cv2.rectangle(overlay, (x, y), (x+35, y+32), (154, 122, 22), -1)
        cv2.putText(overlay, str(i), (x+9, y+23), cv2.FONT_HERSHEY_SIMPLEX, 0.68,
                    (255, 255, 255), 2, cv2.LINE_AA)
    return tiles, overlay


def analyze(data: bytes, *, images=True):
    """Decode, gate and return a JSON-safe reference. No files or EXIF retained."""
    source = _decode(data)
    previews = {"original": preview(source)} if images else {}
    rectified, resolution, residual = _perspective(source)
    if rectified is None:
        tips = (["Dört siyah kodu eksiksiz ve net biçimde kadraja alın. Şablonun düz durduğunu kontrol edin."]
                if residual is None else
                ["Şablonu düzleştirin ve kamerayı kâğıda paralel tutun."])
        q = dict(score=0.0, blur=0.0, exposure=0.0, uniformity=0.0, texture=0.0,
                 ok=False, resolution=resolution, residual_mm=residual, tips=tips)
        return dict(reference=None, quality=q, images=previews)
    gray = cv2.cvtColor(rectified, cv2.COLOR_BGR2GRAY)
    q = _quality(gray)
    q.update(resolution=resolution, residual_mm=residual)
    processed, texture = _enhance(gray)
    tiles, overlay = _tiles(gray, texture)
    tips = []
    if resolution < MIN_RES:
        tips.append("Dört kod da görünecek kadar yaklaşın. Yüksek çözünürlüklü özgün dosyayı seçin.")
    if q["exposure"] > MAX_CLIPPED or gray.mean() < 32:
        tips.append("Pozlamayı ayarlayın. Flaş kullanmayın, beyaz ve siyah alanlarda ayrıntıyı koruyun.")
    if q["uniformity"] < MIN_UNIFORMITY:
        tips.append("Gölgeyi kaldırın ve ışığı tüm pencereye eşit dağıtın.")
    # Sharp structures in the narrow margins can conceal a defocused centre.
    if q["blur"] < MIN_DETAIL or np.median([r["blur"] for r in tiles]) < MIN_DETAIL:
        tips.append("Merkeze dokunarak odaklayın ve telefonu sabitleyin.")
    if (q["texture"] < MIN_TEXTURE or
            np.median([r["texture_variance"] for r in tiles]) < MIN_TEXTURE**2):
        tips.append("Doku yeterince görünmüyor. Dağınık bir arka ışıkla tekrar çekin.")
    if _ink(rectified, gray):
        tips.append("Pencerede yazı, leke veya kenar algılandı. Sadece boş kâğıt görünmeli.")
    q.update(ok=not tips, tips=tips)
    if images:
        previews.update(processed=preview(processed), texture=preview(texture), regions=preview(overlay))
    reference = None if tips else dict(schema=1, regions=tiles)
    return dict(reference=reference, quality=q, images=previews)
