#!/usr/bin/env python3
"""Детерминированная часть проверки документации против контракта и регламента.

Проверяет все *.md в README.md, docs/help/, backend/README.md, frontend/README.md:
1. упомянутые пути `/api/...` существуют в api/openapi.yaml (параметры {x} сравниваются как шаблон);
2. упомянутые коды ошибок в ВЕРХНЕМ_РЕГИСТРЕ из словаря кодов существуют в контракте;
3. ссылки «§N.M» указывают на существующий пункт действующей редакции регламента;
4. числа порогов: если документ говорит о записи/отмене «за N час…», N совпадает с регламентом;
5. относительные ссылки на файлы репозитория ведут на существующие файлы.

Возвращает 1 при ошибках, пишет Markdown-отчёт в --out.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def active_reglament() -> str:
    for f in sorted((ROOT / "docs" / "reglament").glob("REG-*.md")):
        t = f.read_text(encoding="utf-8")
        if re.search(r"^status:\s*active\s*$", t, re.M):
            return t
    raise SystemExit("нет действующей редакции регламента")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    contract = (ROOT / "api" / "openapi.yaml").read_text(encoding="utf-8")
    paths = re.findall(r"^  (/api/\S+):", contract, re.M)
    path_res = [re.compile("^" + re.sub(r"\\\{[^}]+\\\}", r"[^/]+", re.escape(p)) + "$") for p in paths]
    codes = set(re.findall(r"^\s+- ([A-Z][A-Z_]{3,})$", contract, re.M))
    reg = active_reglament()
    points = set(re.findall(r"^(\d+\.\d+)\.\s", reg, re.M))
    hours = sorted(set(re.findall(r"не менее (\d+) час", reg)))

    docs = [ROOT / "README.md", *sorted((ROOT / "docs" / "help").glob("*.md")),
            ROOT / "backend" / "README.md", ROOT / "frontend" / "README.md"]
    errors: list[str] = []
    checked = []
    for doc in docs:
        if not doc.exists():
            continue
        rel = doc.relative_to(ROOT)
        checked.append(str(rel))
        text = doc.read_text(encoding="utf-8")
        # путь API — только если перед ним не имя каталога (`../api/openapi.yaml` — это файл, а не маршрут)
        for p in set(re.findall(r"(?<![\w.])(/api/[A-Za-z0-9_{}/-]+)", text)):
            if not any(r.match(p) for r in path_res):
                errors.append(f"`{rel}`: путь `{p}` отсутствует в контракте")
        for c in set(re.findall(r"`([A-Z][A-Z_]{3,})`", text)):
            if c.endswith("_") or c in {"PATH", "HOME", "UTC", "README", "AGENTS"} or c.startswith(("SDACHA_", "OPENAI_", "AI_", "LLM_")):
                continue
            if c not in codes:
                errors.append(f"`{rel}`: код `{c}` отсутствует в `ErrorCode` контракта")
        for sec, pt in re.findall(r"§\s?(\d+)\.(\d+)", text):
            if f"{sec}.{pt}" not in points:
                errors.append(f"`{rel}`: ссылка на несуществующий пункт регламента §{sec}.{pt}")
        for n in set(re.findall(r"(?:записат|отмен)\w*[^.\n]{0,40}?за (\d+) час", text)):
            if hours and n not in hours:
                errors.append(f"`{rel}`: порог «за {n} час…», а в регламенте {', '.join(hours)}")
        for link in re.findall(r"\]\(((?!https?:|#|mailto:)[^)#\s]+)", text):
            if not (doc.parent / link).resolve().exists():
                errors.append(f"`{rel}`: ссылка `{link}` ведёт на несуществующий файл")

    lines = ["### Документация против контракта и регламента (детерминированная часть)", "",
             "Проверено: " + ", ".join(f"`{c}`" for c in checked), ""]
    lines += [f"- ❌ {e}" for e in errors] or ["- ✅ Расхождений не найдено."]
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
