"""PostgreSQL-specific commitments and lifecycle against a disposable Hardhat node."""
import os
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
import pytest

from paperproof.chain import Ledger
from paperproof.db import ROOT, Session
from paperproof.main import app

pytestmark = pytest.mark.skipif(os.getenv("PAPERPROOF_QA") != "1", reason="Run scripts.qa for isolation.")


def test_postgres_lifecycle_and_immutable_first_reference():
    with Session() as db:
        assert db.scalar(text("SELECT current_schema()")).startswith("paperproof_qa_")

    samples = ROOT / "datasets/synthetic/DEMO-001"
    original = (samples / "00.jpg").read_bytes()
    repeat = (samples / "01.jpg").read_bytes()
    name = "PG-TEST-" + uuid4().hex
    with TestClient(app) as client:
        result = client.post("/api/demo/documents", files={"file": ("first.jpg", original)},
                             data={"name": name, "lighting": "backlit", "chained": "true"})
        assert result.status_code == 200, result.text[:300]
        doc_id = result.json()["document"]["id"]
        url = "/api/demo/documents/" + doc_id
        first = client.get(url + "?check=true").json()
        assert first["history"][0]["tx"]["gas_used"] > 0
        assert client.get("/api/real/documents/" + doc_id).status_code == 404

        with pytest.raises(DBAPIError, match="değiştirilemez"):
            with Session.begin() as db:
                db.execute(text("UPDATE refs SET salt = 'tampered' WHERE doc_id = :id"),
                           {"id": doc_id})
        with pytest.raises(DBAPIError, match="değiştirilemez"):
            with Session.begin() as db:
                db.execute(text("DELETE FROM refs WHERE doc_id = :id AND version = 1"),
                           {"id": doc_id})

        verified = client.post("/api/demo/compare", files={"file": ("second.jpg", repeat)},
                               data={"key": doc_id, "method": "D", "verify": "true"})
        assert verified.status_code == 200, verified.text[:300]
        result = verified.json()
        assert result["decision"] == "VERIFIED" and result["audited"]
        assert result["updated"]
        assert Ledger().history(doc_id) == [v["commitment"] for v in result["history"]]
        assert client.post(url + "/rollback/1").json() == {"version": 3}
        restored = client.get(url + "?check=true").json()
        assert restored["history"][0] == first["history"][0]
        assert restored["remote"]["initial"] == first["history"][0]["commitment"]
        assert restored["history"][-1]["origin"] == "v1 geri yüklendi"
        assert client.post(url + "/revoke").json()["revoked"]
        assert not client.get(url + "?check=true").json()["remote"]["active"]
