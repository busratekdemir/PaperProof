"""Single-operator research station. Same-origin UI, no third-party services."""
import base64
import json
import logging
import os
from secrets import compare_digest
from threading import Thread
from time import perf_counter
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from . import dataset, registry, vision
from .db import ROOT, Attempt, Document, Session
from .chain import ChainError, Ledger
from .experiments import load_bundle, load_calibration, run_experiment

Mode = Literal["demo", "real"]
Lighting = Literal["backlit", "reflected"]
Condition = Literal["clean", "folded", "crumpled", "marked", "photocopy"]
app = FastAPI(title="PaperProof", version="1.0", docs_url=None, redoc_url=None)
jobs = {mode: dict(state="idle") for mode in ("demo", "real")}


@app.middleware("http")
async def local_access(request: Request, call_next):
    secret = os.getenv("PAPERPROOF_PASSWORD")
    if secret:
        expected = b"Basic " + base64.b64encode(("lab:" + secret).encode())
        if not compare_digest(request.headers.get("authorization", "").encode(), expected):
            return Response(status_code=401, headers={"WWW-Authenticate": 'Basic realm="PaperProof"'})
    elif request.url.hostname not in {"localhost", "127.0.0.1", "::1", "testserver"}:
        return Response(status_code=403)
    origin = request.headers.get("origin")
    if request.method != "GET" and origin and origin != str(request.base_url).rstrip("/"):
        return Response(status_code=403)
    length = request.headers.get("content-length", "0")
    if not length.isascii() or not length.isdecimal() or len(length) > 12:
        return JSONResponse({"detail": "İstek boyutu geçersiz."}, 400)
    if int(length) > 256 * 1024**2:
        return JSONResponse({"detail": "Tek yüklemede 256 MB sınırı aşıldı."}, 413)
    result = await call_next(request)
    result.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api/") else "no-cache"
    result.headers["X-Content-Type-Options"] = "nosniff"
    result.headers["X-Frame-Options"] = "DENY"
    result.headers["Permissions-Policy"] = "camera=(self), microphone=()"
    return result


@app.exception_handler(ChainError)
def chain_error(_, exc):
    return JSONResponse({"detail": str(exc)}, 503)


@app.exception_handler(IntegrityError)
def duplicate(_, exc):
    return JSONResponse({"detail": "Aynı isim veya sürüm kayıtlı. Listeyi yenileyin."}, 409)


@app.exception_handler(ValueError)
def invalid(_, exc):
    return JSONResponse({"detail": str(exc)}, 422)


def report(mode, name="summary.json"):
    file = ROOT / "reports" / mode / name
    return json.loads(file.read_text()) if file.is_file() else None


@app.get("/api/{mode}/overview")
def overview(mode: Mode):
    with Session() as db:
        docs = db.scalars(select(Document).filter_by(mode=mode).order_by(Document.created.desc())).all()
        attempts = db.scalar(select(func.count(Attempt.id)).join(Document).where(Document.mode == mode))
        return dict(documents=[registry.public(d) for d in docs], attempts=attempts,
                    chain=Ledger().status(), dataset=dataset.counts(mode),
                    calibrated=bool(load_calibration(mode, ROOT)),
                    samples=[dict(index=i, **{k: r[k] for k in ("paper_id", "sequence", "lighting", "condition")})
                             for i, r in enumerate(dataset.read("demo"))] if mode == "demo" else [])


@app.get("/api/demo/samples/{index}")
def demo_file(index: int):
    rows = dataset.read("demo")
    if not 0 <= index < len(rows):
        raise HTTPException(404, "Örnek bulunamadı.")
    return FileResponse(dataset.resolve("demo", rows[index]))


def capture(mode, file):
    data = file.file.read(32 * 1024**2 + 1)
    if mode == "real":
        dataset.exclude_demo(data)
    value = vision.analyze(data)
    return value.pop("reference"), value


@app.post("/api/{mode}/quality")
def quality(mode: Mode, file: UploadFile):
    return capture(mode, file)[1]


@app.post("/api/{mode}/documents")
def register(mode: Mode, file: UploadFile, name: str = Form(...), lighting: Lighting = Form(...),
             chained: bool = Form(True)):
    ref, data = capture(mode, file)
    if not ref:
        return dict(**data, decision="LOW_IMAGE_QUALITY", reason="Kayıt oluşturulmadı.")
    with Session.begin() as db:
        doc = registry.enroll(db, mode, name, lighting, ref, chained)
        return dict(**data, document=registry.public(doc))


@app.get("/api/{mode}/documents/{key}")
def detail(mode: Mode, key: str, check: bool = False):
    with Session() as db:
        doc, refs = registry.lookup(db, mode, key)
        return dict(document=registry.public(doc), history=registry.history(refs),
                    remote=registry.audit(doc, refs) if check else None,
                    attempts=registry.recent(db, key))


@app.post("/api/{mode}/documents/{key}/rollback/{version}")
def rollback(mode: Mode, key: str, version: int):
    with Session.begin() as db:
        doc, refs = registry.lookup(db, mode, key, write=True)
        if not 1 <= version < len(refs):
            raise HTTPException(422, "Önceki bir sürümü seçin.")
        registry.audit(doc, refs)
        old = refs[version-1]
        registry.append(db, doc, old.reference, len(refs)+1, f"v{version} geri yüklendi", old.drift)
        return {"version": len(refs)+1}


@app.post("/api/{mode}/documents/{key}/revoke")
def revoke(mode: Mode, key: str):
    with Session.begin() as db:
        doc, refs = registry.lookup(db, mode, key, write=True)
        registry.audit(doc, refs)
        if doc.chained:
            doc.revoke_tx = Ledger().revoke(key)
        doc.revoked = True
        return registry.public(doc)


@app.post("/api/{mode}/compare")
def compare(mode: Mode, file: UploadFile, key: str = Form(...),
            method: Literal["A", "B", "C", "D"] = Form("D"), verify: bool = Form(False)):
    """Laboratory runs never mutate live references. Only D can write."""
    start = perf_counter()
    if verify and method != "D":
        raise HTTPException(422, "Canlı güncelleme yalnızca D yöntemiyle yapılabilir.")
    probe, data = capture(mode, file)
    with Session.begin() as db:
        doc, refs = registry.lookup(db, mode, key, write=verify)
        if doc.revoked:
            raise HTTPException(409, "İptal edilmiş belge.")
        remote = registry.audit(doc, refs)
        thresholds, predictor = load_bundle(mode, ROOT)
        result = vision.compare(refs[0].reference, refs[-1].reference, probe, method,
                                thresholds.get(method), predictor if method == "D" else None,
                                images=True, adaptive=verify)
        data["images"].update(result.pop("images"))
        proposed = result.pop("updated_reference")
        if verify and proposed and result["decision"] == "VERIFIED":
            refs.append(registry.append(db, doc, proposed, len(refs)+1,
                                        "Kontrollü güncelleme", result["proposed_drift"]))
            registry.audit(doc, refs)
        elapsed = round((perf_counter()-start)*1000, 2)
        if verify:
            db.add(Attempt(doc_id=key, version=len(refs), decision=result["decision"],
                           score=result["score"] if probe else None, reason=result["reason"],
                           latency_ms=elapsed))
        return dict(**data, **result, latency_ms=elapsed, audited=bool(remote),
                    history=registry.history(refs), updated=bool(verify and proposed))


@app.post("/api/real/collect")
def collect(files: list[UploadFile] = File(...), paper_id: str = Form(..., pattern=r"^[A-Z][A-Z0-9_-]{0,39}$"),
            condition: Condition = Form(...), lighting: Lighting = Form(...),
            session: int = Form(1, ge=1), angle: float = Form(0, ge=-90, le=90)):
    if paper_id.startswith("DEMO-") or not 1 <= len(files) <= 50:
        raise HTTPException(422, "Kâğıt kodunu ve dosya sayısını kontrol edin.")
    if not dataset.lock.acquire(blocking=False):
        raise HTTPException(409, "Veri kümesi kullanımda.")
    try:
        return dataset.collect(files, paper_id, lighting, condition, session, angle)
    finally:
        dataset.lock.release()


def run(mode, seed):
    try:
        run_experiment(mode=mode, root=ROOT, seed=seed)
        jobs[mode] = {"state": "done"}
    except Exception as exc:
        logging.exception("Deney durduruldu")
        jobs[mode] = {"state": "error", "error": str(exc)}
    finally:
        dataset.lock.release()


@app.post("/api/{mode}/experiment", status_code=202)
def start_experiment(mode: Mode, seed: int = Form(42, ge=0, le=2147483647)):
    if not dataset.read(mode):
        raise HTTPException(422, "Deney için önce bağımsız çekimleri toplayın.")
    if not dataset.lock.acquire(blocking=False):
        raise HTTPException(409, "Başka bir deney veya yükleme sürüyor.")
    jobs[mode] = {"state": "running"}
    Thread(target=run, args=(mode, seed), daemon=True).start()
    return jobs[mode]


@app.get("/api/{mode}/reports")
def reports(mode: Mode):
    folder = ROOT / "reports" / mode
    return dict(summary=report(mode), benchmark=report(mode, "chain.json"), job=jobs[mode],
                files=sorted(p.name for p in folder.glob("*") if p.suffix in {".csv", ".svg", ".png", ".json"}),
                papers=sorted(p.name for p in (ROOT / "research").glob("*.md")))


@app.get("/api/{mode}/reports/{name}")
def download(mode: Mode, name: str):
    if name not in reports(mode)["files"]:
        raise HTTPException(404)
    return FileResponse(ROOT / "reports" / mode / name, filename=name)


@app.get("/api/paper/{name}")
def manuscript(name: str):
    if name not in [p.name for p in (ROOT / "research").glob("*.md")]:
        raise HTTPException(404)
    return FileResponse(ROOT / "research" / name, filename=name)


@app.get("/api/frame.pdf")
def frame():
    return FileResponse(ROOT / "docs/kalibrasyon.pdf", filename="PaperProof-A4.pdf")


app.mount("/", StaticFiles(directory=ROOT / "frontend/dist", html=True, check_dir=False))
