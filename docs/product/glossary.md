# Glossary

One concept — one word. The code and the API use the identifier given in parentheses.

- **Window** (`window`) — the interval in which a host accepts submissions (for example,
  Thu 15:00–18:00). Created by a teacher. Not "session", not "shift", not "appointment block".
- **Slot** (`slot`) — a fixed-length part of a window (15 minutes by default) for one student. Not
  "cell", not "row".
- **Booking** (`booking`) — a student, a slot and an assignment. Statuses: `active`, `cancelled`. Not
  "reservation", not "request".
- **Active booking** (`status=active`) — a booking that has not been cancelled. A past slot with an
  active booking is still a booking with status `active`; "past" is a matter of time.
- **Assignment** (`assignment`) — a homework or lab of the course submitted in a slot. Not "task",
  not "work".
- **Host** (`host`) — the teacher or assistant assigned to the window. Not "examiner".
- **Teacher** (`role=teacher`) — the course owner; opens windows and sees everything.
- **Assistant** (`role=assistant`) — hosts in their own windows. Not "TA", not "helper".
- **Student** (`role=student`) — books a slot.
- **Attendance** (`attendance`) — the mark made after the slot starts: `attended` or `no_show`, `null`
  before it is set. Not "presence".
- **No-show** (`no_show`) — a booking marked as not attended. A cancelled booking is never a no-show.
  Not "skip".
- **No-show counter** (`noShowCount`) — the number of no-shows a student has in the course; at ≥ 2,
  self-booking is closed.
- **Day schedule** (`schedule/day`) — the slots and bookings of the day for a host. Not "journal",
  not "timetable".
- **Cancel a window** (`Window.status = cancelled`) — the teacher's action of §2.5: the whole window is
  cancelled and all its active bookings get the reason "window cancelled". The window stops existing
  as an offer. Not "close booking", not "hide the window".
- **Booking closed** (slot caption, §3.4) — a *slot* that is free but cannot be self-booked because
  less than 2 hours remain before it starts. It is a slot-level state, not a window-level one. Not
  "window closed", not "cancelled".
- **Close/reopen booking on a window** — a window-level state in which the window is still shown but
  its slots cannot be booked, with a reason; after reopening the usual rules apply again. **Not in
  REG-QUEUE-2**: no clause describes it, and it is not `Window.status = cancelled` (§2.5) nor the slot
  caption "Booking closed" (§3.4). Tracked as an open question in
  [owner-decisions.md](owner-decisions.md). Do not use the words "close the booking" for cancelling a
  window, and do not reuse the `cancelled` status for it.
- **Booking and cancellation threshold** — at least 2 hours before the slot starts, boundary inclusive
  (REG-QUEUE-2 §3.4, §4.1). Not "2 hours before" without "at least".
- **Moment of the check** (`now`) — the server time in UTC at the moment a request is handled; the
  client clock is not used.
- **Reglament edition** (`REG-QUEUE-N`) — a version of the document with `status` and
  `effective_from` metadata; the edition in force at the moment of the check applies. Not "latest
  version".
