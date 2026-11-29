"""Часы сервера.

Правила регламента сравнивают моменты времени по часам сервера (REG-QUEUE-2 §1.2).
Код правил никогда не вызывает ``datetime.now()`` сам: он получает часы как зависимость,
поэтому тесты подменяют время и проверяют границы с точностью до секунды.
"""

from __future__ import annotations

import os
from datetime import UTC, datetime
from typing import Protocol


class Clock(Protocol):
    def now(self) -> datetime: ...


class SystemClock:
    """Настоящее время сервера в UTC."""

    def now(self) -> datetime:
        return datetime.now(UTC)


class FixedClock:
    """Управляемые часы для тестов и демо."""

    def __init__(self, at: datetime) -> None:
        self.set(at)

    def set(self, at: datetime) -> None:
        if at.tzinfo is None:
            raise ValueError("FixedClock ждёт время с часовым поясом")
        self._at = at.astimezone(UTC)

    def now(self) -> datetime:
        return self._at


def clock_from_env() -> Clock:
    """``SDACHA_NOW=2026-12-03T12:00:00Z`` фиксирует время для демонстрации."""
    fixed = os.environ.get("SDACHA_NOW")
    if fixed:
        return FixedClock(datetime.fromisoformat(fixed.replace("Z", "+00:00")))
    return SystemClock()
