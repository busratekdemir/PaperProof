"""Explicitly labelled research captures, never inferred from authentication results."""
import csv
import hashlib
import io
from collections import Counter
from functools import lru_cache
from threading import Lock
from PIL import Image
from fastapi import HTTPException
from .db import ROOT
from .capture import _decode, analyze

fields = ["paper_id", "path", "sequence", "lighting", "condition", "session", "angle"]
lock = Lock()


def folder(mode):
    return ROOT / "datasets" / ("synthetic" if mode == "demo" else "raw")


def read(mode):
    path = folder(mode) / "manifest.csv"
    if not path.is_file():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def counts(mode):
    rows = read(mode)
    return dict(images=len(rows), papers=Counter(r["paper_id"] for r in rows),
                lighting=Counter(r["lighting"] for r in rows))


def resolve(mode, row):
    base = folder(mode).resolve()
    p = (base / row["path"]).resolve()
    if not p.is_relative_to(base) or not p.is_file():
        raise HTTPException(404, "Görüntü bulunamadı.")
    return p


def fingerprint(data):
    # Track decoded pixel duplicates and ignore metadata-only edits.
    pixels = _decode(data)
    digest = hashlib.sha256(str(pixels.shape).encode("ascii"))
    digest.update(pixels)
    return digest.digest()


def exclude_demo(data):
    if fingerprint(data) in demo_hashes():
        raise HTTPException(422, "DEMO dosyası gerçek veri olarak kullanılamaz.")


def demo_hashes():
    manifest = folder("demo") / "manifest.csv"
    return _demo_cache(str(manifest), manifest.stat().st_mtime_ns if manifest.exists() else 0)


@lru_cache(maxsize=2)
def _demo_cache(path, stamp):
    return {fingerprint(resolve("demo", r).read_bytes()) for r in read("demo")}


def collect(files, paper_id, lighting, condition, session, angle):
    base = folder("real")
    rows = read("real")
    existing = {fingerprint(resolve("real", r).read_bytes()) for r in rows}
    prior = [row for row in rows if row["paper_id"] == paper_id]
    seq = max((int(row["sequence"]) for row in prior), default=-1) + 1
    if seq == 0 and condition != "clean":
        raise HTTPException(422, "İlk çekim temiz kayıt olmalı.")
    planned = []
    qualities = []
    for file in files:
        data = file.file.read(32 * 1024**2 + 1)
        result = analyze(data, images=False)
        exclude_demo(data)
        if fingerprint(data) in existing:
            raise HTTPException(409, "Bu dosya zaten veri kümesinde. Bağımsız çekim gerekli.")
        existing.add(fingerprint(data))
        if seq == 0 and not result["quality"]["ok"]:
            raise HTTPException(422, "İlk kayıt uygun değil. " + " ".join(result["quality"]["tips"]))
        with Image.open(io.BytesIO(data)) as img:
            suffix = img.format.lower()
        rel = f"{paper_id}/{seq:04d}.{suffix}"
        rows.append(dict(paper_id=paper_id, path=rel, sequence=seq, lighting=lighting,
                         condition=condition, session=session, angle=angle))
        if prior and prior[0].get("family_id"):
            rows[-1]["family_id"] = prior[0]["family_id"]
        planned.append((file, base / rel))
        qualities.append(result["quality"])
        seq += 1
    (base / paper_id).mkdir(parents=True, exist_ok=True)
    written = []
    try:
        for file, path in planned:
            file.file.seek(0)
            with path.open("xb") as f:
                written.append(path)
                f.write(file.file.read())
        temp = base / ".manifest.tmp"
        with temp.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys([*fields, *rows[0]])))
            writer.writeheader()
            writer.writerows(rows)
        temp.replace(base / "manifest.csv")
    except Exception:
        for path in written:
            path.unlink(missing_ok=True)
        raise
    return {"count": len(planned), "qualities": qualities}
