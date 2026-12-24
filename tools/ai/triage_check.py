#!/usr/bin/env python3
"""Deterministic issue triage: template labels and a check of the mandatory sections.

Input: issue JSON from GitHub (title, body, labels). Output: JSON with labels to add and a list
of notes — the workflow publishes them as a comment. Both the English and the legacy Russian
template wording are recognised.

Rules:
* a feature (the enhancement label or a «[feature]» title) must have an Acceptance criteria
  section with at least one «Given … When … Then …» scenario;
* a feature references a reglament clause (§N.M) or explicitly says «requires a reglament change»;
* §N.M references are checked against the edition in force;
* a bug must have Steps and Expected / Actual sections.
* a feature that changes window booking availability must cite an owner decision or an approved
  reglament-change request; it must not be taken as ready for implementation.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.reglament import active_text, points as reg_points  # noqa: E402


def points() -> set[str]:
    return {p for p in reg_points(active_text()[1]) if "." in p}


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
        # Accept Markdown headings and the legacy inline wording, regardless of case.
        ac = re.search(
            r"^\s*###\s*Acceptance criteria\s*$([\s\S]*?)(?=^\s*###(?:\s|$)|\Z)",
            body,
            re.IGNORECASE | re.MULTILINE,
        )
        if not ac:
            ac = re.search(r"Acceptance criteria(.+?)(?:\n###|\Z)", body, re.IGNORECASE | re.S)
        scen = bool(re.search(r"\bgiven\b.*?\bwhen\b.*?\bthen\b", ac.group(1), re.IGNORECASE | re.S)) if ac else False
        if not scen:
            notes.append("No acceptance criteria in the «Given … When … Then …» form — the task cannot be verified.")
            add.add("needs-acceptance-criteria")
        refs = re.findall(r"§\s?(\d+\.\d+)", body)
        low = body.lower()
        proposes_change = ("requires a reglament change" in low
                           or "requires a regulation change" in low)
        bad = [r for r in refs if r not in points()]
        if bad and not proposes_change:
            notes.append("References to missing reglament clauses: " + ", ".join(f"§{r}" for r in bad))
        elif bad:
            # The issue proposes a new clause — a missing number is expected, not the author's error.
            notes.append("Proposed clauses (absent from the edition in force): " + ", ".join(f"§{r}" for r in bad)
                         + ". An owner decision is needed.")
        if not refs and not proposes_change:
            notes.append("No reference to a reglament clause and no «requires a reglament change» mark.")
        if proposes_change:
            add.add("needs-reglament-change")
        availability_change = bool(re.search(
            r"\b(close|closure|temporarily|reopen|opening)\b.{0,120}\b(window|booking|recording)\b"
            r"|\b(window|booking|recording)\b.{0,120}\b(close|closure|temporarily|reopen)\b",
            body,
            re.IGNORECASE | re.S,
        ))
        owner = re.search(r"Owner decision\s*/\s*reglament change\s*\n(?:[^#]*?)(D-\d+|requires a reglament change)",
                          body, re.IGNORECASE)
        if availability_change and not owner:
            notes.append(
                "This feature changes window booking availability. It needs an approved D-NN owner "
                "decision or an explicit «requires a reglament change» request."
            )
            add.add("needs-owner-decision")
    elif kind == "bug":
        add.add("bug")
        for section in ("Steps", "Expected", "Actual"):
            if section not in body:
                notes.append(f"No «{section}» section.")
    elif kind == "question":
        add.add("question")
    else:
        notes.append("The issue was not created from a template: choose feature, bug or question.")
        add.add("needs-template")
    # «Ready for review» — only when there are no notes and no owner decision on the reglament is pending.
    if not notes and kind == "feature" and "needs-reglament-change" not in add:
        add.add("ready-for-review")
    Path(a.out).write_text(json.dumps({"kind": kind, "add_labels": sorted(add), "notes": notes},
                                      ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"kind": kind, "add_labels": sorted(add), "notes": notes}, ensure_ascii=False))


if __name__ == "__main__":
    main()
