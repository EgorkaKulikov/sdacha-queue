"""SQLite-хранилище. Моменты времени — строки UTC ``YYYY-MM-DDTHH:MM:SS.ffffffZ``."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

MOSCOW = ZoneInfo("Europe/Moscow")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('student', 'assistant', 'teacher'))
);
CREATE TABLE IF NOT EXISTS assignments (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS windows (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    id TEXT UNIQUE NOT NULL,
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL,
    slot_minutes INTEGER NOT NULL,
    host_id TEXT NOT NULL REFERENCES users(id),
    status TEXT NOT NULL CHECK (status IN ('open', 'cancelled'))
);
CREATE TABLE IF NOT EXISTS slots (
    id TEXT PRIMARY KEY,
    window_id TEXT NOT NULL REFERENCES windows(id),
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    id TEXT UNIQUE,
    slot_id TEXT NOT NULL REFERENCES slots(id),
    student_id TEXT NOT NULL REFERENCES users(id),
    assignment_id TEXT NOT NULL REFERENCES assignments(id),
    status TEXT NOT NULL CHECK (status IN ('active', 'cancelled')),
    cancel_reason TEXT,
    attendance TEXT CHECK (attendance IN ('attended', 'no_show')),
    no_show_forgiven INTEGER NOT NULL DEFAULT 0
);
-- §3.3: на слоте не более одной активной записи. Это последняя линия защиты от гонки.
CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking_per_slot
    ON bookings(slot_id) WHERE status = 'active';
"""


def to_db(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def from_db(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=UTC)


class Store:
    def __init__(self, path: str) -> None:
        self.path = path
        with self.connect() as c:
            c.executescript(SCHEMA)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10, isolation_level=None, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        conn = self.connect()
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def write(self) -> Iterator[sqlite3.Connection]:
        """Транзакция записи. ``BEGIN IMMEDIATE`` сериализует конкурентные записи (§3.3)."""
        conn = self.connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def is_empty(self) -> bool:
        with self.read() as c:
            return c.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


USERS = [
    ("u-te-1", "Егор Куликов", "teacher"),
    ("u-as-1", "Мария Орлова", "assistant"),
    ("u-as-2", "Илья Петров", "assistant"),
    ("u-st-1", "Анна Смирнова", "student"),
    ("u-st-2", "Борис Ким", "student"),
    ("u-st-3", "Вера Лебедева", "student"),
    ("u-st-4", "Глеб Соколов", "student"),
]

ASSIGNMENTS = [
    ("hw-1", "ДЗ-1. Погрешности"),
    ("hw-2", "ДЗ-2. Нелинейные уравнения"),
    ("hw-3", "ДЗ-3. Интерполяция"),
    ("lab-1", "Лабораторная 1"),
    ("lab-2", "Лабораторная 2"),
]


def seed_reference(store: Store) -> None:
    """Пользователи и задания курса — без окон."""
    with store.write() as c:
        c.executemany("INSERT INTO users VALUES (?, ?, ?)", USERS)
        c.executemany("INSERT INTO assignments VALUES (?, ?)", ASSIGNMENTS)


def seed_demo(store: Store, now: datetime) -> None:
    """Демо-данные: два окна на завтра (Москва), несколько записей, одна неявка в прошлом."""
    from app import service  # локальный импорт: service зависит от db

    seed_reference(store)
    tomorrow = (now.astimezone(MOSCOW) + timedelta(days=1)).date()

    def msk(hour: int, minute: int = 0, day=tomorrow) -> datetime:
        return datetime(day.year, day.month, day.day, hour, minute, tzinfo=MOSCOW)

    svc = service.Service(store, now)
    w1 = svc.create_window("u-te-1", msk(15), msk(18), 15, "u-as-1")
    w2 = svc.create_window("u-te-1", msk(16), msk(17, 30), 15, "u-te-1")
    svc.create_booking("u-st-2", w1["slots"][0]["id"], "hw-3", None)
    svc.create_booking("u-st-3", w1["slots"][1]["id"], "lab-2", None)
    svc.create_booking("u-st-2", w2["slots"][2]["id"], "lab-1", None)
    # Прошлое окно с одной неявкой у u-st-4: виден счётчик неявок.
    yesterday = (now.astimezone(MOSCOW) - timedelta(days=1)).date()
    past = svc.create_window("u-te-1", msk(15, day=yesterday), msk(16, day=yesterday), 15, "u-as-1")
    # На начавшийся слот не записывает никто (D-21): записать «вчера утром», отметить сейчас.
    before = service.Service(store, msk(9, day=yesterday))
    b = before.create_booking("u-te-1", past["slots"][0]["id"], "hw-1", "u-st-4")
    svc.set_attendance("u-as-1", b["id"], "no_show")
    # Окно «сегодня» 13:00–14:00 у преподавателя с записями, сделанными утром: список на день
    # (и e2e) показывает начавшиеся слоты с записями — после D-21 их нельзя создать задним числом.
    today = now.astimezone(MOSCOW).date()
    tw = svc.create_window("u-te-1", msk(13, day=today), msk(14, day=today), 15, "u-te-1")
    morning = service.Service(store, msk(9, day=today))
    for i, (student, assignment) in enumerate((("u-st-4", "hw-2"), ("u-st-3", "lab-1"), ("u-st-2", "hw-2"))):
        morning.create_booking("u-te-1", tw["slots"][i]["id"], assignment, student)
