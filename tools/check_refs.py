#!/usr/bin/env python3
"""Сверка трассировки: регламент → спецификации → контракт.

Проверяет:
1. каждая ссылка «§N.M» в спецификациях, PRD и контракте указывает на существующий пункт
   действующей редакции регламента;
2. каждое требование OpenSpec ссылается на пункт регламента или на решение владельца (D-NN);
3. каждый код ошибки из ErrorCode в контракте сопоставлен пункту регламента или помечен как
   технический (таблица в описании ErrorCode);
4. каждый код ошибки, упомянутый в спецификациях, есть в контракте, и наоборот — каждый
   нетехнический код контракта встречается хотя бы в одном сценарии.

Запуск: python3 tools/check_refs.py  (только стандартная библиотека)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG_DIR = ROOT / "docs" / "reglament"
SPECS = sorted((ROOT / "openspec" / "specs").glob("*/spec.md"))
CONTRACT = ROOT / "api" / "openapi.yaml"
PRD = ROOT / "docs" / "product" / "PRD.md"
DECISIONS = ROOT / "docs" / "product" / "owner-decisions.md"


def active_reglament() -> tuple[str, set[str]]:
    active = []
    for f in sorted(REG_DIR.glob("REG-*.md")):
        text = f.read_text(encoding="utf-8")
        meta = dict(re.findall(r"^(\w+):\s*(.+)$", text.split("---")[1], re.M))
        if meta.get("status") == "active":
            active.append((meta["id"], text))
    if len(active) != 1:
        sys.exit(f"ОШИБКА: действующих редакций {len(active)}, ожидается ровно одна")
    reg_id, text = active[0]
    sections = set(re.findall(r"^## §(\d+)\.", text, re.M))
    points = set(re.findall(r"^(\d+\.\d+)\.\s", text, re.M))
    return reg_id, sections | points


def cited(text: str) -> set[str]:
    out = set()
    for m in re.finditer(r"§\s?(\d+(?:\.\d+)?)(?:\s?[–-]\s?(\d+(?:\.\d+)?))?", text):
        a, b = m.group(1), m.group(2)
        out.add(a)
        if b and "." in a and "." in b and a.split(".")[0] == b.split(".")[0]:
            for i in range(int(a.split(".")[1]), int(b.split(".")[1]) + 1):
                out.add(f"{a.split('.')[0]}.{i}")
        elif b:
            out.add(b)
    return out


def main() -> int:
    reg_id, valid = active_reglament()
    decisions = set(re.findall(r"\|\s*(D-\d+)\s*\|", DECISIONS.read_text(encoding="utf-8")))
    errors: list[str] = []

    contract = CONTRACT.read_text(encoding="utf-8")
    for path in [*SPECS, PRD, CONTRACT]:
        for ref in sorted(cited(path.read_text(encoding="utf-8")) - valid):
            errors.append(f"{path.relative_to(ROOT)}: §{ref} нет в {reg_id}")

    spec_codes: set[str] = set()
    for spec in SPECS:
        text = spec.read_text(encoding="utf-8")
        spec_codes |= set(re.findall(r"`\d{3} ([A-Z_]+)`", text))
        for block in re.split(r"^### Requirement: ", text, flags=re.M)[1:]:
            title, body = block.split("\n", 1)
            head = body.split("#### Scenario")[0]
            refs = re.findall(r"D-\d+", head)
            if not cited(head) and not refs:
                errors.append(f"{spec.relative_to(ROOT)}: требование «{title}» без ссылки на регламент")
            for d in refs:
                if d not in decisions:
                    errors.append(f"{spec.relative_to(ROOT)}: «{title}» ссылается на несуществующее {d}")

    enum = re.search(r"ErrorCode:\n(?:.*\n)*?\s+enum:\n((?:\s+- [A-Z_]+\n)+)", contract)
    codes = re.findall(r"- ([A-Z_]+)", enum.group(1)) if enum else []
    mapping = dict(re.findall(r"`([A-Z_]+)`\s*\|\s*([^|\n]+?)\s*\|", contract))
    technical = {c for c, v in mapping.items() if v.strip() == "техническая"}
    for code in codes:
        if code not in mapping:
            errors.append(f"api/openapi.yaml: код {code} не сопоставлен пункту регламента")
        elif code not in technical and not cited(mapping[code]) and not re.search(r"D-\d+", mapping[code]):
            errors.append(f"api/openapi.yaml: код {code}: «{mapping[code]}» — нет ссылки на §")
    for code in sorted(spec_codes - set(codes)):
        errors.append(f"openspec: код {code} есть в сценарии, но не в контракте")
    for code in sorted(set(codes) - technical - spec_codes):
        errors.append(f"api/openapi.yaml: код {code} не покрыт ни одним сценарием OpenSpec")

    for e in errors:
        print("ОШИБКА:", e)
    print(f"{reg_id}: пунктов {len(valid)}; спецификаций {len(SPECS)}; кодов ошибок {len(codes)}; "
          f"ошибок трассировки {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
