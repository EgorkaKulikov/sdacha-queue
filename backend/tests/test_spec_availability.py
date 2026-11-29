"""Изменение openspec/changes/archive/2026-11-30-add-availability-flags: признаки доступности в ответах.

Сценарии — по одному тесту (имя = спецификация__требование__сценарий). Ожидания записаны числами
регламента (7200 секунд, §3.4, §4.1), а не вызовом app.rules: тест не считает ответ той же функцией,
которую проверяет. Последние тесты — согласованность: флаг GET совпадает с исходом POST
в тот же момент серверного времени.
"""

from datetime import UTC, datetime, timedelta

import pytest
from conftest import ANNA, ASSIST, BORIS, TEACHER

THU = ("2026-12-03T14:00:00Z", "2026-12-03T15:00:00Z")
SLOT = "2026-12-03T14:00:00Z"
SLOT_T = datetime(2026, 12, 3, 14, 0, 0, tzinfo=UTC)


def _slot(api, user: str, slot_id: str) -> tuple[dict, str]:
    r = api.call("GET", "/api/windows?from=2026-12-01&to=2026-12-10", user)
    assert r.status_code == 200, r.text
    for w in r.json():
        for s in w["slots"]:
            if s["id"] == slot_id:
                return s, r.headers.get("X-Server-Time", "")
    raise AssertionError(f"нет слота {slot_id}")


def _my(api, user: str, booking_id: str) -> dict:
    r = api.call("GET", "/api/bookings/my", user)
    assert r.status_code == 200, r.text
    return next(b for b in r.json() if b["id"] == booking_id)


# ---- windows: Доступность слота для записи ---------------------------------------------------


def test_windows__availability__exactly_on_boundary(api):
    w = api.window(*THU)
    sid = api.slot_at(w, SLOT)
    api.at("2026-12-03T12:00:00Z")
    s, server_time = _slot(api, ANNA, sid)
    assert (s["bookable"], s["blockReason"]) == (True, None)
    assert server_time == "2026-12-03T12:00:00Z"


def test_windows__availability__one_second_late(api):
    w = api.window(*THU)
    sid = api.slot_at(w, SLOT)
    api.at("2026-12-03T12:00:01Z")
    s, _ = _slot(api, ANNA, sid)
    assert (s["bookable"], s["blockReason"]) == (False, "TOO_LATE")


def test_windows__availability__taken_slot(api):
    w = api.window(*THU)
    sid = api.slot_at(w, SLOT)
    assert api.book(BORIS, sid).status_code == 201
    s, _ = _slot(api, ANNA, sid)
    assert (s["bookable"], s["blockReason"]) == (False, "SLOT_TAKEN")


def test_windows__availability__two_no_shows(api):
    past = api.window("2026-12-02T09:00:00Z", "2026-12-02T09:30:00Z", host=ASSIST)
    for i, assignment in enumerate(("hw-1", "hw-2")):
        b = api.book(TEACHER, past["slots"][i]["id"], assignment, student=ANNA).json()
        assert api.attend(ASSIST, b["id"], "no_show").status_code == 200
    w = api.window(*THU)
    for sid in (api.slot_at(w, SLOT), w["slots"][1]["id"]):
        s, _ = _slot(api, ANNA, sid)
        assert (s["bookable"], s["blockReason"]) == (False, "NO_SHOW_LIMIT")


def test_windows__availability__cancelled_window(api):
    w = api.window(*THU)
    r = api.call("POST", f"/api/windows/{w['id']}/cancel", TEACHER, json={})
    assert r.status_code == 200, r.text
    s, _ = _slot(api, ANNA, api.slot_at(w, SLOT))
    assert (s["bookable"], s["blockReason"]) == (False, "WINDOW_CANCELLED")


def test_windows__availability__teacher_after_threshold(api):
    w = api.window(*THU)
    sid = api.slot_at(w, SLOT)
    api.at("2026-12-03T12:00:01Z")
    s, _ = _slot(api, TEACHER, sid)
    assert (s["bookable"], s["blockReason"]) == (True, None)


# ---- booking: Признак возможности отмены -----------------------------------------------------


def test_booking__cancellable__exactly_two_hours(api):
    b = api.book(ANNA, api.slot_at(api.window(*THU), SLOT)).json()
    api.at("2026-12-03T12:00:00Z")
    got = _my(api, ANNA, b["id"])
    assert (got["cancellable"], got["cancelBlockReason"]) == (True, None)


def test_booking__cancellable__one_fifty_nine_fifty_nine(api):
    b = api.book(ANNA, api.slot_at(api.window(*THU), SLOT)).json()
    api.at("2026-12-03T12:00:01Z")
    got = _my(api, ANNA, b["id"])
    assert (got["cancellable"], got["cancelBlockReason"]) == (False, "TOO_LATE")


def test_booking__cancellable__host_after_threshold(api):
    b = api.book(ANNA, api.slot_at(api.window(*THU), SLOT)).json()
    api.at("2026-12-03T13:30:00Z")
    r = api.call("GET", "/api/schedule/day?date=2026-12-03", ASSIST)
    assert r.status_code == 200, r.text
    entry = next(e for e in r.json()["entries"] if e["booking"] and e["booking"]["id"] == b["id"])
    assert (entry["booking"]["cancellable"], entry["booking"]["cancelBlockReason"]) == (True, None)


def test_booking__cancellable__cancelled_booking(api):
    b = api.book(ANNA, api.slot_at(api.window(*THU), SLOT)).json()
    assert api.cancel(ANNA, b["id"]).status_code == 200
    got = _my(api, ANNA, b["id"])
    assert (got["cancellable"], got["cancelBlockReason"]) == (False, "BOOKING_NOT_ACTIVE")


# ---- согласованность: флаг GET = исход POST в тот же момент -------------------------------


@pytest.mark.parametrize("lead", [7201, 7200, 7199, 3600, 0, -60])
@pytest.mark.parametrize("user", [ANNA, TEACHER])
def test_consistency__bookable_matches_create_booking(api, lead, user):
    w = api.window(*THU)
    sid = api.slot_at(w, SLOT)
    api.at((SLOT_T - timedelta(seconds=lead)).isoformat())
    s, _ = _slot(api, user, sid)
    r = api.book(user, sid, "hw-3", student=ANNA if user == TEACHER else None)
    assert s["bookable"] == (r.status_code == 201), (s, r.text)
    if not s["bookable"]:
        assert r.json()["code"] == s["blockReason"]


@pytest.mark.parametrize("lead", [7201, 7200, 7199, 3600, 0, -60])
def test_consistency__cancellable_matches_cancel_booking(api, lead):
    b = api.book(ANNA, api.slot_at(api.window(*THU), SLOT)).json()
    api.at((SLOT_T - timedelta(seconds=lead)).isoformat())
    got = _my(api, ANNA, b["id"])
    r = api.cancel(ANNA, b["id"])
    assert got["cancellable"] == (r.status_code == 200), (got, r.text)
    if not got["cancellable"]:
        assert r.json()["code"] == got["cancelBlockReason"]
