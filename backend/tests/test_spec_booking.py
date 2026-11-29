"""Сценарии openspec/specs/booking/spec.md — по одному тесту на сценарий.

Время в сценариях спецификации: серверное 12:00:00Z, слот 14:00:00Z и т. п.
"""

from conftest import ANNA, ASSIST, ASSIST2, BORIS, TEACHER

THU = ("2026-12-03T14:00:00Z", "2026-12-03T15:00:00Z")
FRI = ("2026-12-04T14:00:00Z", "2026-12-04T15:00:00Z")


def _thu_fri(api):
    return api.window(*THU), api.window(*FRI)


def test_booking__one_assignment__teacher_cannot_bypass(api):
    thu, fri = _thu_fri(api)
    assert api.book(ANNA, thu["slots"][0]["id"], "hw-3").status_code == 201
    r = api.book(TEACHER, fri["slots"][0]["id"], "hw-3", student=ANNA)
    assert r.status_code == 409
    assert r.json()["code"] == "ASSIGNMENT_ALREADY_BOOKED"


def test_booking__one_assignment__slot_already_started(api):
    thu, fri = _thu_fri(api)
    assert api.book(ANNA, thu["slots"][0]["id"], "hw-3").status_code == 201
    api.at("2026-12-03T14:05:00Z")
    assert api.book(ANNA, fri["slots"][0]["id"], "hw-3").status_code == 201


def test_booking__one_assignment__second_booking(api):
    thu, fri = _thu_fri(api)
    assert api.book(ANNA, thu["slots"][0]["id"], "hw-3").status_code == 201
    r = api.book(ANNA, fri["slots"][0]["id"], "hw-3")
    assert r.status_code == 409
    assert r.json()["code"] == "ASSIGNMENT_ALREADY_BOOKED"
    assert len(api.call("GET", "/api/bookings/my", ANNA).json()) == 1


def test_booking__one_assignment__after_cancel(api):
    thu, fri = _thu_fri(api)
    b = api.book(ANNA, thu["slots"][0]["id"], "hw-3").json()
    assert api.cancel(ANNA, b["id"]).status_code == 200
    assert api.book(ANNA, fri["slots"][0]["id"], "hw-3").status_code == 201


def test_booking__one_assignment__other_assignment_same_window(api):
    thu = api.window(*THU)
    assert api.book(ANNA, thu["slots"][0]["id"], "hw-3").status_code == 201
    assert api.book(ANNA, thu["slots"][1]["id"], "lab-2").status_code == 201


def test_booking__lead_time__exactly_on_boundary(api):
    thu = api.window(*THU)
    api.at("2026-12-03T12:00:00Z")
    assert api.book(ANNA, api.slot_at(thu, "2026-12-03T14:00:00Z")).status_code == 201


def test_booking__lead_time__one_second_late(api):
    thu = api.window(*THU)
    api.at("2026-12-03T12:00:01Z")
    r = api.book(ANNA, api.slot_at(thu, "2026-12-03T14:00:00Z"))
    assert r.status_code == 409
    assert r.json()["code"] == "TOO_LATE"


def _two_no_shows(api, student=ANNA):
    past = api.window("2026-12-02T09:00:00Z", "2026-12-02T09:30:00Z", host=ASSIST)
    for i, assignment in enumerate(("hw-1", "hw-2")):
        b = api.book(TEACHER, past["slots"][i]["id"], assignment, student=student).json()
        assert api.attend(ASSIST, b["id"], "no_show").status_code == 200
    assert api.no_shows(student) == 2


def test_booking__no_shows__second_no_show_closes(api):
    _two_no_shows(api)
    w = api.window(*FRI)
    r = api.book(ANNA, w["slots"][0]["id"])
    assert r.status_code == 403
    assert r.json()["code"] == "NO_SHOW_LIMIT"


def test_booking__no_shows__teacher_books(api):
    _two_no_shows(api)
    w = api.window("2026-12-03T15:00:00Z", "2026-12-03T16:00:00Z")
    api.at("2026-12-03T12:00:00Z")  # свободный слот через 3 часа, как в сценарии
    assert api.book(TEACHER, w["slots"][0]["id"], "hw-3", student=ANNA).status_code == 201


def test_booking__cancel__exactly_two_hours(api):
    thu = api.window(*THU)
    b = api.book(ANNA, api.slot_at(thu, "2026-12-03T14:00:00Z")).json()
    api.at("2026-12-03T12:00:00Z")
    r = api.cancel(ANNA, b["id"])
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    slot = api.call("GET", "/api/windows?from=2026-12-03&to=2026-12-03", BORIS).json()[0]["slots"][0]
    assert slot["taken"] is False


def test_booking__cancel__one_fifty_nine_fifty_nine(api):
    thu = api.window(*THU)
    b = api.book(ANNA, api.slot_at(thu, "2026-12-03T14:00:00Z")).json()
    api.at("2026-12-03T12:00:01Z")
    r = api.cancel(ANNA, b["id"])
    assert r.status_code == 409 and r.json()["code"] == "TOO_LATE"
    assert api.call("GET", "/api/bookings/my", ANNA).json()[0]["status"] == "active"


def test_booking__staff_cancel__no_reason(api):
    thu = api.window(*THU, host=ASSIST)
    b = api.book(ANNA, thu["slots"][0]["id"]).json()
    r = api.cancel(ASSIST, b["id"])
    assert r.status_code == 422 and r.json()["code"] == "REASON_REQUIRED"


def test_booking__staff_cancel__foreign_window(api):
    thu = api.window(*THU, host=ASSIST)
    b = api.book(ANNA, thu["slots"][0]["id"]).json()
    r = api.cancel(ASSIST2, b["id"], "не моё окно")
    assert r.status_code == 403 and r.json()["code"] == "FORBIDDEN"


def test_booking__staff_cancel__repeated(api):
    thu = api.window(*THU, host=ASSIST)
    b = api.book(ANNA, thu["slots"][0]["id"]).json()
    assert api.cancel(ASSIST, b["id"], "студент заболел").status_code == 200
    for user, reason in ((ANNA, None), (ASSIST, "ещё раз")):
        r = api.cancel(user, b["id"], reason)
        assert r.status_code == 409 and r.json()["code"] == "BOOKING_NOT_ACTIVE"
    assert api.call("GET", "/api/bookings/my", ANNA).json()[0]["cancelReason"] == "студент заболел"


def test_booking__staff_cancel__any_time_not_no_show(api):
    """§4.3: принимающий отменяет и после порога; неявкой это не считается."""
    thu = api.window(*THU, host=ASSIST)
    b = api.book(ANNA, thu["slots"][0]["id"]).json()
    api.at("2026-12-03T13:59:00Z")
    assert api.cancel(ASSIST, b["id"], "перенос").status_code == 200
    assert api.no_shows(ANNA) == 0
