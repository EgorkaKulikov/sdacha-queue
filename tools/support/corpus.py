"""Корпус для поддержки: регламент и справка, разбиение на чанки, фильтр применимости.

Только стандартная библиотека. Метаданные редакции регламента берутся из front matter файла
(id, version, status, effective_from); у справки — тот же формат, status=active.

Режимы разбиения:
  points — один чанк на пункт регламента «N.M.» (с заголовком раздела) и одна статья справки целиком;
  fixed  — окна по WINDOW слов подряд по всему тексту документа, без учёта пунктов.
Каждый чанк знает, какие пункты регламента он покрывает (`points`): для пункта — он сам,
для окна — все пункты, слова которых попали в окно, для справки — пункты, на которые она ссылается.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = [ROOT / "docs" / "reglament", ROOT / "docs" / "help"]
WINDOW = 45


@dataclass
class Chunk:
    cid: str  # «REG-QUEUE-2 §3.4», «HELP-02», «REG-QUEUE-2 #7»
    doc: str
    status: str
    effective_from: str | None
    version: str | None
    text: str
    points: set[str] = field(default_factory=set)  # пункты действующей редакции, которые покрывает чанк

    @property
    def meta(self) -> str:
        return f"{self.doc} · status={self.status} · effective_from={self.effective_from or '—'}"


def _front_matter(text: str) -> tuple[dict, str]:
    _, fm, body = text.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        meta[k.strip()] = None if v in ("null", "") else v
    return meta, body


def _documents():
    for d in SOURCES:
        for f in sorted(d.glob("*.md")):
            if f.name == "README.md":
                continue
            meta, body = _front_matter(f.read_text(encoding="utf-8"))
            yield meta, body


POINT = re.compile(r"^(\d+\.\d+)\.\s+(.*)$")
SECTION = re.compile(r"^##\s+§\d+\.\s+(.*)$")
REF = re.compile(r"§(\d+\.\d+)")


def _reg_lines(body: str):
    """(номер пункта или None, текст строки, заголовок раздела) для строк регламента."""
    section = ""
    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith("# "):
            continue
        m = SECTION.match(line)
        if m:
            section = m.group(1)
            continue
        p = POINT.match(line)
        yield (p.group(1) if p else None), line, section


def build(mode: str = "points") -> list[Chunk]:
    chunks: list[Chunk] = []
    for meta, body in _documents():
        doc, status, eff, ver = meta["id"], meta["status"], meta.get("effective_from"), meta.get("version")
        is_reg = doc.startswith("REG-")
        own = (lambda pts: pts) if doc == "REG-QUEUE-2" else (lambda pts: set())
        if mode == "points":
            if is_reg:
                for num, line, section in _reg_lines(body):
                    if num:
                        chunks.append(Chunk(f"{doc} §{num}", doc, status, eff, ver,
                                            f"{section}. {line}", own({num})))
            else:
                text = re.sub(r"\s+", " ", body.replace("#", " ")).strip()
                chunks.append(Chunk(doc, doc, status, eff, ver, text, set(REF.findall(text))))
        elif mode == "fixed":
            words: list[tuple[str, str | None]] = []
            if is_reg:
                current = None
                for num, line, _ in _reg_lines(body):
                    current = num or current
                    words += [(w, current) for w in line.split()]
            else:
                text = re.sub(r"\s+", " ", body.replace("#", " ")).strip()
                words = [(w, None) for w in text.split()]
            for i in range(0, len(words), WINDOW):
                part = words[i:i + WINDOW]
                text = " ".join(w for w, _ in part)
                pts = {p for _, p in part if p} if is_reg else set(REF.findall(text))
                chunks.append(Chunk(f"{doc} #{i // WINDOW + 1}", doc, status, eff, ver, text,
                                    own(pts) if is_reg else pts))
        else:
            raise ValueError(mode)
    return chunks


def applicable(chunk: Chunk, date: str) -> bool:
    """Фильтр применимости — ДО ранжирования: только действующие и уже вступившие в силу."""
    return chunk.status == "active" and chunk.effective_from is not None and chunk.effective_from <= date
