"""Сценарии openspec/specs/attendance/spec.md — по одному тесту на сценарий."""

from conftest import ANNA, ASSIST, TEACHER


def _booking(api, host=ASSIST):
    w = api.window("2026-12-03T14:00:00Z", "2026-12-03T15:00:00Z", host=host)
    return api.book(ANNA, w["slots"][0]["id"]).json()


def _set_no_shows(api, n):
    past = api.window("2026-12-02T09:00:00Z", "2026-12-02T10:00:00Z", host=ASSIST)
    for i in range(n):
        b = api.book(TEACHER, past["slots"][i]["id"], f"hw-{i + 1}", student=ANNA).json()
        api.attend(ASSIST, b["id"], "no_show")
    assert api.no_shows(ANNA) == n


def test_attendance__after_start__before_start(api):
    b = _booking(api)
    api.at("2026-12-03T13:59:59Z")
    r = api.attend(ASSIST, b["id"], "attended")
    assert r.status_code == 409 and r.json()["code"] == "SLOT_NOT_STARTED"


def test_attendance__after_start__no_show(api):
    _set_no_shows(api, 1)
    b = _booking(api)
    api.at("2026-12-03T14:05:00Z")
    r = api.attend(ASSIST, b["id"], "no_show")
    assert r.status_code == 200
    assert api.no_shows(ANNA) == 2
    w = api.window("2026-12-05T10:00:00Z", "2026-12-05T11:00:00Z")
    assert api.book(ANNA, w["slots"][0]["id"], "lab-1").json()["code"] == "NO_SHOW_LIMIT"


def test_attendance__correction__assistant_cannot(api):
    b = _booking(api)
    api.at("2026-12-03T14:05:00Z")
    api.attend(ASSIST, b["id"], "no_show")
    r = api.attend(ASSIST, b["id"], "attended")
    assert r.status_code == 409 and r.json()["code"] == "ATTENDANCE_ALREADY_SET"


def test_attendance__correction__teacher_can(api):
    _set_no_shows(api, 1)
    b = _booking(api)
    api.at("2026-12-03T14:05:00Z")
    api.attend(ASSIST, b["id"], "no_show")
    assert api.no_shows(ANNA) == 2
    r = api.attend(TEACHER, b["id"], "attended")
    assert r.status_code == 200
    assert api.no_shows(ANNA) == 1


def test_attendance__cancelled__not_counted(api):
    b = _booking(api)
    api.cancel(ASSIST, b["id"], "перенос")
    api.at("2026-12-03T14:05:00Z")
    r = api.attend(ASSIST, b["id"], "no_show")
    assert r.status_code == 409 and r.json()["code"] == "BOOKING_NOT_ACTIVE"


def test_attendance__reset__counter(api):
    _set_no_shows(api, 2)
    r = api.call("POST", f"/api/students/{ANNA}/no-shows/reset", TEACHER)
    assert r.status_code == 200 and r.json()["noShowCount"] == 0
    w = api.window("2026-12-05T10:00:00Z", "2026-12-05T11:00:00Z")
    assert api.book(ANNA, w["slots"][0]["id"], "lab-1").status_code == 201
