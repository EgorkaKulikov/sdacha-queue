#!/usr/bin/env python3
"""Deterministic part of the documentation check against the contract and the reglament.

Checks every *.md in README.md, docs/help/, backend/README.md, frontend/README.md:
1. mentioned `/api/...` paths exist in api/openapi.yaml ({x} parameters are compared as a template);
2. mentioned UPPER_CASE error codes from the code dictionary exist in the contract;
3. §N.M references point to an existing clause of the reglament edition in force;
4. threshold numbers: if a document says booking/cancellation happens "at least N hours"
   or "N hours before", N matches the reglament;
5. relative links to repository files point to existing files.

Returns 1 on errors, writes a Markdown report to --out.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.reglament import active_text  # noqa: E402

# Thresholds as the reglament phrases them.
REG_THRESHOLD = re.compile(r"at least (\d+)\s*(?:hours?|h\b)", re.I)

# "book/cancel ... at least N hours", "book ... N hours before".
DOC_THRESHOLD_EN = re.compile(
    r"(?:book\w*|cancel\w*)[^.\n]{0,60}?(?:at least|within|in)\s+(\d+)\s*hours?", re.I
)
DOC_THRESHOLD_EN_BEFORE = re.compile(
    r"(?:book\w*|cancel\w*)[^.\n]{0,60}?(\d+)\s*-?\s*hours?\s+before", re.I
)


def active_reglament() -> str:
    return active_text()[1]


def reglament_hours(reg: str) -> list[str]:
    return sorted(set(REG_THRESHOLD.findall(reg)))


def doc_thresholds(text: str) -> set[str]:
    return set(DOC_THRESHOLD_EN.findall(text)) | set(DOC_THRESHOLD_EN_BEFORE.findall(text))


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
    hours = reglament_hours(reg)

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
        # an API path — only if no directory name precedes it (`../api/openapi.yaml` is a file, not a route)
        for p in set(re.findall(r"(?<![\w.])(/api/[A-Za-z0-9_{}/-]+)", text)):
            if not any(r.match(p) for r in path_res):
                errors.append(f"`{rel}`: path `{p}` is missing in the contract")
        for c in set(re.findall(r"`([A-Z][A-Z_]{3,})`", text)):
            if c.endswith("_") or c in {"PATH", "HOME", "UTC", "README", "AGENTS"} or c.startswith(("SDACHA_", "OPENAI_", "AI_", "LLM_")):
                continue
            if c not in codes:
                errors.append(f"`{rel}`: code `{c}` is missing in the `ErrorCode` of the contract")
        for sec, pt in re.findall(r"§\s?(\d+)\.(\d+)", text):
            if f"{sec}.{pt}" not in points:
                errors.append(f"`{rel}`: reference to a missing reglament clause §{sec}.{pt}")
        for n in doc_thresholds(text):
            if hours and n not in hours:
                errors.append(f"`{rel}`: threshold «{n} hours», while the reglament says {', '.join(hours)}")
        for link in re.findall(r"\]\(((?!https?:|#|mailto:)[^)#\s]+)", text):
            if not (doc.parent / link).resolve().exists():
                errors.append(f"`{rel}`: link `{link}` points to a missing file")

    lines = ["### Documentation vs the contract and the reglament (deterministic part)", "",
             "Checked: " + ", ".join(f"`{c}`" for c in checked), ""]
    lines += [f"- ❌ {e}" for e in errors] or ["- ✅ No discrepancies found."]
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(lines))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
