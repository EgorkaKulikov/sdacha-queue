## What

<!-- In one or two sentences: what this PR changes for a user or for the team. -->

## Why

<!-- Where the task comes from: an issue, a review or design finding, a reglament clause (§N.M), an owner decision (D-NN). -->

## Owner decision / unresolved questions

- Owner decision (D-NN): <!-- ... or none -->
- Unresolved / owner decision pending: <!-- question → what is NOT decided; cite the assignment or docs/product/owner-decisions.md -->
- If this is a homework/assignment scenario: cite the assignment and its acceptance criteria; do not guess a product decision.

Rules: if a substantial product question is not answered by REG-QUEUE-2 or an existing D-NN, record it
here as `UNRESOLVED: ...`; do not implement it until the owner decides or the scope explicitly
excludes it.

## Spec change

- OpenSpec change: `openspec/changes/<id>/` (or «behaviour does not change»)
- Contract `api/openapi.yaml`: <!-- fields, codes, version; «unchanged» -->
- Generated code regenerated: <!-- backend/scripts/gen.sh, the frontend client -->

## How it was verified

- [ ] `python3 tools/check_refs.py`
- [ ] `npx -y @fission-ai/openspec@2.2.0 validate --all --strict`
- [ ] `npx -y @redocly/cli@2.85.0 lint api/openapi.yaml`
- [ ] `cd backend && uv run pytest -q` — <!-- the test count; which ones are new; was there a red run before the implementation -->
- [ ] A mutation or a manual boundary check: <!-- what was broken and what went red -->

## Not done / risks

<!-- What is left for the next PR, what touches other parts (frontend, documentation). -->

<!-- Rules: AGENTS.md. One PR — one change; a defect fix and a new feature go in separate PRs. -->
