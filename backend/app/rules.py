"""Правила действующего регламента REG-QUEUE-2 — в одном месте.

Здесь только чистые функции без базы данных и без часов: время передаётся аргументом.
Каждая функция ссылается на пункт регламента или решение владельца (D-NN). Если правило
меняется, меняется регламент → спецификация → контракт → этот модуль, именно в таком порядке
(см. AGENTS.md).
"""

from __future__ import annotations

from datetime import datetime, timedelta

SELF_SERVICE_LEAD = timedelta(hours=2)
"""Минимальный запас до начала слота для самостоятельных записи и отмены (§3.4, §4.1)."""

NO_SHOW_LIMIT = 2
"""Число неявок, после которого самостоятельная запись закрыта (§3.5)."""

DEFAULT_SLOT_MINUTES = 15
"""Длина слота по умолчанию (§2.2, D-18)."""

WINDOW_CANCELLED_REASON = "окно отменено"
"""Причина отмены записей при отмене окна (§2.5)."""

MAX_WINDOW = timedelta(hours=24)
"""Техническое ограничение длины окна. Регламент длину не ограничивает; см. case-log/04-backend.md."""


def lead_time_ok(slot_starts_at: datetime, now: datetime) -> bool:
    """Самостоятельные запись (§3.4) и отмена (§4.1) разрешены, если до начала слота
    осталось не менее 2 часов. Ровно 2 часа — можно. Сравнение моментов без округления (§1.2).
    """
    return slot_starts_at - now >= SELF_SERVICE_LEAD


def slot_started(slot_starts_at: datetime, now: datetime) -> bool:
    """Слот начался (§5.1) — с этого момента можно отмечать явку."""
    return now >= slot_starts_at


def blocks_new_booking_for_assignment(slot_starts_at: datetime, now: datetime) -> bool:
    """Активная запись на задание мешает новой записи на то же задание (§3.2), пока её слот
    не начался. Слот считается прошедшим с момента начала, даже если явка не отмечена (D-19).
    """
    return not slot_started(slot_starts_at, now)


def no_show_limit_reached(no_show_count: int) -> bool:
    """Две и более неявки закрывают самостоятельную запись (§3.5)."""
    return no_show_count >= NO_SHOW_LIMIT


def window_divisible(starts_at: datetime, ends_at: datetime, slot_minutes: int) -> bool:
    """Длина окна кратна длине слота, слоты без перерывов (§2.2)."""
    length = (ends_at - starts_at).total_seconds()
    return length > 0 and length % (slot_minutes * 60) == 0


def slot_bounds(starts_at: datetime, ends_at: datetime, slot_minutes: int) -> list[tuple[datetime, datetime]]:
    """Нарезка окна на слоты равной длины без перерывов (§2.2)."""
    step = timedelta(minutes=slot_minutes)
    bounds = []
    t = starts_at
    while t < ends_at:
        bounds.append((t, t + step))
        t += step
    return bounds
