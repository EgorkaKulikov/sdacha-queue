# Owner decisions

The product owner's answers to the analyst's questions (interview of 30.11.2026). These are
**decisions, not laws of nature**: any of them can be revisited, but that changes the reglament
(`docs/reglament/`), the specs (`openspec/specs/`) and the contract (`api/openapi.yaml`). The
reglament is the norm for booking and cancellation; this file explains why the reglament is the way
it is.

In the course case the owner's answers were written by an agent acting as the owner and approved by
the course author.

- **D-01. When do self-booking and self-cancellation close?** You can book and cancel if there are
  **at least 2 hours** before the slot starts. Exactly two hours — allowed. Later — only through a
  teacher or an assistant. Why: the student needs time to prepare and a freed slot should go to
  someone else. The boundary is inclusive so that the rule reads as "at least 2 hours".
- **D-02. How many no-shows before self-booking is closed?** Two or more no-shows in the course —
  self-booking is closed. A teacher can still book such a student. A no-show after the closing time
  does not close anything beyond what is already closed.
- **D-03. What happens to the no-show counter after a reset?** After a teacher resets the counter the
  student can book themselves again. A repeated no-show starts the counter from one.
- **D-04. Can a student hold two bookings in one window?** Yes, if they are for different assignments
  — for example, HW-3 and Lab 2. One assignment — one active booking.
- **D-05. What takes priority: a new booking or a cancellation?** No conflict: a slot can hold one
  active booking. A student cannot book a slot they already hold; they cancel and book another.
- **D-06. Slot length?** 15 minutes by default; the teacher can set another length when creating the
  window, as long as it divides the window length evenly.
- **D-07. Can an assistant open a window?** No, only a teacher. An assistant hosts in a window opened
  by a teacher.
- **D-08. Does a teacher see other people's windows?** Yes, all of them and their day schedules. An
  assistant sees only the windows where they are the host.
- **D-09. Can a student see who booked a slot?** No. They see only that the slot is taken and their
  own bookings. Administrators see names.
- **D-10. Does a student see a cancelled window?** Yes, marked "Window cancelled": the record of the
  cancellation stays — the student knows why the slot disappeared.
- **D-11. Can a teacher cancel someone else's window?** Yes, any window: the teacher answers for the
  schedule.
- **D-12. How does a student sign in?** For the prototype, choosing from a list of users. Real
  authorisation — a later release.
- **D-13. Is there a waiting list?** No, out of MVP scope. Want a slot that is taken — watch for a
  free one after a cancellation.
- **D-14. Is there an appointment for retaking?** No, a retake goes through the same record: an
  assignment, a window and a slot opened at the regular hours.
- **D-15. What if a student booked a slot and simply does not come?** After the slot starts, the host
  marks "No-show". The counter grows; at two no-shows self-booking is closed.
- **D-16. Can a teacher come without a window?** No. Any appointment goes through a window opened in
  advance: the windows are the schedule that students see.
- **D-17. Is there an automatic reminder?** No, a later release. A reminder without a notification
  channel would mislead the student.
- **D-18. Is there two-factor authentication?** No, not needed for the prototype (see D-12).
- **D-19. Does a slot count as past only when attendance is marked?** No — the slot is past from its
  start time (`startsAt`): after that the «one assignment — one active booking» rule no longer
  blocks a new booking.
- **D-20. Can an assistant cancel a booking after marking a no-show?** No. A booking whose attendance
  is marked is not cancelled by anyone (§5.2): otherwise an assistant would correct their own mark by
  cancelling, which only a teacher may do (§5.3).
- **D-21. Can a teacher book a student onto a slot that has already started?** No. A past slot
  (`startsAt ≤ serverNow`) is not booked by anyone, a teacher included: `409 TOO_LATE`. A slot that
  has not started is booked by a teacher at any lead time — the 2-hour threshold (§3.4) applies to
  self-booking only.

## Pending owner questions — temporary booking closure (homework)

These questions are **not approved D-NN decisions** and must not be used as normative references.
The homework establishes the following scope: a teacher closes/reopens booking for one window,
provides a reason on closure, the student sees the window and reason but cannot self-book during
closure; reopening restores normal eligibility, not unconditional booking. The window is not
cancelled. Bulk changes, notifications, approvals and moving bookings are out of scope.

The current active reglament §2.4–2.5 and decisions D-02, D-07, D-08, D-10, D-11, D-21 do not
settle the following. Record answers in approved decisions and, where required, an approved
reglament change before writing normative spec deltas.

- **Q1 (blocker):** What happens to bookings already present when booking closes? Can students
  cancel them and hosts mark attendance under the existing rules, including after closure?
  Never assume cancellation just because `cancelWindow` currently cancels bookings.
- **Q2 (blocker):** Can a teacher still book a student during closure? Does the teacher-only
  control apply across all windows, including windows hosted by another person? What about assistants?
- **Q3 (blocker):** Can already started or cancelled windows be closed/reopened? For repeated
  close/reopen requests, should the server reject or accept them without a change?
- **Q4 (blocker):** Which booking refusal wins when closure overlaps with taken, no-show-limit,
  too-late or other restrictions? The window indicator must be observable independently of slot
  refusal precedence. How should in-flight booking and closure requests be ordered?
- **Q5 (blocker):** Which reason validation, size limit, replacement/retention after reopening and
  visibility rules apply? The student must see the reason while closed. Do not equate this reason
  with the separate unresolved cancellation-reason proposal.

All five questions remain open at the audit stage. No answer is inferred from this section.
