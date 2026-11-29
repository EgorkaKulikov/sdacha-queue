"""Сценарии openspec/specs/windows/spec.md — по одному тесту на сценарий."""

from conftest import ANNA, ASSIST, BORIS, TEACHER


def test_windows__create__owner_example(api):
    r = api.call(
        "POST",
        "/api/windows",
        TEACHER,
        json={
            "startsAt": "2026-12-03T12:00:00Z",
            "endsAt": "2026-12-03T15:00:00Z",
            "slotMinutes": 15,
            "hostId": ASSIST,
        },
    )
    assert r.status_code == 201
    w = r.json()
    assert len(w["slots"]) == 12
    assert all(s["taken"] is False for s in w["slots"])


def test_windows__create__assistant_cannot_open(api):
    r = api.call(
        "POST",
        "/api/windows",
        ASSIST,
        json={
            "startsAt": "2026-12-03T12:00:00Z",
            "endsAt": "2026-12-03T15:00:00Z",
            "slotMinutes": 15,
            "hostId": ASSIST,
        },
    )
    assert r.status_code == 403
    assert r.json()["code"] == "FORBIDDEN"


def test_windows__divisible__50_by_15(api):
    r = api.call(
        "POST",
        "/api/windows",
        TEACHER,
        json={
            "startsAt": "2026-12-03T12:00:00Z",
            "endsAt": "2026-12-03T12:50:00Z",
            "slotMinutes": 15,
            "hostId": ASSIST,
        },
    )
    assert r.status_code == 422
    assert r.json()["code"] == "WINDOW_NOT_DIVISIBLE"


def test_windows__cancel__three_bookings(api):
    w = api.window("2026-12-04T12:00:00Z", "2026-12-04T13:00:00Z")
    ids = [
        api.book(u, s["id"]).json()["id"]
        for u, s in zip(["u-st-1", "u-st-2", "u-st-3"], w["slots"], strict=False)
    ]
    before = [api.no_shows(u) for u in ("u-st-1", "u-st-2", "u-st-3")]
    r = api.call("POST", f"/api/windows/{w['id']}/cancel", TEACHER, json={"reason": "Преподаватель болен"})
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    for u in ("u-st-1", "u-st-2", "u-st-3"):
        mine = {b["id"]: b for b in api.call("GET", "/api/bookings/my", u).json()}
        for bid in ids:
            if bid in mine:
                assert mine[bid]["status"] == "cancelled"
                assert mine[bid]["cancelReason"] == "окно отменено"
    assert [api.no_shows(u) for u in ("u-st-1", "u-st-2", "u-st-3")] == before


def test_windows__cancel__booking_into_cancelled_window(api):
    w = api.window("2026-12-04T12:00:00Z", "2026-12-04T13:00:00Z")
    api.call("POST", f"/api/windows/{w['id']}/cancel", TEACHER, json={"reason": "перенос пары"})
    r = api.book(ANNA, w["slots"][0]["id"])
    assert r.status_code == 409
    assert r.json()["code"] == "WINDOW_CANCELLED"
    assert api.call("GET", "/api/bookings/my", ANNA).json() == []


def test_windows__visibility__foreign_taken_slot(api):
    w = api.window("2026-12-04T12:00:00Z", "2026-12-04T13:00:00Z")
    api.book(BORIS, w["slots"][0]["id"])
    seen = api.call("GET", "/api/windows?from=2026-12-04&to=2026-12-04", ANNA).json()[0]["slots"][0]
    assert seen["taken"] is True
    assert seen["mine"] is False
    assert seen.get("bookingId") is None


def test_windows__day__assistant_sees_only_own(api):
    own = api.window("2026-12-04T09:00:00Z", "2026-12-04T09:30:00Z", host=ASSIST)
    api.window("2026-12-04T10:00:00Z", "2026-12-04T10:30:00Z", host=TEACHER)
    r = api.call("GET", "/api/schedule/day?date=2026-12-04", ASSIST)
    assert r.status_code == 200
    assert {e["windowId"] for e in r.json()["entries"]} == {own["id"]}


def test_windows__day__student_forbidden(api):
    r = api.call("GET", "/api/schedule/day?date=2026-12-04", ANNA)
    assert r.status_code == 403
