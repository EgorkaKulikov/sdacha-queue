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
- If the clause is not in the reglament — stop and ask the owner. Interpreting the rule yourself is
  not allowed. Read the relevant approved owner decisions, pending changes and the state map as part
  of the readiness gate in `docs/process/WORKFLOW.md`. A pending question or proposal is not a D-NN.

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
6. If a visible window or slot state changes, agree on the `design/state-map.md` rows, API fields,
   precedence, actions and errors before touching `frontend/src/view.ts`. Check the student and
   teacher schedule surfaces; do not use a generic `bookable = false` as a window status.
7. For a state transition, plan tests of both GET flags and direct POST, roles, existing bookings,
   reopening under ordinary eligibility, stale selection and concurrent requests. Use the server's
   shared rule and transaction; document the approved ordering of simultaneous operations. Keep
   existing cancellation behaviour and other restrictions covered by regression tests.

## Never

- Edit a test expectation to get a green run.
- Change the reglament to fit the code.
- Interpret a disputable rule yourself: stop and ask the owner.
- Hand-edit generated files.
- Say «done» until every command in `checks` has passed.
