"""Local receipts and digest integrity tests. No public network is used."""
import json
import os
from uuid import uuid4

import pytest
from web3 import Web3

from paperproof.chain import ChainError, Ledger, make_commitment


def test_canonical_keccak_known_input():
    salt = "0x" + "02" * 32
    digest, saved = make_commitment({"ç": 1.0, "a": [1, True, -0.0]}, salt)
    payload = '{"a":[1,true,0],"ç":1}'.encode()
    assert digest == Web3.to_hex(Web3.keccak(b"PaperProof/reference/v1\x00" + b"\x02" * 32 + payload))
    assert saved == salt
    assert digest == make_commitment({"a": [1, True, 0], "ç": 1}, salt)[0]


def test_random_salts_and_detect_tampering():
    ref = {"features": [{"a": 0.11}]}
    first, salt = make_commitment(ref)
    second, new_salt = make_commitment(ref)
    assert first != second and salt != new_salt
    assert make_commitment(ref, salt)[0] == first
    ref["features"][0]["a"] = 0.12
    assert make_commitment(ref, salt)[0] != first


@pytest.mark.parametrize("ref,salt", [
    ({}, None), ({"n": float("nan")}, None), ({"n": float("inf")}, None),
    ({"n": 1}, "ab"), ({"n": 1}, "0x" + "zz" * 32),
])
def test_rejects_bad_commitments(ref, salt):
    with pytest.raises(ChainError):
        make_commitment(ref, salt)


def test_missing_and_malformed_deployment(tmp_path):
    ledger = Ledger(state=tmp_path)
    assert not ledger.status()["available"]
    digest, _ = make_commitment({"x": 1})
    with pytest.raises(ChainError):
        ledger.verify("test", digest)
    (tmp_path / "deployment.json").write_text("{}")
    with pytest.raises(ChainError):
        ledger.register("test", digest)
    with pytest.raises(ChainError):
        ledger.verify("", digest)
    with pytest.raises(ChainError):
        ledger.verify("test", "0x123")


def active_ledger():
    ledger = Ledger()
    if not ledger.status()["available"]:
        if os.getenv("PAPERPROOF_TEST_CHAIN") == "1":
            pytest.fail("Hardhat must be running and deployed.")
        pytest.skip("Start and deploy the local Hardhat network for this integration test.")
    return ledger


def test_wrong_runtime_is_rejected(tmp_path):
    ledger = active_ledger()
    deployment = json.loads((ledger.state / "deployment.json").read_text())
    deployment["codeHash"] = "0x" + "aa" * 32
    (tmp_path / "deployment.json").write_text(json.dumps(deployment))
    assert not Ledger(state=tmp_path).status()["available"]


def test_onchain_lifecycle():
    ledger = active_ledger()
    document = "DEMO/test/" + uuid4().hex
    a, salt = make_commitment({"v": 1})
    b, _ = make_commitment({"v": 2}, salt)
    assert not ledger.verify(document, a)
    with pytest.raises(ChainError):
        ledger.document(document)
    receipt = ledger.register(document, a)
    assert receipt["gas_used"] > 0 and receipt["latency_ms"] > 0
    assert ledger.document(document)["initial"] == a
    assert ledger.verify(document, a)
    assert not ledger.verify(document, b)
    with pytest.raises(ChainError):
        ledger.register(document, b)
    with pytest.raises(ChainError):
        ledger.update(document, b, 3)
    assert ledger.history(document) == [a]
    updated = ledger.update(document, b, 2)
    assert receipt["block"] < updated["block"]
    assert ledger.verify(document, b)
    assert not ledger.verify(document, a)
    assert ledger.history(document) == [a, b]
    doc = ledger.document(document)
    assert doc["current"] == b and doc["initial"] == a and doc["version"] == 2
    ledger.revoke(document)
    assert not ledger.document(document)["active"]
    assert not ledger.verify(document, b)
    with pytest.raises(ChainError):
        ledger.update(document, a, 3)
