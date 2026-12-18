"""Persistent document registry. References are append-only, including rollbacks."""
import os
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import (JSON, DateTime, ForeignKey, UniqueConstraint, CheckConstraint,
                        create_engine, URL, Text)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

ROOT = Path(__file__).resolve().parents[2]
DB_URL = os.environ.get("DATABASE_URL") or URL.create(
    "postgresql+psycopg", username="paperproof", database="paperproof",
    query={"host": str(ROOT / ".local/run"), "port": "55436"})
engine = create_engine(DB_URL, pool_pre_ping=True)
Session = sessionmaker(engine, expire_on_commit=False)


def now():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = (UniqueConstraint("mode", "name"), CheckConstraint("mode in ('demo','real')"))
    id: Mapped[str] = mapped_column(primary_key=True)
    mode: Mapped[str]
    name: Mapped[str]
    lighting: Mapped[str]
    thumbnail: Mapped[str] = mapped_column(Text)
    chained: Mapped[bool]
    revoked: Mapped[bool] = mapped_column(default=False)
    revoke_tx: Mapped[dict | None] = mapped_column(JSON)
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Reference(Base):
    __tablename__ = "refs"
    doc_id: Mapped[str] = mapped_column(ForeignKey("documents.id"), primary_key=True)
    version: Mapped[int] = mapped_column(primary_key=True)
    reference: Mapped[dict] = mapped_column(JSON)
    salt: Mapped[str]
    commitment: Mapped[str]
    origin: Mapped[str]
    drift: Mapped[float]
    tx: Mapped[dict | None] = mapped_column(JSON)
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Attempt(Base):
    __tablename__ = "attempts"
    id: Mapped[int] = mapped_column(primary_key=True)
    doc_id: Mapped[str] = mapped_column(ForeignKey("documents.id"))
    decision: Mapped[str]
    score: Mapped[float | None]
    reason: Mapped[str]
    version: Mapped[int]
    latency_ms: Mapped[float]
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
