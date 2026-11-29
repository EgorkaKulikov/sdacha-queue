#!/usr/bin/env python3
"""Детерминированный триаж issue: метки по шаблону и проверка обязательных разделов.

Вход: JSON issue из GitHub (title, body, labels). Выход: JSON с метками для добавления
и списком замечаний — workflow публикует их комментарием.

Правила:
* фича (метка enhancement или заголовок «[feature]») обязана иметь раздел «Критерии приёмки»
  с хотя бы одним сценарием «Дано … Когда … Тогда …»;
* фича ссылается на пункт регламента (§N.M) или явно пишет «требует изменения регламента»;
* ссылки §N.M проверяются по действующей редакции;
* bug обязан иметь «Шаги» и «Ожидалось / получено».
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def points() -> set[str]:
    for f in sorted((ROOT / "docs" / "reglament").glob("REG-*.md")):
        t = f.read_text(encoding="utf-8")
        if re.search(r"^status:\s*active\s*$", t, re.M):
            return set(re.findall(r"^(\d+\.\d+)\.\s", t, re.M))
    return set()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("issue_json")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    issue = json.loads(Path(a.issue_json).read_text(encoding="utf-8"))
    title, body = issue.get("title", ""), issue.get("body") or ""
    labels = {lbl["name"] if isinstance(lbl, dict) else lbl for lbl in issue.get("labels", [])}
    add, notes = set(), []

    kind = ("feature" if "enhancement" in labels or title.lower().startswith("[feature]") else
            "bug" if "bug" in labels or title.lower().startswith("[bug]") else
            "question" if "question" in labels or title.lower().startswith("[question]") else None)
    if kind == "feature":
        add.add("enhancement")
        ac = re.search(r"Критерии приёмки(.+?)(?:\n###|\Z)", body, re.S)
        scen = len(re.findall(r"Дано.+?Когда.+?Тогда", ac.group(1), re.S)) if ac else 0
        if scen == 0:
            notes.append("Нет критериев приёмки в форме «Дано … Когда … Тогда …» — задачу нельзя проверить.")
            add.add("needs-acceptance-criteria")
        refs = re.findall(r"§\s?(\d+\.\d+)", body)
        proposes_change = "требует изменения регламента" in body.lower()
        bad = [r for r in refs if r not in points()]
        if bad and not proposes_change:
            notes.append("Ссылки на несуществующие пункты регламента: " + ", ".join(f"§{r}" for r in bad))
        elif bad:
            # Issue предлагает новый пункт — несуществующий номер ожидаем, это не ошибка автора.
            notes.append("Предлагаемые пункты (в действующей редакции их нет): " + ", ".join(f"§{r}" for r in bad)
                         + ". Нужно решение владельца.")
        if not refs and not proposes_change:
            notes.append("Нет ссылки на пункт регламента и нет пометки «требует изменения регламента».")
        if proposes_change:
            add.add("needs-reglament-change")
    elif kind == "bug":
        add.add("bug")
        for section in ("Шаги", "Ожидалось", "Получено"):
            if section not in body:
                notes.append(f"Нет раздела «{section}».")
    elif kind == "question":
        add.add("question")
    else:
        notes.append("Issue создана не по шаблону: выберите feature, bug или question.")
        add.add("needs-template")
    # «Готово к работе» — только если нет замечаний и не ждём решения владельца по регламенту.
    if not notes and kind == "feature" and "needs-reglament-change" not in add:
        add.add("ready-for-review")
    Path(a.out).write_text(json.dumps({"kind": kind, "add_labels": sorted(add), "notes": notes},
                                      ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"kind": kind, "add_labels": sorted(add), "notes": notes}, ensure_ascii=False))


if __name__ == "__main__":
    main()
