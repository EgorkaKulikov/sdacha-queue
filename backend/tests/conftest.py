from __future__ import annotations

from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.clock import FixedClock
from app.db import Store, seed_reference
from app.main import create_app

# Серверное время по умолчанию: 09:00Z (12:00 МСК) — за 5 часов до слотов сценариев (14:00Z).
# На границу в 2 часа тест выходит только явно, через api.at(...). Раньше здесь стояло 12:00Z, и подготовка
# данных во всех тестах сидела ровно на границе: мутация «>= → >» красила 25 тестов из 43
# (case-log/04-backend.md, эпизод «шумный детектор»).
T0 = datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC)

TEACHER, ASSIST, ASSIST2 = "u-te-1", "u-as-1", "u-as-2"
ANNA, BORIS, VERA = "u-st-1", "u-st-2", "u-st-3"


class Api:
    """Тонкая обёртка: запросы от имени пользователя + управление часами сервера."""

    def __init__(self, client: TestClient, clock: FixedClock) -> None:
        self.client = client
        self.clock = clock

    def at(self, iso: str) -> None:
        self.clock.set(datetime.fromisoformat(iso.replace("Z", "+00:00")))

    def call(self, method: str, url: str, user: str | None, **kw):
        headers = {"X-User-Id": user} if user else {}
        return self.client.request(method, url, headers=headers, **kw)

    def window(self, start: str, end: str, host: str = ASSIST, minutes: int = 15) -> dict:
        r = self.call(
            "POST",
            "/api/windows",
            TEACHER,
            json={"startsAt": start, "endsAt": end, "slotMinutes": minutes, "hostId": host},
        )
        assert r.status_code == 201, r.text
        return r.json()

    def slot_at(self, window: dict, iso: str) -> str:
        at = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        for s in window["slots"]:
            if datetime.fromisoformat(s["startsAt"].replace("Z", "+00:00")) == at:
                return s["id"]
        raise AssertionError(f"нет слота {iso}")

    def book(self, user: str, slot: str, assignment: str = "hw-3", student: str | None = None):
        body = {"slotId": slot, "assignmentId": assignment}
        if student:
            body["studentId"] = student
        return self.call("POST", "/api/bookings", user, json=body)

    def cancel(self, user: str, booking: str, reason: str | None = None):
        return self.call(
            "POST",
            f"/api/bookings/{booking}/cancel",
            user,
            json={"reason": reason} if reason is not None else None,
        )

    def attend(self, user: str, booking: str, value: str):
        return self.call("PUT", f"/api/bookings/{booking}/attendance", user, json={"attendance": value})

    def no_shows(self, user: str) -> int:
        return self.call("GET", "/api/me", user).json()["noShowCount"]

    def past_no_shows(self, student: str, assignments: list[str], host: str = ASSIST) -> None:
        """Неявки в прошлом окне 02.12 — честным путём: записать до начала слота, отметить после.

        На начавшийся слот не записывает никто, даже преподаватель (D-21), поэтому часы
        переводятся назад на время записи и возвращаются в T0.
        """
        past = self.window("2026-12-02T09:00:00Z", "2026-12-02T10:00:00Z", host=host)
        self.at("2026-12-02T08:00:00Z")
        ids = []
        for i, assignment in enumerate(assignments):
            r = self.book(TEACHER, past["slots"][i]["id"], assignment, student=student)
            assert r.status_code == 201, r.text
            ids.append(r.json()["id"])
        self.at("2026-12-02T10:00:00Z")
        for bid in ids:
            assert self.attend(host, bid, "no_show").status_code == 200
        self.at(T0.isoformat())


@pytest.fixture
def store(tmp_path) -> Store:
    s = Store(str(tmp_path / "test.db"))
    seed_reference(s)
    return s


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def api(store, clock) -> Api:
    return Api(TestClient(create_app(store, clock)), clock)
