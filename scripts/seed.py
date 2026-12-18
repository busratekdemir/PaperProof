"""Populate a separate demo registry using actual first captures."""
from sqlalchemy import select
from paperproof import dataset
from paperproof.capture import analyze
from paperproof.db import Document, Session
from paperproof.registry import enroll


def seed():
    for row in dataset.read("demo"):
        if int(row["sequence"]):
            continue
        name = row["paper_id"]
        with Session.begin() as db:
            if db.scalar(select(Document.id).filter_by(mode="demo", name=name)):
                continue
            sample = analyze(dataset.resolve("demo", row).read_bytes(), images=False)
            enroll(db, "demo", name, row["lighting"], sample["reference"])


if __name__ == "__main__":
    seed()
