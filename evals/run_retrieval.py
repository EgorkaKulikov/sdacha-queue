#!/usr/bin/env python3
"""Оценка retrieval бота поддержки на evals/golden.yaml.

    uv run --with pyyaml evals/run_retrieval.py              # таблица трёх конфигураций → evals/results/
    uv run --with pyyaml evals/run_retrieval.py --gate       # регрессионный гейт для CI (конфигурация «c»)

Конфигурации (эксперимент «как ломается RAG»):
  a  без фильтра применимости, чанки = пункты       (архив и черновик участвуют в ранжировании)
  b  с фильтром, чанки фиксированной длины (окна)   (пункт режется и склеивается с соседями)
  c  с фильтром, чанки = пункты регламента          (рабочая конфигурация)

Метрики (k = 3):
  recall@k  — доля вопросов answer/escalate, где в top-k есть чанк действующей редакции,
              покрывающий ожидаемый пункт;
  MRR       — средняя обратная позиция первого такого чанка (0, если нет);
  leak@k    — доля вопросов, где в top-k попал чанк архивной или черновой редакции;
  refuse ok — доля вопросов refuse, на которых поиск отказал;
  false ref — доля вопросов answer/escalate, на которых поиск ошибочно отказал;
  behaviour — доля вопросов, где поведение поиска правильное целиком:
              для answer/escalate — нет отказа и есть попадание в top-k; для refuse — отказ.
Порог отказа подбирается ТОЛЬКО на dev и для каждой конфигурации отдельно.
test видели при отладке (первый прогон печатал всю таблицу) — честная оценка обобщения только holdout:
он дописан после первого прогона и до любых правок поиска, на нём ничего не подбирается.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "support"))
from retrieve import Retriever  # noqa: E402

K = 3
DATE = "2026-12-01"
CONFIGS = {
    "a": dict(mode="points", use_filter=False, label="без фильтра применимости, пункты"),
    "b": dict(mode="fixed", use_filter=True, label="с фильтром, окна по 45 слов"),
    "c": dict(mode="points", use_filter=True, label="с фильтром, пункты (рабочая)"),
}
THRESHOLDS = [round(0.1 * i, 1) for i in range(31)]
GATE_FILE = ROOT / "evals" / "gate.yaml"


def load_golden():
    return yaml.safe_load((ROOT / "evals" / "golden.yaml").read_text(encoding="utf-8"))


def evaluate(retr: Retriever, items, threshold: float):
    rows = []
    for it in items:
        res = retr.search(it["q"], k=K, refuse_below=threshold)
        expected = set(it.get("points") or [])
        rank = next((i + 1 for i, h in enumerate(res.hits)
                     if h.chunk.status == "active" and h.chunk.points & expected), None)
        leak = any(h.chunk.status != "active" for h in res.hits)
        rows.append(dict(id=it["id"], expect=it["expect"], refused=res.refused, rank=rank, leak=leak,
                         strength=round(res.strength, 2), top=[h.chunk.cid for h in res.hits]))
    return rows


def metrics(rows):
    pos = [r for r in rows if r["expect"] != "refuse"]
    neg = [r for r in rows if r["expect"] == "refuse"]
    ok = [(not r["refused"] and r["rank"] is not None) for r in pos] + [r["refused"] for r in neg]
    return {
        "n": len(rows),
        "recall@3": sum(r["rank"] is not None for r in pos) / len(pos) if pos else 0,
        "MRR": sum(1 / r["rank"] for r in pos if r["rank"]) / len(pos) if pos else 0,
        "leak@3": sum(r["leak"] for r in rows) / len(rows),
        "refuse ok": sum(r["refused"] for r in neg) / len(neg) if neg else 0,
        "false ref": sum(r["refused"] for r in pos) / len(pos) if pos else 0,
        "behaviour": sum(ok) / len(ok),
    }


def tune(retr, dev):
    """Порог отказа по dev: максимум behaviour, при равенстве — максимум сбалансированной точности
    решения «отказать / отвечать» (среднее refuse ok и 1 − false ref), затем меньший порог.

    Первая версия при равенстве тянулась к 1.0 «по привычке» и на плато 0.1…0.9 выбрала 0.9 —
    половина ответимых вопросов holdout получила ложный отказ (evals/results/run2-tiebreak-1.0.md).
    """
    def key(t):
        m = metrics(evaluate(retr, dev, t))
        return (round(m["behaviour"], 6), round((m["refuse ok"] + 1 - m["false ref"]) / 2, 6), -t)

    return max(THRESHOLDS, key=key)


def fmt(m):
    return " | ".join(f"{m[k]:.2f}" for k in ["recall@3", "MRR", "leak@3", "refuse ok", "false ref", "behaviour"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true", help="сравнить конфигурацию c с порогами evals/gate.yaml")
    a = ap.parse_args()
    golden = load_golden()
    dev = [g for g in golden if g["split"] == "dev"]
    test = [g for g in golden if g["split"] == "test"]
    holdout = [g for g in golden if g["split"] == "holdout"]

    out = ROOT / "evals" / "results"
    out.mkdir(exist_ok=True)
    lines = [f"# Retrieval: golden {len(golden)} вопросов (dev {len(dev)}, test {len(test)}, holdout {len(holdout)}),"
             f" k={K}, дата {DATE}\n",
             "| конф. | что | порог (dev) | часть | recall@3 | MRR | leak@3 | refuse ok | false ref | behaviour |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    detail = []
    results = {}
    for key, cfg in CONFIGS.items():
        retr = Retriever(mode=cfg["mode"], use_filter=cfg["use_filter"], date=DATE)
        thr = tune(retr, dev)
        for part, items in (("dev", dev), ("test", test), ("holdout", holdout), ("all", golden)):
            rows = evaluate(retr, items, thr)
            m = metrics(rows)
            results[(key, part)] = m
            lines.append(f"| {key} | {cfg['label']} | {thr:.1f} | {part} | {fmt(m)} |")
            if part == "all":
                detail.append(f"\n## Конфигурация {key}: {cfg['label']}, порог {thr:.1f}\n")
                detail.append("| id | ожидание | отказ | ранг | утечка | сила | top-3 |\n|---|---|---|---|---|---|---|")
                for r in rows:
                    detail.append(f"| {r['id']} | {r['expect']} | {'да' if r['refused'] else ''} | {r['rank'] or '—'} "
                                  f"| {'ДА' if r['leak'] else ''} | {r['strength']} | {', '.join(r['top'])} |")
    (out / "retrieval.md").write_text("\n".join(lines) + "\n" + "\n".join(detail) + "\n", encoding="utf-8")
    print("\n".join(lines))

    if a.gate:
        gate = yaml.safe_load(GATE_FILE.read_text(encoding="utf-8"))
        m = results[("c", "all")]
        failed = []
        for name, bound in gate["min"].items():
            if m[name] < bound:
                failed.append(f"{name} = {m[name]:.2f} < {bound}")
        for name, bound in gate.get("max", {}).items():
            if m[name] > bound:
                failed.append(f"{name} = {m[name]:.2f} > {bound}")
        if failed:
            print("\nГЕЙТ НЕ ПРОЙДЕН (конфигурация c, весь набор):\n  " + "\n  ".join(failed))
            return 1
        print("\nгейт пройден")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
