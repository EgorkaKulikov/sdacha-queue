---
name: rule-change
description: How to change a booking or cancellation rule in Sdacha Queue — from a REG-QUEUE-2 clause to code, contract and tests.
triggers:
  - the task changes a booking, cancellation or attendance rule
  - the task changes whether booking on a window is open
  - the task adds or changes a visible window or slot state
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
- The product scope and existing open questions in `docs/product/PRD.md`.
- If no applicable active clause or approved D-NN answers the behaviour, stop before drafting the
  spec and ask the owner. A related rule is not authority: in particular, a temporary booking pause
  is not a window cancellation. Do not infer the missing rule from an issue or an AI suggestion.
- The change spec in `openspec/changes/<id>/`: proposal, spec delta, tasks.
- If the clause is not in the reglament — stop and ask the owner. Interpreting the rule yourself is
  not allowed.

## Before writing the spec

Compare the issue with the active reglament, approved owner decisions, PRD, existing OpenSpec and
`design/state-map.md`. If the feature adds a window-level booking state, surface these questions to the
owner when the issue does not answer them:

- Who may close and reopen booking, and does the restriction apply to teacher bookings as well as student self-booking?
- What happens to existing bookings, cancellation rights and attendance while booking is closed?
- Is the reason mandatory, how is it stored, and which users can see it?
- Which transitions are allowed, including close/reopen, cancellation and repeated requests?
- When closure overlaps with a taken slot, an existing booking, `TOO_LATE` or `NO_SHOW_LIMIT`, what state and
  refusal should the student observe?

Do not add an OpenSpec scenario, API field/error code or design state for an unresolved answer. The owner
must record an approved D-NN or amend the active reglament first.

## Change

- `backend/app/rules.py` — pure rule functions, no database and no clock;
- `backend/tests/test_boundaries.py` — threshold boundaries;
- `api/openapi.yaml` — response shape, refusal code, contract version;
- `frontend/src/view.ts` — a state row per `design/state-map.md`.
- `design/state-map.md` — a new row when a new API state becomes visible. Do not reuse
  `Window.status = cancelled` or the slot variant `closed` / “Booking closed” for a different
  meaning.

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
- Treat “close booking” as “cancel window”, or reuse the slot caption “Booking closed” for a
  window-level state.
