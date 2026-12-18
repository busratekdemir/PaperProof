"""PaperProof's local Ethereum adapter. Never send references or salts over RPC."""
from __future__ import annotations

import fcntl
import json
import os
from contextlib import contextmanager
from pathlib import Path
from secrets import token_bytes
from time import perf_counter

import rfc8785
import rlp
from web3 import Web3
from web3.exceptions import Web3Exception
from requests.exceptions import RequestException


class ChainError(RuntimeError):
    """A failed check must not silently become an off-chain verification."""


def _bytes32(value: str) -> bytes:
    if not isinstance(value, str) or not value.startswith("0x") or len(value) != 66:
        raise ChainError("32 baytlık onaltılık değer gerekiyor.")
    try:
        result = bytes.fromhex(value[2:])
    except ValueError as exc:
        raise ChainError("Geçersiz onaltılık değer.") from exc
    if len(result) != 32:
        raise ChainError("Geçersiz uzunluk.")
    return result


def make_commitment(reference: dict, salt: str | None = None) -> tuple[str, str]:
    """Return (commitment, salt). Pass the stored salt to recompute the digest."""
    nonce = token_bytes(32) if salt is None else _bytes32(salt)
    if not isinstance(reference, dict) or not reference:
        raise ChainError("Referans alanları boş olamaz.")
    try:
        payload = rfc8785.dumps(reference)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ChainError("Referans, standart JSON biçimine çevrilemedi.") from exc
    digest = Web3.keccak(b"PaperProof/reference/v1\x00" + nonce + payload)
    return Web3.to_hex(digest), Web3.to_hex(nonce)


def _key(document_id: str) -> bytes:
    if not isinstance(document_id, str) or not document_id.strip():
        raise ChainError("Belge tanımlayıcısı boş olamaz.")
    return Web3.keccak(text="PaperProof/document/v1\x00" + document_id)


def _signed_legacy_tx(tx) -> bytes:
    # Hardhat's local signer signs type-0 EIP-155 transactions. Preserve that
    # exact signature for replay so restarts do not need a database re-anchor.
    raw = rlp.encode([
        tx.nonce, tx.gasPrice, tx.gas, Web3.to_bytes(hexstr=tx.to),
        tx.value, bytes(tx.input), tx.v, int.from_bytes(tx.r), int.from_bytes(tx.s),
    ])
    if Web3.keccak(raw) != tx.hash:
        raise ChainError("İşlem imzası yeniden oluşturulamadı.")
    return raw


@contextmanager
def _rpc_errors():
    try:
        yield
    except (Web3Exception, RequestException, ValueError, KeyError, TypeError, OSError) as exc:
        raise ChainError("Yerel blokzincir işlemi tamamlanamadı. Düğümü ve sürümü kontrol edin.") from exc


class Ledger:
    """Local Hardhat only. Constructor performs no IO; status() also works offline."""
    def __init__(self, url: str | None = None, state: Path | None = None):
        self.state = Path(state or os.getenv("PAPERPROOF_CHAIN_STATE") or
                          Path(__file__).resolve().parents[2] / "blockchain" / "state")
        self.url = url or os.getenv("PAPERPROOF_RPC_URL", "http://127.0.0.1:18545")
        self.web3 = Web3(Web3.HTTPProvider(self.url, request_kwargs={"timeout": 4}, exception_retry_configuration=None))

    def _contract(self):
        data = json.loads((self.state / "deployment.json").read_text())
        eth = self.web3.eth
        if (data["chainId"] != 31337 or eth.chain_id != 31337 or
                "hardhat" not in self.web3.client_version.lower() or
                Web3.to_hex(Web3.keccak(eth.get_code(data["address"]))) != data["codeHash"]):
            raise ChainError("Ağ veya sözleşme kodu dağıtım ile uyuşmuyor.")
        contract = eth.contract(address=data["address"], abi=data["abi"])
        if contract.functions.registrar().call() != data["issuer"]:
            raise ChainError("Kayıt yetkilisi geçersiz.")
        return contract, data

    def status(self) -> dict:
        try:
            with _rpc_errors():
                _, data = self._contract()
                return dict(available=True, chain_id=31337, address=data["address"],
                            issuer=data["issuer"], block=self.web3.eth.block_number,
                            deployment_gas=data["gas"], deployment_hash=data["hash"])
        except ChainError as exc:
            return dict(available=False, error=str(exc), chain_id=31337, address=None,
                        issuer=None, block=None)

    def _write(self, operation, *args) -> dict:
        start = perf_counter()
        with _rpc_errors(), (self.state / "transactions.jsonl").open("a+") as journal:
            # One journal per chain, including across API worker processes.
            fcntl.flock(journal, fcntl.LOCK_EX)
            contract, data = self._contract()
            fn = getattr(contract.functions, operation)(*args)
            eth = self.web3.eth
            journal.seek(0)
            expected = 1 + sum(1 for line in journal if line.strip())
            if eth.get_transaction_count(data["issuer"]) != expected:
                raise ChainError("İşlem günlüğü yerel zincir ile uyuşmuyor.")
            # Estimate first. A reverted mined transaction would create a nonce
            # gap in the replay journal. Keep the issuer dedicated to this app.
            params = {"from": data["issuer"], "gasPrice": 2_000_000_000}
            gas = fn.estimate_gas(params)
            tx_hash = fn.transact({**params, "gas": gas + 10_000, "nonce": expected})
            receipt = eth.wait_for_transaction_receipt(tx_hash, timeout=15, poll_latency=0.05)
            if receipt.status != 1:
                raise ChainError("Sözleşme işlemi geri çevirdi.")
            raw = _signed_legacy_tx(eth.get_transaction(tx_hash))
            timestamp = eth.get_block(receipt.blockNumber).timestamp
            journal.write(json.dumps({"raw": Web3.to_hex(raw), "timestamp": timestamp}) + "\n")
            journal.flush()
            os.fsync(journal.fileno())
            return dict(tx_hash=Web3.to_hex(tx_hash), gas_used=receipt.gasUsed, block=receipt.blockNumber,
                        latency_ms=round(1000 * (perf_counter() - start), 3))

    def register(self, document_id: str, commitment: str) -> dict:
        return self._write("registerDocument", _key(document_id), _bytes32(commitment))

    def update(self, document_id: str, commitment: str, version: int) -> dict:
        return self._write("addReferenceVersion", _key(document_id), _bytes32(commitment), version)

    def revoke(self, document_id: str) -> dict:
        return self._write("revokeDocument", _key(document_id))

    def _read(self, operation, *args):
        with _rpc_errors():
            contract, _ = self._contract()
            return getattr(contract.functions, operation)(*args).call()

    def verify(self, document_id: str, commitment: str) -> bool:
        return self._read("verifyCommitment", _key(document_id), _bytes32(commitment))

    def history(self, document_id: str) -> list[str]:
        return [Web3.to_hex(value) for value in self._read("getReferenceHistory", _key(document_id))]

    def document(self, document_id: str) -> dict:
        initial, current, timestamp, version, issuer, status = self._read("getDocument", _key(document_id))
        return dict(initial=Web3.to_hex(initial), current=Web3.to_hex(current),
                    timestamp=timestamp, version=version, issuer=issuer, active=status == 1)
