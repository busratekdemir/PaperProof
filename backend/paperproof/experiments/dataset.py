"""Identity-first, family-aware partitioning. No matching before this step."""
from __future__ import annotations

import csv
import hashlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import re

import cv2
import numpy as np


def paths(mode: str, root: Path) -> tuple[Path, Path, Path]:
    if mode not in ("demo", "real"):
        raise ValueError("Veri türü demo veya real olmalı.")
    return (root / "datasets" / ("synthetic" if mode == "demo" else "raw"),
            root / "models" / mode, root / "reports" / mode)


@dataclass(frozen=True)
class Capture:
    paper_id: str
    sequence: int
    path: Path
    lighting: str
    condition: str
    session: str
    angle: str
    family: str
    digest: str

    @property
    def photocopy(self) -> bool:
        return self.condition == "photocopy"

    def genuine(self, claim: str) -> bool:
        return self.paper_id == claim and not self.photocopy

    def read(self) -> bytes:
        data = self.path.read_bytes()
        if hashlib.sha256(data).hexdigest() != self.digest:
            raise ValueError("Deney sürerken bir görsel değişti. Deneyi yeniden başlatın.")
        return data


Dataset = dict[str, list[Capture]]


def _pixels(data: bytes) -> str:
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE) if data else None
    if image is None:
        raise ValueError("Bozuk veya desteklenmeyen deney görseli.")
    digest = hashlib.sha256(str(image.shape).encode())
    digest.update(image)
    return digest.hexdigest()


def read_dataset(mode: str, root: Path) -> Dataset:
    """Reject duplicate photographs even if paths or metadata were changed."""
    directory = paths(mode, root)[0].resolve()
    manifest = directory / "manifest.csv"
    if not manifest.is_file():
        raise ValueError(f"{manifest} bulunamadı. Önce bağımsız fotoğrafları ekleyin.")
    seen: set[str] = set()
    photos: Dataset = defaultdict(list)
    if mode == "real":
        synthetic = paths("demo", root)[0]
        for entry in synthetic.rglob("*"):
            if entry.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and entry.is_file():
                seen.add(_pixels(entry.read_bytes()))
    with manifest.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = {"paper_id", "path", "sequence", "lighting", "condition"}
        if not fields.issubset(reader.fieldnames or []):
            raise ValueError("Manifest başlıkları eksik. paper_id, path, sequence, lighting, condition gerekli.")
        for line, row in enumerate(reader, 2):
            if any(not (row.get(k) or "").strip() for k in fields):
                raise ValueError(f"Manifest satırı {line} eksik.")
            pid = row["paper_id"].strip()
            family = (row.get("family_id") or "").strip() or pid
            if any(not re.fullmatch(r"[\w][\w.-]{0,79}", key) for key in (pid, family)):
                raise ValueError(f"Satır {line} için geçersiz kâğıt veya aile kodu.")
            if mode == "real" and pid.upper().startswith("DEMO-"):
                raise ValueError("DEMO kayıtları gerçek deneyde kullanılamaz.")
            relative = Path(row["path"])
            path = (directory / relative).resolve()
            if relative.is_absolute() or not path.is_relative_to(directory) or not path.is_file():
                raise ValueError(f"Satır {line} için görsel bulunamadı veya veri dizini dışında.")
            if not row["sequence"].isdigit():
                raise ValueError("sequence sıfırdan başlayan bir tam sayı olmalı.")
            data = path.read_bytes()
            try:
                fingerprint = _pixels(data)
            except (ValueError, cv2.error) as exc:
                raise ValueError(f"Satır {line} için görsel okunamadı.") from exc
            if fingerprint in seen:
                raise ValueError(f"Satır {line} yinelenmiş veya DEMO fotoğrafı içeriyor.")
            seen.add(fingerprint)
            photos[pid].append(Capture(
                pid, int(row["sequence"]), path, row["lighting"], row["condition"].strip().lower(),
                row.get("session") or "", row.get("angle") or "", family,
                hashlib.sha256(data).hexdigest()))
    for pid, shots in photos.items():
        shots.sort(key=lambda shot: shot.sequence)
        if len(shots) < 2 or shots[0].sequence or len({shot.sequence for shot in shots}) != len(shots):
            raise ValueError(f"{pid} için tek kayıt (sequence=0) ve benzersiz bağımsız tekrarlar gerekli.")
        if shots[0].photocopy or not any(not s.photocopy for s in shots[1:]):
            raise ValueError(f"{pid} için asıl kâğıdın kaydı ve en az bir asıl tekrarı gerekli.")
        if len({shot.family for shot in shots}) != 1:
            raise ValueError(f"{pid} birden çok aileye bağlanmış.")
    return dict(photos)


def split_papers(data: Dataset, seed: int) -> dict[str, Dataset]:
    """Reserve disjoint papers for model fit, model selection, thresholds and final evaluation."""
    families: dict[str, list[str]] = defaultdict(list)
    for pid, shots in data.items():
        families[shots[0].family].append(pid)
    keys = sorted(families)
    if len(keys) < 10:
        raise ValueError("Veri yetersiz. En az 10 bağımsız kâğıt ailesi gerekli. Pilot hedefi 10 × 5 çekim.")
    np.random.default_rng(seed).shuffle(keys)
    n = len(keys) // 5
    subsets = [keys[3 * n:], keys[:n], keys[n:2 * n], keys[2 * n:3 * n]]
    return {
        name: {pid: data[pid] for family in group for pid in sorted(families[family])}
        for name, group in zip(("train", "tune", "calibration", "test"), subsets, strict=True)
    }


def trials(group: Dataset, seed: int):
    """For each claimed identity, interleave genuine and up to four impostors per sequence.

    Every reference comes from the claimed physical sheet. Same-family copies are
    prioritized among impostors. The maximum avoids quadratic growth at scale.
    """
    rng = np.random.default_rng(seed)
    for pid, photos in group.items():
        other = [i for i in group if i != pid]
        rng.shuffle(other)
        other.sort(key=lambda i: group[i][0].family != photos[0].family)
        negatives = other[:4]
        # Retain the original chronological order for each physical paper.
        for step in sorted({s.sequence for i in [pid, *negatives] for s in group[i][1:]}):
            candidates = [s for i in [pid, *negatives] for s in group[i][1:]
                          if s.sequence == step and (i == pid or not s.photocopy)]
            rng.shuffle(candidates)
            for shot in candidates:
                yield pid, shot
