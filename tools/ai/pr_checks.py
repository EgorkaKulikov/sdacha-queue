#!/usr/bin/env python3
"""Детерминированные проверки PR — до любого AI-шага, без модели.

1. Изменён api/openapi.yaml → в том же PR должен быть openspec/changes/<id>/
   (или архив openspec/changes/archive/…). Порядок «спецификация → контракт → код», AGENTS.md.
2. Версия контракта (info.version) поднята, если контракт изменён.
3. Сгенерированный код не правится без изменения контракта.
4. Отчёт oasdiff о ломающих изменениях (готовый файл передаётся через --breaking).

Пишет Markdown-отчёт в --out и возвращает 1, если есть ошибки (warnings не роняют).
"""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GENERATED = ("backend/app/generated/", "frontend/src/api/schema.d.ts")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False).stdout


def version_at(ref: str) -> str | None:
    text = git("show", f"{ref}:api/openapi.yaml")
    m = re.search(r"^info:\n(?:  .*\n)*?  version:\s*['\"]?([^'\"\n]+)", text, re.M)
    return m.group(1).strip() if m else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--breaking", help="вывод oasdiff breaking (текст)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    files = git("diff", "--name-only", f"{a.base}...{a.head}").split()
    contract = "api/openapi.yaml" in files
    spec_change = any(f.startswith("openspec/changes/") for f in files)
    generated = [f for f in files if f.startswith(GENERATED)]
    errors, warnings, ok = [], [], []

    if contract and not spec_change:
        errors.append("Изменён `api/openapi.yaml`, но в PR нет `openspec/changes/<id>/`. "
                      "Порядок AGENTS.md: сначала изменение спецификации, потом контракт.")
    elif contract:
        ok.append("Контракт изменён вместе с изменением OpenSpec.")
    if contract:
        old, new = version_at(a.base), version_at(a.head)
        if old == new:
            errors.append(f"Контракт изменён, а `info.version` осталась `{new}`.")
        else:
            ok.append(f"Версия контракта: `{old}` → `{new}`.")
    if generated and not contract:
        errors.append("Изменён сгенерированный код без изменения контракта: " + ", ".join(f"`{g}`" for g in generated)
                      + ". Сгенерированное руками не правят (AGENTS.md).")

    breaking = ""
    if a.breaking and Path(a.breaking).exists():
        breaking = Path(a.breaking).read_text(encoding="utf-8").strip()
    if contract:
        if breaking and "error" in breaking.lower():
            warnings.append("oasdiff нашёл ломающие изменения контракта — нужен раздел «Изменения API» "
                            "в описании PR и перегенерация клиентов.")
        elif breaking or a.breaking:
            ok.append("oasdiff: ломающих изменений нет.")

    lines = ["### Детерминированные проверки PR", "",
             f"Изменено файлов: {len(files)}; контракт: {'да' if contract else 'нет'}; "
             f"изменение OpenSpec: {'да' if spec_change else 'нет'}.", ""]
    lines += [f"- ❌ {e}" for e in errors] + [f"- ⚠️ {w}" for w in warnings] + [f"- ✅ {o}" for o in ok]
    if not (errors or warnings or ok):
        lines.append("- ✅ Контракт и сгенерированный код не затронуты.")
    if breaking and contract:
        lines += ["", "<details><summary>oasdiff breaking</summary>", "", "```", breaking[:6000], "```", "</details>"]
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
