"""Сценарии API поверх хранилища. Норма — в ``app.rules``; здесь — права, порядок проверок и данные."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from typing import Any

from app import rules
from app.clock import Clock, FixedClock
from app.db import MOSCOW, Store, from_db, to_db
from app.errors import ApiError, forbidden, not_found, unknown_user, validation

# Ответы на коды из rules.booking_block / rules.cancel_block: (статус, текст). Тексты — design/state-map.md.
BOOKING_ERRORS = {
    "FORBIDDEN": (403, "Записывать студентов может только преподаватель (§3.5)."),
    "NO_SHOW_LIMIT": (403, "У вас две неявки. Записаться можно только через преподавателя."),
    "WINDOW_CANCELLED": (409, "Окно отменено. Выберите другое окно."),
    "SLOT_TAKEN": (409, "Слот уже занят. Выберите другой."),
    "TOO_LATE": (409, "До начала меньше 2 часов или слот уже начался. Выберите другой слот."),
}
CANCEL_ERRORS = {
    "FORBIDDEN": (403, "Отменить чужую запись может только принимающий или преподаватель."),
    "BOOKING_NOT_ACTIVE": (409, "Запись уже отменена."),
    "ATTENDANCE_ALREADY_SET": (
        409,
        "Явка уже отмечена — запись не отменяется. Исправить отметку может преподаватель.",
    ),
    "TOO_LATE": (409, "До начала меньше 2 часов. Обратитесь к принимающему или преподавателю."),
}


def _error(table: dict[str, tuple[int, str]], code: str) -> ApiError:
    status, message = table[code]
    return ApiError(status, code, message)


class Service:
    def __init__(self, store: Store, clock: Clock | datetime) -> None:
        self.store = store
        self.clock = FixedClock(clock) if isinstance(clock, datetime) else clock

    def now(self) -> datetime:
        return self.clock.now()

    # ---- пользователи -------------------------------------------------------------------------

    def _user(self, c: sqlite3.Connection, user_id: str | None) -> sqlite3.Row:
        if not user_id:
            raise unknown_user()
        row = c.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise unknown_user()
        return row

    @staticmethod
    def _no_show_count(c: sqlite3.Connection, student_id: str) -> int:
        """§5.3: считаются итоговые отметки «не пришёл» по неотменённым записям;
        §5.4: после сброса преподавателем прежние неявки не считаются."""
        return c.execute(
            "SELECT COUNT(*) FROM bookings WHERE student_id = ? AND status = 'active' "
            "AND attendance = 'no_show' AND no_show_forgiven = 0",
            (student_id,),
        ).fetchone()[0]

    def _user_out(self, c: sqlite3.Connection, row: sqlite3.Row) -> dict[str, Any]:
        count = self._no_show_count(c, row["id"]) if row["role"] == "student" else 0
        return {"id": row["id"], "name": row["name"], "role": row["role"], "noShowCount": count}

    def me(self, user_id: str | None) -> dict[str, Any]:
        with self.store.read() as c:
            return self._user_out(c, self._user(c, user_id))

    def list_users(self) -> list[dict[str, Any]]:
        with self.store.read() as c:
            rows = c.execute("SELECT * FROM users ORDER BY role DESC, name").fetchall()
            return [self._user_out(c, r) for r in rows]

    def list_assignments(self, user_id: str | None) -> list[dict[str, Any]]:
        with self.store.read() as c:
            self._user(c, user_id)
            rows = c.execute("SELECT * FROM assignments ORDER BY id").fetchall()
            return [{"id": r["id"], "title": r["title"]} for r in rows]

    def reset_no_shows(self, user_id: str | None, student_id: str) -> dict[str, Any]:
        """§5.4: только преподаватель обнуляет счётчик неявок."""
        with self.store.write() as c:
            me = self._user(c, user_id)
            if me["role"] != "teacher":
                raise forbidden("Снять ограничение может только преподаватель.")
            row = c.execute("SELECT * FROM users WHERE id = ?", (student_id,)).fetchone()
            if row is None:
                raise not_found("пользователь")
            c.execute(
                "UPDATE bookings SET no_show_forgiven = 1 WHERE student_id = ? AND attendance = 'no_show'",
                (student_id,),
            )
            return self._user_out(c, row)

    # ---- окна ---------------------------------------------------------------------------------

    def _window_out(
        self, c: sqlite3.Connection, w: sqlite3.Row, viewer: sqlite3.Row, now: datetime
    ) -> dict[str, Any]:
        sees_ids = viewer["role"] == "teacher" or viewer["id"] == w["host_id"]  # §6.1–6.3
        self_service = viewer["role"] == "student"
        no_shows = self._no_show_count(c, viewer["id"]) if self_service else 0
        slots = []
        for s in c.execute("SELECT * FROM slots WHERE window_id = ? ORDER BY starts_at", (w["id"],)):
            b = c.execute(
                "SELECT id, student_id FROM bookings WHERE slot_id = ? AND status = 'active'", (s["id"],)
            ).fetchone()
            slots.append(
                {
                    "id": s["id"],
                    "startsAt": from_db(s["starts_at"]),
                    "endsAt": from_db(s["ends_at"]),
                    "taken": b is not None,
                    "mine": b is not None and b["student_id"] == viewer["id"],
                    "bookingId": b["id"] if (b is not None and sees_ids) else None,
                    **self._bookable(
                        rules.booking_block(
                            role=viewer["role"],
                            self_service=self_service,
                            no_show_count=no_shows,
                            window_cancelled=w["status"] == "cancelled",
                            slot_taken=b is not None,
                            slot_starts_at=from_db(s["starts_at"]),
                            now=now,
                        )
                    ),
                }
            )
        return {
            "id": w["id"],
            "startsAt": from_db(w["starts_at"]),
            "endsAt": from_db(w["ends_at"]),
            "slotMinutes": w["slot_minutes"],
            "hostId": w["host_id"],
            "status": w["status"],
            "slots": slots,
        }

    def create_window(
        self,
        user_id: str | None,
        starts_at: datetime,
        ends_at: datetime,
        slot_minutes: int | None,
        host_id: str,
    ) -> dict[str, Any]:
        """§2.1–2.4: окно открывает преподаватель, принимающий — преподаватель или ассистент,
        слоты без перерывов, длина окна кратна длине слота, запись открыта сразу."""
        slot_minutes = rules.DEFAULT_SLOT_MINUTES if slot_minutes is None else slot_minutes
        with self.store.write() as c:
            me = self._user(c, user_id)
            if me["role"] != "teacher":
                raise forbidden("Окна приёма открывает только преподаватель.")
            host = c.execute("SELECT * FROM users WHERE id = ?", (host_id,)).fetchone()
            if host is None or host["role"] not in ("teacher", "assistant"):
                raise validation("Принимающим может быть только преподаватель или ассистент.")
            if ends_at <= starts_at:
                raise validation("Окно должно заканчиваться позже, чем начинается.")
            if ends_at - starts_at > rules.MAX_WINDOW:
                raise validation("Окно не может быть длиннее 24 часов.")
            if not rules.window_divisible(starts_at, ends_at, slot_minutes):
                raise ApiError(422, "WINDOW_NOT_DIVISIBLE", "Длина окна должна быть кратна длине слота.")
            cur = c.execute(
                "INSERT INTO windows (id, starts_at, ends_at, slot_minutes, host_id, status) "
                "VALUES ('tmp', ?, ?, ?, ?, 'open')",
                (to_db(starts_at), to_db(ends_at), slot_minutes, host_id),
            )
            wid = f"w-{cur.lastrowid}"
            c.execute("UPDATE windows SET id = ? WHERE seq = ?", (wid, cur.lastrowid))
            for s_start, s_end in rules.slot_bounds(starts_at, ends_at, slot_minutes):
                sid = f"{wid}-{s_start.astimezone(MOSCOW):%H%M}"
                c.execute("INSERT INTO slots VALUES (?, ?, ?, ?)", (sid, wid, to_db(s_start), to_db(s_end)))
            w = c.execute("SELECT * FROM windows WHERE id = ?", (wid,)).fetchone()
            return self._window_out(c, w, me, self.now())

    @staticmethod
    def _bookable(block: str | None) -> dict[str, Any]:
        return {"bookable": block is None, "blockReason": block}

    def list_windows(
        self, user_id: str | None, date_from: date, date_to: date, now: datetime | None = None
    ) -> list[dict[str, Any]]:
        """Окна, пересекающие период [from, to] по календарю Europe/Moscow (D-13).

        Период с to < from пуст — ответ пустой список, а не ошибка: контракт такой запрос
        допускает (case-log/04-backend.md, эпизод «валидный запрос отклонён»)."""
        lo = datetime(date_from.year, date_from.month, date_from.day, tzinfo=MOSCOW)
        hi = datetime(date_to.year, date_to.month, date_to.day, tzinfo=MOSCOW) + timedelta(days=1)
        with self.store.read() as c:
            me = self._user(c, user_id)  # сначала кто спрашивает, потом что (эпизод 4 в case-log)
            if date_to < date_from:
                return []
            rows = c.execute(
                "SELECT * FROM windows WHERE starts_at < ? AND ends_at > ? ORDER BY starts_at",
                (to_db(hi), to_db(lo)),
            ).fetchall()
            now = now or self.now()
            return [self._window_out(c, w, me, now) for w in rows]

    def cancel_window(self, user_id: str | None, window_id: str) -> dict[str, Any]:
        """§2.5: отмена окна отменяет активные записи с причиной «окно отменено»; не неявка."""
        with self.store.write() as c:
            me = self._user(c, user_id)
            if me["role"] != "teacher":
                raise forbidden("Отменить окно может только преподаватель.")
            w = c.execute("SELECT * FROM windows WHERE id = ?", (window_id,)).fetchone()
            if w is None:
                raise not_found("окно")
            c.execute("UPDATE windows SET status = 'cancelled' WHERE id = ?", (window_id,))
            c.execute(
                "UPDATE bookings SET status = 'cancelled', cancel_reason = ? "
                "WHERE status = 'active' AND slot_id IN (SELECT id FROM slots WHERE window_id = ?)",
                (rules.WINDOW_CANCELLED_REASON, window_id),
            )
            w = c.execute("SELECT * FROM windows WHERE id = ?", (window_id,)).fetchone()
            return self._window_out(c, w, me, self.now())

    # ---- записи -------------------------------------------------------------------------------

    def _booking_out(self, row: sqlite3.Row, viewer: sqlite3.Row, now: datetime) -> dict[str, Any]:
        block = rules.cancel_block(
            is_owner=viewer["id"] == row["student_id"],
            is_staff=self._is_staff(viewer, row),
            active=row["status"] == "active",
            attendance_set=row["attendance"] is not None,
            slot_starts_at=from_db(row["slot_starts_at"]),
            now=now,
        )
        return {
            "id": row["id"],
            "windowId": row["window_id"],
            "slotId": row["slot_id"],
            "startsAt": from_db(row["slot_starts_at"]),
            "studentId": row["student_id"],
            "assignmentId": row["assignment_id"],
            "status": row["status"],
            "cancelReason": row["cancel_reason"],
            "attendance": row["attendance"],
            "cancellable": block is None,
            "cancelBlockReason": block,
        }

    @staticmethod
    def _is_staff(viewer: sqlite3.Row, booking: sqlite3.Row) -> bool:
        """§4.3: принимающий окна и преподаватель."""
        return viewer["role"] == "teacher" or viewer["id"] == booking["host_id"]

    _BOOKING_SQL = (
        "SELECT b.*, s.window_id AS window_id, s.starts_at AS slot_starts_at, w.host_id AS host_id "
        "FROM bookings b JOIN slots s ON s.id = b.slot_id JOIN windows w ON w.id = s.window_id "
    )

    def _booking(self, c: sqlite3.Connection, booking_id: str) -> sqlite3.Row:
        row = c.execute(self._BOOKING_SQL + "WHERE b.id = ?", (booking_id,)).fetchone()
        if row is None:
            raise not_found("запись")
        return row

    def create_booking(
        self, user_id: str | None, slot_id: str, assignment_id: str, student_id: str | None
    ) -> dict[str, Any]:
        """Порядок проверок зафиксирован в case-log/04-backend.md (эпизод «порядок ошибок»)."""
        now = self.now()
        with self.store.write() as c:
            me = self._user(c, user_id)
            if me["role"] == "student":
                if student_id not in (None, me["id"]):
                    raise forbidden("Студент может записать только себя.")
                student = me
                self_service = True
            elif me["role"] == "teacher":
                if student_id is None:
                    raise validation("Укажите studentId: кого записать.")
                student = c.execute("SELECT * FROM users WHERE id = ?", (student_id,)).fetchone()
                if student is None:
                    raise not_found("студент")
                if student["role"] != "student":
                    raise validation("Записать можно только студента.")
                self_service = False
            else:
                raise forbidden("Записывать студентов может только преподаватель (§3.5).")

            slot = c.execute(
                "SELECT s.*, w.status AS window_status FROM slots s JOIN windows w ON w.id = s.window_id "
                "WHERE s.id = ?",
                (slot_id,),
            ).fetchone()
            if slot is None:
                raise not_found("слот")
            if c.execute("SELECT 1 FROM assignments WHERE id = ?", (assignment_id,)).fetchone() is None:
                raise not_found("задание")
            starts_at = from_db(slot["starts_at"])

            block = rules.booking_block(
                role=me["role"],
                self_service=self_service,
                no_show_count=self._no_show_count(c, student["id"]) if self_service else 0,
                window_cancelled=slot["window_status"] == "cancelled",
                slot_taken=c.execute(
                    "SELECT 1 FROM bookings WHERE slot_id = ? AND status = 'active'", (slot_id,)
                ).fetchone()
                is not None,
                slot_starts_at=starts_at,
                now=now,
            )
            if block is not None:
                raise _error(BOOKING_ERRORS, block)
            for other in c.execute(
                "SELECT s.starts_at FROM bookings b JOIN slots s ON s.id = b.slot_id "
                "WHERE b.student_id = ? AND b.assignment_id = ? AND b.status = 'active'",
                (student["id"], assignment_id),
            ):
                if rules.blocks_new_booking_for_assignment(from_db(other["starts_at"]), now):
                    raise ApiError(
                        409, "ASSIGNMENT_ALREADY_BOOKED", "На это задание у вас уже есть активная запись."
                    )
            try:
                cur = c.execute(
                    "INSERT INTO bookings (slot_id, student_id, assignment_id, status) "
                    "VALUES (?, ?, ?, 'active')",
                    (slot_id, student["id"], assignment_id),
                )
            except sqlite3.IntegrityError as e:  # уникальный индекс одной активной записи на слот, §3.3
                raise ApiError(409, "SLOT_TAKEN", "Слот уже занят. Выберите другой.") from e
            bid = f"b-{cur.lastrowid}"
            c.execute("UPDATE bookings SET id = ? WHERE seq = ?", (bid, cur.lastrowid))
            return self._booking_out(self._booking(c, bid), me, now)

    def list_my_bookings(self, user_id: str | None, now: datetime | None = None) -> list[dict[str, Any]]:
        with self.store.read() as c:
            me = self._user(c, user_id)
            rows = c.execute(
                self._BOOKING_SQL + "WHERE b.student_id = ? ORDER BY s.starts_at", (me["id"],)
            ).fetchall()
            now = now or self.now()
            return [self._booking_out(r, me, now) for r in rows]

    def cancel_booking(self, user_id: str | None, booking_id: str, reason: str | None) -> dict[str, Any]:
        """§4.1–4.3: студент — свою запись не позже чем за 2 часа; принимающий окна и
        преподаватель — любую активную запись в любой момент, с причиной."""
        now = self.now()
        with self.store.write() as c:
            me = self._user(c, user_id)
            b = self._booking(c, booking_id)
            is_staff = self._is_staff(me, b)
            block = rules.cancel_block(
                is_owner=me["id"] == b["student_id"],
                is_staff=is_staff,
                active=b["status"] == "active",
                attendance_set=b["attendance"] is not None,
                slot_starts_at=from_db(b["slot_starts_at"]),
                now=now,
            )
            if block is not None:
                raise _error(CANCEL_ERRORS, block)
            if is_staff:
                if not reason or not reason.strip():
                    raise ApiError(422, "REASON_REQUIRED", "Укажите причину отмены.")
                stored_reason: str | None = reason.strip()
            else:
                stored_reason = reason.strip() if reason and reason.strip() else None
            c.execute(
                "UPDATE bookings SET status = 'cancelled', cancel_reason = ? WHERE id = ?",
                (stored_reason, booking_id),
            )
            return self._booking_out(self._booking(c, booking_id), me, now)

    def set_attendance(self, user_id: str | None, booking_id: str, attendance: str) -> dict[str, Any]:
        """§5.1–5.3: отметка после начала слота принимающим; исправляет — преподаватель."""
        now = self.now()
        with self.store.write() as c:
            me = self._user(c, user_id)
            b = self._booking(c, booking_id)
            is_teacher = me["role"] == "teacher"
            if not (is_teacher or me["id"] == b["host_id"]):
                raise forbidden("Отмечать явку может принимающий этого окна или преподаватель.")
            if b["status"] != "active":
                raise ApiError(409, "BOOKING_NOT_ACTIVE", "Запись отменена — явку не отмечаем.")
            if not rules.slot_started(from_db(b["slot_starts_at"]), now):
                raise ApiError(409, "SLOT_NOT_STARTED", "Слот ещё не начался.")
            if b["attendance"] is not None and not is_teacher:
                raise ApiError(409, "ATTENDANCE_ALREADY_SET", "Исправить отметку может только преподаватель.")
            c.execute(
                "UPDATE bookings SET attendance = ?, no_show_forgiven = 0 WHERE id = ?",
                (attendance, booking_id),
            )
            return self._booking_out(self._booking(c, booking_id), me, now)

    # ---- список на день -----------------------------------------------------------------------

    def day_schedule(self, user_id: str | None, day: date, now: datetime | None = None) -> dict[str, Any]:
        """§6.2–6.3: ассистент — свои окна, преподаватель — все; день по Europe/Moscow (D-13)."""
        lo = datetime(day.year, day.month, day.day, tzinfo=MOSCOW)
        hi = lo + timedelta(days=1)
        now = now or self.now()
        with self.store.read() as c:
            me = self._user(c, user_id)
            if me["role"] == "student":
                raise forbidden("Список на день доступен принимающим и преподавателю.")
            sql = (
                "SELECT s.*, w.host_id FROM slots s JOIN windows w ON w.id = s.window_id "
                "WHERE w.status = 'open' AND s.starts_at >= ? AND s.starts_at < ?"
            )
            args: list[Any] = [to_db(lo), to_db(hi)]
            if me["role"] == "assistant":
                sql += " AND w.host_id = ?"
                args.append(me["id"])
            entries = []
            for s in c.execute(sql + " ORDER BY s.starts_at, w.host_id", args).fetchall():
                b = c.execute(
                    self._BOOKING_SQL + "WHERE b.slot_id = ? AND b.status = 'active'", (s["id"],)
                ).fetchone()
                student = assignment = None
                if b is not None:
                    student = c.execute("SELECT name FROM users WHERE id = ?", (b["student_id"],)).fetchone()
                    assignment = c.execute(
                        "SELECT title FROM assignments WHERE id = ?", (b["assignment_id"],)
                    ).fetchone()
                entries.append(
                    {
                        "slotId": s["id"],
                        "windowId": s["window_id"],
                        "startsAt": from_db(s["starts_at"]),
                        "endsAt": from_db(s["ends_at"]),
                        "hostId": s["host_id"],
                        "booking": self._booking_out(b, me, now) if b is not None else None,
                        "studentName": student["name"] if student else None,
                        "assignmentTitle": assignment["title"] if assignment else None,
                    }
                )
            return {"date": day, "entries": entries}
