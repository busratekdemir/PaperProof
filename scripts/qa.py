"""Run writable end-to-end tests in a temporary PostgreSQL schema and Hardhat network."""
from __future__ import annotations

from contextlib import contextmanager
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from uuid import uuid4

import httpx
from sqlalchemy import create_engine, make_url
from sqlalchemy.pool import NullPool
from blockchain.benchmark import hardhat
from paperproof.db import DB_URL, ROOT


@contextmanager
def schema_url():
    # The generated identifier is internal and contains only letters, digits and underscore.
    name = "paperproof_qa_" + uuid4().hex
    url = make_url(DB_URL)
    if url.get_backend_name() != "postgresql":
        raise RuntimeError("Uçtan uca test için PostgreSQL gerekli.")
    engine = create_engine(url, poolclass=NullPool)
    with engine.begin() as conn:
        conn.exec_driver_sql(f"CREATE SCHEMA {name}")
    try:
        options = url.query.get("options", "")
        yield url.update_query_dict({"options": f"{options} -csearch_path={name}".strip()})
    finally:
        with engine.begin() as conn:
            conn.exec_driver_sql(f"DROP SCHEMA {name} CASCADE")
        engine.dispose()


@contextmanager
def serve(env):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    command = [sys.executable, "-m", "uvicorn", "paperproof.main:app", "--host", "127.0.0.1",
               "--port", str(port), "--no-access-log", "--no-proxy-headers"]
    url = f"http://127.0.0.1:{port}"
    with subprocess.Popen(command, cwd=ROOT, env=env) as process:
        try:
            deadline = monotonic() + 20
            with httpx.Client(timeout=1, trust_env=False) as client:
                while monotonic() < deadline and process.poll() is None:
                    try:
                        result = client.get(url + "/api/demo/overview")
                        if result.is_success and result.json()["chain"]["available"]:
                            break
                    except httpx.RequestError:
                        pass
                    sleep(0.15)
                else:
                    raise RuntimeError("Yalıtılmış API istasyonu hazırlanamadı.")
            yield url
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=6)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def main():
    with TemporaryDirectory(prefix="paperproof-qa-") as temp, hardhat(Path(temp)), schema_url() as url:
        env = dict(os.environ, PYTHONPATH=str(ROOT / "backend"),
                   DATABASE_URL=url.render_as_string(hide_password=False), PAPERPROOF_QA="1",
                   PAPERPROOF_TEST_CHAIN="1", MPLCONFIGDIR=str(ROOT / ".local/matplotlib"))
        env.pop("PAPERPROOF_PASSWORD", None)
        subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env, check=True)
        subprocess.run([sys.executable, "-m", "alembic", "check"], cwd=ROOT, env=env, check=True)
        subprocess.run([sys.executable, "scripts/seed.py"], cwd=ROOT, env=env, check=True)
        subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_api.py", "tests/test_postgres.py"],
                       cwd=ROOT, env=env, check=True)
        with serve(env) as base:
            subprocess.run(["npm", "run", "e2e"], cwd=ROOT / "frontend",
                           env=dict(env, PAPERPROOF_QA_URL=base), check=True)


if __name__ == "__main__":
    main()
