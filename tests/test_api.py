"""Exercise the ASGI app against isolated SQLite and disposable capture folders."""
from types import SimpleNamespace
import io

import cv2
from fastapi.testclient import TestClient
import numpy as np
import pytest
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from paperproof import dataset, db, main, registry
from paperproof.chain import ChainError
from paperproof.experiments import load_calibration
from paperproof.simulator import capture, sheet


@pytest.fixture(scope="module")
def frames():
    texture = sheet([20261217, 1])
    # Only temporary fixture data enters the real-mode test routes.
    return SimpleNamespace(
        first=capture(texture, [20261217, 1, 0, 1])[0],
        second=capture(texture, [20261217, 1, 1, 1], 1)[0],
        other=capture(sheet(917), 803)[0],
        extra=capture(sheet(917), 804, 1)[0],
        blank=cv2.imencode(".png", np.full((420, 420), 177, np.uint8))[1].tobytes(),
    )


class FakeChain:
    def __init__(self):
        self.log = {}
        self.revoked = set()
        self.available = True

    def status(self):
        return {"available": self.available}

    def register(self, key, digest):
        if not self.available:
            raise ChainError("Test kesintisi")
        assert key not in self.log
        self.log[key] = [digest]
        return {"tx_hash": "enrollment"}

    def document(self, key):
        if not self.available:
            raise ChainError("Test kesintisi")
        versions = self.log[key]
        return dict(initial=versions[0], current=versions[-1], version=len(versions),
                    active=key not in self.revoked)

    def history(self, key):
        return self.log[key]

    def verify(self, key, digest):
        return self.log[key][-1] == digest and key not in self.revoked

    def update(self, key, digest, version):
        assert version == len(self.log[key]) + 1
        self.log[key].append(digest)
        return {"tx_hash": str(version)}

    def revoke(self, key):
        self.revoked.add(key)
        return {"tx_hash": "revoked"}


@pytest.fixture
def env(monkeypatch, tmp_path, frames):
    engine = create_engine(f"sqlite:///{tmp_path / 'station.sqlite'}")
    db.Base.metadata.create_all(engine)
    sessions = sessionmaker(engine, expire_on_commit=False)
    chain = FakeChain()
    monkeypatch.delenv("PAPERPROOF_PASSWORD", raising=False)
    monkeypatch.setattr(main, "Session", sessions)
    monkeypatch.setattr(main, "Ledger", lambda: chain)
    monkeypatch.setattr(registry, "Ledger", lambda: chain)
    monkeypatch.setattr(dataset, "ROOT", tmp_path)
    monkeypatch.setattr(main, "ROOT", tmp_path)
    folder = dataset.folder("demo")
    folder.mkdir(parents=True)
    (folder / "one.jpg").write_bytes(frames.first)
    (folder / "manifest.csv").write_text(
        "paper_id,path,sequence,lighting,condition,session,angle\nDEMO-001,one.jpg,0,backlit,clean,1,0\n"
    )
    with TestClient(main.app) as client:
        yield SimpleNamespace(c=client, session=sessions, chain=chain)
    engine.dispose()


def upload(c, path, content, **fields):
    return c.post("/api/" + path, data=fields, files={"file": ("camera.jpg", content)})


def register(c, frame, mode="demo", name="Test", chained=False):
    return upload(c, f"{mode}/documents", frame, name=name, lighting="backlit", chained=chained)


def stored(c, frame, **options):
    response = register(c, frame, **options)
    assert response.status_code == 200, response.text[:120]
    return response.json()["document"]["id"]


def test_access_controls_and_mode_isolation(env, frames, monkeypatch):
    c = env.c
    assert c.get("/api/invalid/overview").status_code == 422
    assert c.get("/api/demo/overview", headers={"Host": "untrusted.test"}).status_code == 403
    assert c.post("/api/demo/quality", headers={"Origin": "https://untrusted.test"}).status_code == 403
    assert c.get("/api/demo/samples/0").content == frames.first
    assert c.get("/api/demo/samples/-1").status_code == 404
    key = stored(c, frames.first)
    assert c.get("/api/real/documents/" + key).status_code == 404
    assert register(c, frames.first, mode="real").status_code == 422
    # A lossless re-encoding of the same decoded photograph remains a DEMO sample.
    png = io.BytesIO()
    with Image.open(io.BytesIO(frames.first)) as image:
        image.convert("RGB").save(png, format="PNG")
    assert register(c, png.getvalue(), mode="real").status_code == 422
    assert register(c, frames.first).status_code == 409
    assert not c.get("/api/real/overview").json()["documents"]
    overview = c.get("/api/demo/overview").json()
    assert len(overview["documents"]) == 1 and overview["dataset"]["images"] == 1
    monkeypatch.setenv("PAPERPROOF_PASSWORD", "test-session-secret")
    assert c.get("/api/demo/overview").status_code == 401
    assert c.get("/api/demo/overview", auth=("lab", "wrong")).status_code == 401
    assert c.get("/api/demo/overview", auth=("lab", "test-session-secret")).status_code == 200


def test_invalid_missing_low_quality_and_untrained(env, frames):
    c = env.c
    assert c.post("/api/demo/quality").status_code == 422
    assert upload(c, "real/quality", b"invalid").status_code == 422
    assert register(c, frames.blank, mode="real").json()["decision"] == "LOW_IMAGE_QUALITY"
    assert not c.get("/api/real/overview").json()["documents"]
    key = stored(c, frames.other, mode="real")
    bad = upload(c, "real/compare", frames.blank, key=key, verify=True)
    assert bad.json()["decision"] == "LOW_IMAGE_QUALITY"
    comparison = upload(c, "real/compare", frames.extra, key=key, verify=True).json()
    assert comparison["decision"] == "INCONCLUSIVE" and not comparison["updated"]
    assert "updated_reference" not in comparison and "reference" not in comparison
    assert len(comparison["history"]) == 1
    assert set(comparison["images"]) == {"original", "processed", "texture", "regions", "matches", "heatmap"}
    doc = c.get("/api/real/documents/" + key).json()
    assert len(doc["attempts"]) == 2 and doc["attempts"][1]["score"] is None
    assert not {"reference", "salt"} & set(doc["history"][0])
    assert c.post("/api/real/experiment").status_code == 422


def test_db_tamper_detection(env, frames):
    key = stored(env.c, frames.first)
    with env.session.begin() as session:
        ref = session.get(db.Reference, (key, 1))
        ref.reference = dict(ref.reference, schema=2)
    assert env.c.get("/api/demo/documents/" + key).status_code == 409
    assert upload(env.c, "demo/compare", frames.second, key=key, verify=True).status_code == 409


def test_chain_faults_fail_closed(env, frames):
    c = env.c
    env.chain.available = False
    assert register(c, frames.first, chained=True).status_code == 503
    with env.session() as s:
        assert not s.scalars(select(db.Document)).all()
    env.chain.available = True
    key = stored(c, frames.first, chained=True)
    url = "/api/demo/documents/" + key
    assert c.get(url + "?check=true").json()["remote"]["active"]
    env.chain.available = False
    assert upload(c, "demo/compare", frames.second, key=key, verify=True).status_code == 503
    env.chain.available = True
    env.chain.log[key][0] = "0x" + "ff"*32
    assert c.get(url + "?check=true").status_code == 409
    assert c.post(url + "/revoke").status_code == 409
    assert upload(c, "demo/compare", frames.second, key=key, verify=True).status_code == 409
    assert not c.get(url).json()["attempts"]


def test_laboratory_no_write_live_version_rollback_and_revoke(env, frames, monkeypatch):
    c = env.c
    # Mock calibration is confined to this transaction test.
    monkeypatch.setattr(main, "load_bundle", lambda mode, root: (
        {"D": {"reject": 0.2, "accept": 0.3, "update": 0.4, "max_drift": 0.8}}, None))
    key = stored(c, frames.first, chained=True)
    url = "/api/demo/documents/" + key
    assert upload(c, "demo/compare", frames.second, key=key, method="C", verify=True).status_code == 422
    lab = upload(c, "demo/compare", frames.second, key=key, method="D").json()
    assert not lab["updated"] and len(lab["history"]) == 1
    assert not c.get(url).json()["attempts"]
    live = upload(c, "demo/compare", frames.second, key=key, verify=True).json()
    assert live["updated"] and live["audited"] and live["decision"] == "VERIFIED"
    assert live["history"][1]["drift"] == pytest.approx(live["proposed_drift"])
    assert c.post(url + "/rollback/2").status_code == 422
    assert c.post(url + "/rollback/1").json() == {"version": 3}
    with env.session() as s:
        first, second, third = s.scalars(select(db.Reference).order_by(db.Reference.version)).all()
        assert first.reference == third.reference and first.reference != second.reference
        assert first.commitment != third.commitment and first.salt != third.salt
        assert env.chain.log[key] == [first.commitment, second.commitment, third.commitment]
    assert c.post(url + "/revoke").json()["revoked"]
    assert not c.get(url + "?check=true").json()["remote"]["active"]
    assert c.post(url + "/rollback/1").status_code == 409
    assert upload(c, "demo/compare", frames.second, key=key, verify=True).status_code == 409


def test_published_demo_model_if_available(env, frames, monkeypatch):
    if not load_calibration("demo", db.ROOT):
        pytest.skip("Önce DEMO deneyini çalıştırın.")
    monkeypatch.setattr(main, "ROOT", db.ROOT)
    key = stored(env.c, frames.first)
    test = upload(env.c, "demo/compare", frames.second, key=key, verify=True).json()
    assert test["decision"] == "VERIFIED"
    assert all(0 <= r["probability"] <= 1 for r in test["regions"])
    other = upload(env.c, "demo/compare", frames.other, key=key, verify=True).json()
    assert other["decision"] in ("INCONCLUSIVE", "REJECTED") and not other["updated"]


def test_collect_is_atomic_and_keeps_low_quality_probes(env, frames):
    def send(*photos, code="K001", condition="clean"):
        return env.c.post("/api/real/collect", data={
            "paper_id": code, "condition": condition, "lighting": "reflected", "session": 2, "angle": 10,
        }, files=[("files", ("image.jpg", data)) for data in photos])
    assert send(frames.first).status_code == 422
    assert send(frames.other, code="../escape").status_code == 422
    assert send(frames.other, code="DEMO-3").status_code == 422
    assert send(frames.other, condition="folded").status_code == 422
    assert send(frames.blank).status_code == 422
    assert send(frames.other, b"not an image").status_code == 422
    assert send(frames.other, frames.other).status_code == 409
    assert dataset.read("real") == []
    assert send(frames.other, frames.extra).json()["count"] == 2
    assert send(frames.extra, code="K002").status_code == 409
    assert not send(frames.blank, condition="folded").json()["qualities"][0]["ok"]
    rows = dataset.read("real")
    assert [r["sequence"] for r in rows] == ["0", "1", "2"]
    assert [dataset.resolve("real", r).read_bytes() for r in rows] == [
        frames.other, frames.extra, frames.blank]


def test_experiment_job_controls_without_retraining(env, monkeypatch):
    from threading import Event
    from time import monotonic, sleep

    started, finish = Event(), Event()
    calls = []

    def runner(*, mode, root, seed):
        calls.append((mode, root, seed))
        started.set()
        assert finish.wait(5)

    monkeypatch.setattr(main, "jobs", {"demo": {"state": "idle"}, "real": {"state": "idle"}})
    monkeypatch.setattr(main, "run_experiment", runner)
    assert env.c.post("/api/demo/experiment", data={"seed": 23}).status_code == 202
    try:
        assert started.wait(5)
        assert env.c.get("/api/demo/reports").json()["job"]["state"] == "running"
        assert env.c.post("/api/demo/experiment").status_code == 409
    finally:
        finish.set()
    deadline = monotonic() + 5
    while monotonic() < deadline:
        if env.c.get("/api/demo/reports").json()["job"]["state"] == "done":
            break
        sleep(0.02)
    else:
        pytest.fail("Arka plan deneyi tamamlanma durumuna geçmedi.")
    assert calls == [("demo", main.ROOT, 23)]
