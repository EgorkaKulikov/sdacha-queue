---
name: rule-change
description: How to change a booking, cancellation, attendance or window-lifecycle rule in Sdacha Queue — from a REG-QUEUE-2 clause or D-NN to code, contract and tests.
triggers:
  - the task changes a booking, cancellation, attendance or window-lifecycle rule
  - temporary close or reopen of registration on a window
  - a new Window.status value or window-level reason field
  - a threshold, refusal code or check order changes in backend/app/rules.py
  - a change to api/openapi.yaml that follows from a reglament clause
checks:
  - python3 tools/check_refs.py
  - npx -y @fission-ai/openspec@2.2.0 validate --all --strict
  - npx -y @redocly/cli@2.85.0 lint api/openapi.yaml
  - cd backend && uv run pytest -q
  - docker run --rm -v "$PWD:/w" -w /w tufin/oasdiff breaking base-openapi.yaml api/openapi.yaml --fail-on ERR
---

# Skill: change a booking or window-lifecycle rule

## Input

- A clause of the reglament edition in force (`docs/reglament/REG-QUEUE-2.md`, §N.M) or an owner
  decision D-NN from `docs/product/owner-decisions.md`.
- The change spec in `openspec/changes/<id>/`: proposal, spec delta, tasks.
- If the clause is not in the reglament and there is no D-NN (see also «Open questions» in
  owner-decisions) — stop and ask the owner. Interpreting the rule yourself is not allowed.
  Temporary close of registration on a window is Q-01 until decided.

## Change

- `backend/app/rules.py` — pure rule functions, no database and no clock;
- `backend/tests/test_boundaries.py` — threshold boundaries;
- `api/openapi.yaml` — response shape, refusal code, contract version;
- `frontend/src/view.ts` — a state row per `design/state-map.md`;
- for a new visible window state: a row in `design/state-map.md` and a distinct component variant
  (do not overload `WindowHeader.cancelled` or `SlotChip.closed`).

## Do not change

- `backend/app/generated/models.py` and `frontend/src/api/schema.d.ts` — generated from the
  contract: `sh backend/scripts/gen.sh` and `npm run gen` in `frontend/`.
- `docs/reglament/**` — the owner changes the reglament.
- Expectations of already written tests.

## Steps

1. Take the reglament edition in force by metadata (`status: active`, `effective_from`), not by the
   highest number: `REG-QUEUE-3` is a draft.
2. Write a given → when → then scenario into the OpenSpec change and cite the reglament clause or
   the D-NN. If neither exists, list open questions in the proposal and stop.
3. A new refusal code appeared — add it to the contract's `ErrorCode` with the clause or D-NN it
   rests on. Order of edits: spec → contract → code.
4. Fix the rule in `backend/app/rules.py`. One function decides, and both the POST and the
   availability flags call it (see `booking_block`), so the flag in GET and the POST response never
   disagree at the same moment. Window-level blocks (cancelled, registration closed when decided)
   must feed the same path as slot-level blocks.
5. Put the threshold boundary in `backend/tests/test_boundaries.py`: three cases — a second before
   the threshold, exactly at it, a second after. Example: `LEAD_CASES = [(7201, 201), (7200, 201),
   (7199, 409)]`.
6. If the visible slot or window state changes, fix the state row in `frontend/src/view.ts` per
   `design/state-map.md`. Window-level “registration closed” must not reuse the slot label
   “Booking closed” (§3.4).

## Never

- Edit a test expectation to get a green run.
- Change the reglament to fit the code.
- Interpret a disputable rule yourself: stop and ask the owner.
- Hand-edit generated files.
- Represent a temporary registration close as `Window.status = cancelled` or as slot-only
  `bookable = false` without a product decision that says so.
- Say «done» until every command in `checks` has passed.