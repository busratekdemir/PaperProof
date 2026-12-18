"""Generate a synthetic manifest only. Never write into the real dataset."""
import argparse
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from paperproof.simulator import capture, sheet  # noqa: E402


def generate(output, papers=10, shots=5, seed=20261217):
    output = Path(output).resolve()
    raw = ROOT / "datasets" / "raw"
    if output.is_relative_to(raw.resolve()) or output == raw.parent:
        raise ValueError("DEMO verisi için ayrı bir klasör seçin.")
    if min(papers, shots) < 1:
        raise ValueError("Kâğıt ve çekim sayısı pozitif olmalı.")
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(1, papers + 1):
        paper = f"DEMO-{i:03d}"
        (output / paper).mkdir(exist_ok=True)
        texture = sheet([seed, i])
        for j in range(shots):
            photo, meta = capture(texture, [seed, i, j, 1], j)
            relative = f"{paper}/{j:02d}.jpg"
            (output / relative).write_bytes(photo)
            rows.append(dict(paper_id=paper, path=relative, sequence=j, session=j, **meta))
    manifest = output / "manifest.csv"
    with manifest.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=[
            "paper_id", "path", "sequence", "lighting", "condition", "session", "angle"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"DEMO | {papers} sentetik kâğıt, {len(rows)} görsel | {manifest}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--papers", type=int, default=10)
    p.add_argument("--shots", type=int, default=5)
    p.add_argument("--seed", type=int, default=20261217)
    p.add_argument("--output", type=Path, default=ROOT / "datasets" / "synthetic")
    generate(**vars(p.parse_args()))
