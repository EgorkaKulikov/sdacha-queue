#!/usr/bin/env python3
"""Детерминированный changelog из conventional-подобных коммитов между тегами.

Префиксы этого репозитория: feat, fix, spec, contract, design, backend, frontend, docs, tools, ci, chore,
а также id изменения OpenSpec («add-availability-flags: …»). Номер PR берётся из «(#N)» в заголовке.

  python3 tools/ai/changelog.py --tag v0.1.0 [--prev v0.0.0] --out CHANGELOG.part.md
"""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUPS = [
    ("Возможности", ("feat",)),
    ("Спецификация и контракт", ("spec", "contract")),
    ("Исправления", ("fix",)),
    ("Backend", ("backend",)),
    ("Frontend", ("frontend",)),
    ("Дизайн", ("design",)),
    ("Документация", ("docs",)),
    ("Процесс и инструменты", ("tools", "ci", "chore", "process")),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--prev")
    ap.add_argument("--repo", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rng = f"{a.prev}..{a.tag}" if a.prev else a.tag
    log = subprocess.run(["git", "log", "--no-merges", "--format=%h%x09%s", rng], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.strip().splitlines()
    buckets: dict[str, list[str]] = {g: [] for g, _ in GROUPS}
    buckets["Изменения OpenSpec"] = []
    buckets["Прочее"] = []
    for line in log:
        sha, subj = line.split("\t", 1)
        m = re.match(r"^([a-z][a-z0-9-]*)(?:\([^)]*\))?(!)?:\s*(.+)$", subj)
        pr = re.search(r"\(#(\d+)\)", subj)
        ref = f"#{pr.group(1)}" if pr else sha
        text = re.sub(r"\s*\(#\d+\)", "", m.group(3) if m else subj)
        entry = f"- {text} ({ref})" + (" — **ломающее**" if m and m.group(2) else "")
        prefix = m.group(1) if m else ""
        for g, prefixes in GROUPS:
            if prefix in prefixes:
                buckets[g].append(entry)
                break
        else:
            if m and "-" in prefix and (ROOT / "openspec" / "changes" / "archive").exists():
                buckets["Изменения OpenSpec"].append(f"- `{prefix}`: {text} ({ref})")
            else:
                buckets["Прочее"].append(entry)
    out = [f"## {a.tag}", "", f"Коммитов: {len(log)}; диапазон `{rng}`.", ""]
    for g, items in buckets.items():
        if items:
            out += [f"### {g}", *items, ""]
    Path(a.out).write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
