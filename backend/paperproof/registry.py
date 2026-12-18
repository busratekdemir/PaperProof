"""The contract protects reference integrity. Only a calibrated matcher identifies a sheet."""
import base64
import uuid
import cv2
import numpy as np
from fastapi import HTTPException
from sqlalchemy import select
from .chain import Ledger, make_commitment
from .db import Document, Reference, Attempt


def public(doc):
    return {key: getattr(doc, key) for key in
            ("id", "mode", "name", "created", "lighting", "thumbnail", "chained", "revoked", "revoke_tx")}


def thumbnail(reference):
    tile = base64.b64decode(reference["regions"][0]["texture"])
    gray = cv2.imdecode(np.frombuffer(tile, np.uint8), cv2.IMREAD_GRAYSCALE)
    small = cv2.resize(gray, (96, 80), interpolation=cv2.INTER_AREA)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", small)[1]).decode()


def append(db, doc, data, version, origin, drift=0.0):
    commit, salt = make_commitment(data)
    ref = Reference(doc_id=doc.id, version=version, reference=data, salt=salt,
                    commitment=commit, origin=origin, drift=drift)
    if doc.chained:
        ledger = Ledger()
        ref.tx = (ledger.register(doc.id, commit) if version == 1
                  else ledger.update(doc.id, commit, version))
    db.add(ref)
    db.flush()
    return ref


def enroll(db, mode, name, lighting, data, chained=True):
    name = name.strip()
    if not 1 <= len(name) <= 80 or not data:
        raise HTTPException(422, "Geçerli bir ad ve kaliteli bir çekim gerekli.")
    doc = Document(id=f"{mode}-{uuid.uuid4().hex}", mode=mode, name=name, lighting=lighting,
                   chained=chained, thumbnail=thumbnail(data))
    db.add(doc)
    db.flush()  # Check uniqueness before issuing the transaction.
    append(db, doc, data, 1, "İlk kayıt")
    return doc


def lookup(db, mode, key, *, write=False):
    stmt = select(Document).where(Document.id == key, Document.mode == mode)
    doc = db.scalar(stmt.with_for_update() if write else stmt)
    if not doc or not doc.id.startswith(mode + "-"):
        raise HTTPException(404, "Belge bu veri kümesinde bulunamadı.")
    if write and doc.revoked:
        raise HTTPException(409, "Kayıt iptal edilmiş.")
    refs = db.scalars(select(Reference).where(Reference.doc_id == key)
                      .order_by(Reference.version)).all()
    if not refs or any(r.version != i or make_commitment(r.reference, r.salt)[0] != r.commitment
                       for i, r in enumerate(refs, 1)):
        raise HTTPException(409, "Yerel referans bütünlüğü bozulmuş.")
    if doc.chained != all(bool(r.tx) for r in refs) or any(bool(r.tx) != doc.chained for r in refs):
        raise HTTPException(409, "Zincir ayarları kayıtla tutarsız.")
    return doc, refs


def audit(doc, refs):
    if not doc.chained:
        return None
    chain = Ledger()
    remote = chain.document(doc.id)
    consistent = (remote["initial"] == refs[0].commitment
                  and remote["current"] == refs[-1].commitment
                  and remote["version"] == len(refs)
                  and remote["active"] != doc.revoked
                  and chain.history(doc.id) == [r.commitment for r in refs]
                  and (doc.revoked or chain.verify(doc.id, refs[-1].commitment)))
    if not consistent:
        raise HTTPException(409, "Zincir ile yerel kayıt uyuşmuyor. İşlem durduruldu.")
    return remote


def history(refs):
    return [{k: getattr(r, k) for k in ("version", "commitment", "created", "origin", "tx", "drift")}
            for r in refs]


def recent(db, key):
    return db.scalars(select(Attempt).where(Attempt.doc_id == key)
                      .order_by(Attempt.id.desc()).limit(30)).all()
