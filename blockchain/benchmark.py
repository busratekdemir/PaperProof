"""Paired local DEMO benchmark. It creates a disposable, separate Hardhat node."""
from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "backend"))
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from paperproof import capture, dataset, registry
from paperproof.chain import Ledger
from paperproof.db import DB_URL, Reference

OPERATIONS = ["register", "verify", "update", "revoke"]


@contextmanager
def hardhat(state: Path):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    env = dict(os.environ, PAPERPROOF_RPC_URL=url, PAPERPROOF_CHAIN_STATE=str(state))
    command = [str(HERE / "node_modules/.bin/hardhat"), "node", "--network",
               "paperproof", "--hostname", "127.0.0.1", "--port", str(port)]
    with subprocess.Popen(command, cwd=HERE, stdout=subprocess.DEVNULL, env=env) as process:
        try:
            ledger = Ledger(url, state)
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("Hardhat başlatılamadı.")
                if ledger.web3.is_connected():
                    break
                time.sleep(0.1)
            subprocess.run(["node", "scripts/deploy.js"], cwd=HERE, env=env, check=True)
            # Registry operations construct their own Web3 clients from this
            # process's environment. Restrict them to this temporary node.
            rpc_env = {key: env[key] for key in ("PAPERPROOF_RPC_URL", "PAPERPROOF_CHAIN_STATE")}
            previous = {key: os.getenv(key) for key in rpc_env}
            os.environ.update(rpc_env)
            try:
                yield ledger
            finally:
                for key, value in previous.items():
                    if value is None:
                        os.environ.pop(key)
                    else:
                        os.environ[key] = value
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()


def reference_pairs():
    """Use two actual DEMO capture references per available synthetic sheet."""
    captures = {}
    for row in dataset.read("demo"):
        index = int(row["sequence"])
        if index > 1:
            continue
        data = dataset.resolve("demo", row).read_bytes()
        ref = capture.analyze(data, images=False)["reference"]
        if ref:
            captures.setdefault(row["paper_id"], {})[index] = ref
    pairs = [(name, refs[0], refs[1]) for name, refs in captures.items() if len(refs) == 2]
    if not pairs:
        raise RuntimeError("Önce DEMO görüntülerini oluşturun.")
    return pairs


@contextmanager
def temporary_registry():
    """Restrict ORM writes to session-local PostgreSQL tables, even on errors."""
    engine = create_engine(DB_URL, poolclass=NullPool)
    if engine.dialect.name != "postgresql":
        raise RuntimeError("Kıyaslama için PostgreSQL gerekiyor.")
    with engine.connect() as connection:
        with connection.begin():
            connection.exec_driver_sql("SET search_path = pg_temp")
            for table in ("documents", "refs"):
                connection.exec_driver_sql(
                    f"CREATE TEMP TABLE {table} (LIKE public.{table} INCLUDING ALL)"
                )
            connection.exec_driver_sql(
                "ALTER TABLE refs ADD FOREIGN KEY(doc_id) REFERENCES documents(id)"
            )
        yield sessionmaker(connection, expire_on_commit=False)


def lifecycle(session, chained, name, initial, updated):
    """Measure the real registry path, excluding capture and matching cost."""
    records = {}
    for operation in OPERATIONS:
        start = time.perf_counter_ns()
        receipt = None
        with session.begin() as db:
            if operation == "register":
                doc = registry.enroll(db, "demo", name, "backlit", initial, chained)
                key = doc.id
            else:
                doc, refs = registry.lookup(db, "demo", key, write=operation != "verify")
                registry.audit(doc, refs)
                if operation == "update":
                    new_ref = registry.append(db, doc, updated, 2, "DEMO")
                    registry.audit(doc, [*refs, new_ref])
                    receipt = new_ref.tx
                elif operation == "revoke":
                    if doc.chained:
                        receipt = doc.revoke_tx = Ledger().revoke(key)
                    doc.revoked = True
        elapsed = (time.perf_counter_ns() - start) / 1e6
        if operation == "register" and chained:
            with session() as db:
                receipt = db.get(Reference, (key, 1)).tx
        records[operation] = (elapsed, receipt["gas_used"] if receipt else 0)
    return records, key


def run(n):
    pairs = reference_pairs()
    with tempfile.TemporaryDirectory(prefix="paperproof-bench-") as temp:
        with hardhat(Path(temp)) as ledger, temporary_registry() as session:
            info = ledger.status()
            rows = []
            for i in range(n + 1):
                sheet, first, second = pairs[(i - 1) % len(pairs)]
                arms = {}
                # Alternate order. Index 0 is warm-up and excluded.
                for on in [i % 2, 1 - i % 2]:
                    arms[on], key = lifecycle(session, bool(on), f"DEMO-{i}-{on}", first, second)
                    if on:
                        doc = key
                if i:
                    for op in OPERATIONS:
                        off = arms[0][op][0]
                        enabled, gas = arms[1][op]
                        rows.append(dict(mode="DEMO", pair=i, paper_id=sheet, operation=op,
                                         without_ms=off, with_ms=enabled, delta_ms=enabled-off, gas_used=gas))
            last = ledger.document(doc)
            history = ledger.history(doc)
        with hardhat(Path(temp)) as restored:
            if (last != restored.document(doc) or history != restored.history(doc)
                    or last["active"] or last["version"] != 2):
                raise RuntimeError("Yeniden başlatma kontrolü geçmedi.")
    metrics = ["without_ms", "with_ms", "delta_ms", "gas_used"]
    operations = [
        dict(operation=op, **{
            key: round(median(row[key] for row in rows if row["operation"] == op), 6)
            for key in metrics
        }) for op in OPERATIONS
    ]
    summary = dict(mode="DEMO", n=n, chain_id=info["chain_id"], address=info["address"],
                   deployment_gas=info["deployment_gas"], architecture=platform.machine(),
                   operations=operations, replay_verified=True, sheets=min(n, len(pairs)),
                   baseline="DEMO referansları, RFC 8785 + Keccak-256 ve geçici PostgreSQL tabloları",
                   method="Isınma sonrası eşleştirilmiş medyanlar, ayrı yerel Hardhat ağı, görüntü işleme hariç")
    return rows, summary


def export(rows, summary, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out.mkdir(exist_ok=True, parents=True)
    (out / "chain.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    with (out / "chain.csv").open("w", newline="") as sink:
        writer = csv.DictWriter(sink, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    ops = summary["operations"]
    names = ["Kayıt", "Kontrol", "Güncelleme", "İptal"]
    fig, (time_ax, gas_ax) = plt.subplots(2, 1, figsize=(8, 6.5), layout="constrained")
    fig.suptitle(f"DEMO • Yerel Hardhat maliyeti ({summary['n']} çift)", weight="bold")
    for shift, metric, label, color in [
        (-0.18, "without_ms", "Zincirsiz", "#117D83"),
        (0.18, "with_ms", "Hardhat", "#7353D8"),
    ]:
        bars = time_ax.bar([x + shift for x in range(4)], [x[metric] for x in ops],
                           0.34, label=label, color=color)
        time_ax.bar_label(bars, [f"{x[metric]:.2f}".replace(".", ",") for x in ops], padding=3)
    time_ax.margins(y=0.16)
    time_ax.set_ylabel("Medyan süre (ms)")
    time_ax.set_xticks(range(4), names)
    time_ax.legend(loc="upper center", bbox_to_anchor=(0.50, 1.21), ncol=2, frameon=False)
    gas = gas_ax.bar(names, [x["gas_used"] for x in ops], width=0.53, color="#27395A")
    gas_ax.bar_label(gas, [f"{x['gas_used']:,.0f}".replace(",", ".") for x in ops], padding=3)
    gas_ax.margins(y=0.16)
    gas_ax.set_ylabel("Medyan gas (işlem)")
    gas_ax.set_xlabel("Kontrol, salt okunur eth_call kullanır. Ağda gas harcanmaz.")
    for suffix in ("png", "svg"):
        fig.savefig(out / f"chain.{suffix}", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=int, default=20)
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error("--pairs must be positive")
    results, report = run(args.pairs)
    export(results, report, ROOT / "reports" / "demo")
    print(json.dumps(report, ensure_ascii=False, indent=2))
