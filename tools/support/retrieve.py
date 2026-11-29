"""Поиск по корпусу поддержки: фильтр применимости → BM25 → порог отказа.

Порядок важен: сначала отбрасываем неприменимые редакции (архив, черновик, ещё не вступившие),
и только потом ранжируем. Если ранжировать всё и фильтровать top-k, черновик с «похожими словами»
займёт место и вытеснит действующую норму (см. evals: конфигурация «без фильтра»).
"""
from __future__ import annotations

from dataclasses import dataclass

try:  # запуск как пакета (python -m tools.support.ask) и как скрипта
    from .bm25 import BM25, tokens
    from .corpus import Chunk, applicable, build
except ImportError:  # pragma: no cover
    from bm25 import BM25, tokens  # type: ignore
    from corpus import Chunk, applicable, build  # type: ignore

# Порог отказа: минимальная оценка BM25 лучшего чанка на одно значимое слово вопроса.
# Подобран на dev-части evals/golden.yaml (см. evals/results/threshold.md), на test не тюнится.
REFUSE_BELOW = 0.8


@dataclass
class Hit:
    chunk: Chunk
    score: float


@dataclass
class Result:
    hits: list[Hit]
    refused: bool
    strength: float  # лучшая оценка на слово запроса


def norm_date(date: str) -> str:
    return date + "T23:59:59Z" if len(date) == 10 else date


class Retriever:
    def __init__(self, mode: str = "points", use_filter: bool = True, date: str = "2026-12-01"):
        self.mode, self.use_filter, self.date = mode, use_filter, norm_date(date)
        all_chunks = build(mode)
        self.chunks = [c for c in all_chunks if applicable(c, self.date)] if use_filter else all_chunks
        self.index = BM25([c.text for c in self.chunks])

    def search(self, query: str, k: int = 3, refuse_below: float = REFUSE_BELOW) -> Result:
        scores = self.index.scores(query)
        order = sorted(range(len(scores)), key=lambda i: (-scores[i], self.chunks[i].cid))
        hits = [Hit(self.chunks[i], scores[i]) for i in order[:k] if scores[i] > 0]
        q = max(len(tokens(query)), 1)
        strength = (hits[0].score / q) if hits else 0.0
        return Result(hits, strength < refuse_below, strength)
