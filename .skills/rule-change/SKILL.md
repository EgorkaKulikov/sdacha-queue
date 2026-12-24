---
name: rule-change
description: How to change a booking or cancellation rule in Sdacha Queue — from a REG-QUEUE-2 clause to code, contract and tests.
triggers:
  - the task changes a booking, cancellation or attendance rule
  - a threshold, refusal code or check order changes in backend/app/rules.py
  - a change to api/openapi.yaml that follows from a reglament clause
checks:
  - python3 tools/check_refs.py
  - npx -y @fission-ai/openspec@2.2.0 validate --all --strict
  - npx -y @redocly/cli@2.85.0 lint api/openapi.yaml
  - cd backend && uv run pytest -q
  - docker run --rm -v "$PWD:/w" -w /w tufin/oasdiff breaking base-openapi.yaml api/openapi.yaml --fail-on ERR
---

# Skill: change a booking rule

## Input

- A clause of the reglament edition in force (`docs/reglament/REG-QUEUE-2.md`, §N.M) or an owner
  decision D-NN from `docs/product/owner-decisions.md`.
- The change spec in `openspec/changes/<id>/`: proposal, spec delta, tasks.
- If the active rule and approved decisions conflict or leave a material case open, record the
  question in the issue and stop the affected work. Only the owner can settle it. A pending
  OpenSpec proposal is not approval.

## Before changing booking for a whole window

1. Read `spec://windows` and `spec://booking` together. Cross-check `task_context` against the full
   active text (§2, §3, §4, §6) and `docs/product/owner-decisions.md` directly. The tool can miss
   clauses in a range and does not fetch decisions. Distinguish publication, cancellation and a
   temporary restriction. Under §2.5 cancellation ends active bookings and cannot justify a pause.
2. In the issue, separate given behaviour from questions for the owner. Check who can change which
   window, teacher-assisted booking, existing bookings and cancellation rights, valid transitions,
   reason visibility and which refusal wins when restrictions overlap. Require a source for each
   answer before writing the affected requirements.
3. In the change tasks, pair each `windows` read scenario with a `booking` write scenario. Review
   both screens against [the window checklist](../../design/state-map.md#window-review) before
   fixing the API shape. Trace the reason from input through storage to a fresh read.
4. After contract review, show failing tests first. At fixed server time and with no assignment
   conflict, check GET flags and direct POST against the approved outcomes independently. Also
   select a slot, close booking, then submit the stale selection. Verify refusal, no new booking
   and a refreshed UI. Attach the test names and both screen states to the PR for human review.

## Change

- `backend/app/rules.py` — pure rule functions, no database and no clock;
- `backend/tests/test_boundaries.py` — threshold boundaries;
- `api/openapi.yaml` — response shape, refusal code, contract version;
- `frontend/src/view.ts` — a state row per `design/state-map.md`.

## Do not change

- `backend/app/generated/models.py` and `frontend/src/api/schema.d.ts` — generated from the
  contract: `sh backend/scripts/gen.sh` and `npm run gen` in `frontend/`.
- `docs/reglament/**` — the owner changes the reglament.
- Expectations of already written tests.

## Steps

1. Take the reglament edition in force by metadata (`status: active`, `effective_from`), not by the
   highest number: `REG-QUEUE-3` is a draft.
2. Write a given → when → then scenario into the OpenSpec change and cite the reglament clause or
   the D-NN.
3. A new refusal code appeared — add it to the contract's `ErrorCode` with the clause it rests on.
   Order of edits: spec → contract → code.
4. Fix the rule in `backend/app/rules.py`. One function decides, and both the POST and the
   availability flags call it (see `booking_block`), so the flag in GET and the POST response never
   disagree at the same moment.
5. Put the threshold boundary in `backend/tests/test_boundaries.py`: three cases — a second before
   the threshold, exactly at it, a second after. Example: `LEAD_CASES = [(7201, 201), (7200, 201),
   (7199, 409)]`.
6. If the visible slot state changes, fix the state row in `frontend/src/view.ts` per
   `design/state-map.md`.

## Never

- Edit a test expectation to get a green run.
- Change the reglament to fit the code.
- Interpret a disputable rule yourself: stop and ask the owner.
- Hand-edit generated files.
- Say «done» until every command in `checks` has passed.
