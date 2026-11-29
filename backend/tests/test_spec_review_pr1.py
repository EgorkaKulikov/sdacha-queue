"""Изменение openspec/changes/fix-review-pr1: ответ на ревью PR #1 (решения владельца D-20, D-21).

Имя теста = спецификация__требование__сценарий. Ожидания записаны кодами и числами из спеки,
а не вызовом app.rules.
"""

from datetime import UTC, datetime, timedelta

import pytest
from conftest import ANNA, ASSIST, TEACHER

THU = ("2026-12-03T14:00:00Z", "2026-12-03T15:00:00Z")
SLOT = "2026-12-03T14:00:00Z"
SLOT_T = datetime(2026, 12, 3, 14, 0, 0, tzinfo=UTC)


def _attended_booking(api, value: str) -> dict:
    b = api.book(ANNA, api.slot_at(api.window(*THU), SLOT)).json()
    api.at("2026-12-03T14:05:00Z")
    assert api.attend(ASSIST, b["id"], value).status_code == 200
    return b


# ---- booking: Запись с отмеченной явкой не отменяется (§5.2, D-20) ---------------------------


@pytest.mark.parametrize("who", [ASSIST, TEACHER])
@pytest.mark.parametrize("value", ["no_show", "attended"])
def test_booking__attendance_set_not_cancellable__staff_cancel(api, who, value):
    b = _attended_booking(api, value)
    before = api.no_shows(ANNA)
    r = api.cancel(who, b["id"], "передумал")
    assert r.status_code == 409 and r.json()["code"] == "ATTENDANCE_ALREADY_SET", r.text
    assert api.no_shows(ANNA) == before


def test_booking__attendance_set_not_cancellable__flag(api):
    b = _attended_booking(api, "no_show")
    r = api.call("GET", "/api/schedule/day?date=2026-12-03", ASSIST)
    entry = next(e for e in r.json()["entries"] if e["booking"] and e["booking"]["id"] == b["id"])
    assert (entry["booking"]["cancellable"], entry["booking"]["cancelBlockReason"]) == (
        False,
        "ATTENDANCE_ALREADY_SET",
    )


# ---- booking: Запись на начавшийся слот (D-21) -----------------------------------------------


@pytest.mark.parametrize(("lead", "ok"), [(60, True), (0, False), (-60, False)])
def test_booking__started_slot__teacher(api, lead, ok):
    sid = api.slot_at(api.window(*THU), SLOT)
    api.at((SLOT_T - timedelta(seconds=lead)).isoformat())
    r = api.book(TEACHER, sid, "hw-3", student=ANNA)
    if ok:
        assert r.status_code == 201, r.text
    else:
        assert r.status_code == 409 and r.json()["code"] == "TOO_LATE", r.text
