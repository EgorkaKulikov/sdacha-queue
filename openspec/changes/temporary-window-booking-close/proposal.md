# temporary-window-booking-close — temporarily close bookings in a window, then reopen

> Status: proposal only, not implemented. The scenario comes from the homework assignment. The
> product questions in «Open questions» are unresolved; this change records them and the workflow
> gaps. It does not decide product behaviour and contains no spec delta or code.

## Scenario

A teacher opens the schedule, selects a specific window and temporarily closes booking for it,
giving a reason. The window itself is not cancelled. A student sees the window in the schedule but
cannot book its slots. The window has a distinct visual state «Booking closed» and shows the reason;
this state must differ from a cancelled window, a taken slot, and a booking block for other reasons.
After the window is reopened, the student can again book its available slots under the normal rules.

Out of scope: bulk closing of windows, notifications, approvals, moving bookings.

## Why / gap

- `docs/reglament/REG-QUEUE-2.md` §2.5 covers terminal window cancellation (bookings cancelled,
  reason "window cancelled"); §7.1 covers moving as cancellation + new booking. Neither covers a
  reversible, window-level closure of bookings with a reason and a reopen.
- `docs/product/owner-decisions.md` D-01–D-21 do not cover temporary closure or reopen.
- `openspec/specs/windows/spec.md` has only cancellation and booking availability; no temporary
  closure/reopen requirement.
- `api/openapi.yaml` has `Window.status` open/cancelled and slot `blockReason` codes including
  `WINDOW_CANCELLED`, but no distinct window-level booking-closed state/reason and no reopen operation.
- `design/state-map.md` uses "Booking closed" for a slot that is too early to book, and has no
  window-level booking-closed state; `design/DESIGN.md` describes `WindowHeader` open/cancelled only.
- `.skills/rule-change/SKILL.md` covers booking/cancellation/attendance rule changes, not a new
  window-level state/operation with reopen; it says to stop and ask the owner if the clause is
  missing, but the repo has no standard place for the pending questions.
- `tools/check_refs.py` scans `openspec/specs/*/spec.md`, not change deltas; a new change spec could
  add requirements/codes without a §/D-NN source. `tools/ai/context.py` and `tools/mcp/server.py`
  do not expose owner decisions/open questions to reviewers/agents.

## Open questions (owner decision pending)

These are not decisions. See also `docs/product/owner-decisions.md` → Open questions.

- OQ-1. What happens to active bookings already in the window when it is closed: keep them, cancel
  them, or hide them? If cancelled, with what reason, and does it count as a no-show?
- OQ-2. Who may reopen a closed window (teacher only, host, assistant), and is reopening manual or
  scheduled? What if slots have already started or the booking deadline has passed?
- OQ-3. How should the state be represented in the API/UI: a window-level flag/field with a reason,
  a new window status, or a slot-level block reason? Which code identifies it distinctly from
  `WINDOW_CANCELLED`, `SLOT_TAKEN` and other `blockReason` values?
- OQ-4. Who else must see the closed state and reason (host, teacher, assistant), and does the day
  schedule show it per window/slot?
- OQ-5. Does the closure affect bookings that are already active beyond blocking new bookings
  (submission, attendance, no-show)? If existing bookings remain, do normal attendance/no-show rules
  apply?

The scenario itself says the teacher closes, the student sees the state/reason and cannot book, and
reopen restores normal booking rules. It does not answer OQ-1..OQ-5.

## What would change after the owner decision

- A spec delta in `openspec/specs/windows/spec.md` (or a new capability) for the state, reason,
  reopen and distinctness, with the unresolved parts either decided or explicitly out of scope.
- A contract change only if the decision needs a new field/operation/code; generated code regenerated.
- Design/state map and, if needed, mockups for the distinct state and reopen.
- Backend/frontend implementation and scenario/e2e checks. Not in this proposal.