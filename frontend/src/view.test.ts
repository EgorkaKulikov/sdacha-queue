/**
 * Тесты «ответ API → вариант компонента». Одна проверка — одна строка design/state-map.md;
 * в имени теста — раздел и условие из карты. Данные собираются из типов контракта.
 */
import { describe, expect, it } from "vitest";
import type { Booking, DayEntry, Slot } from "./api/client";
import { bookingView, dayRowView, errorView, slotView } from "./view";

const slot = (over: Partial<Slot> = {}): Slot => ({
  id: "w-1-1500",
  startsAt: "2026-12-03T12:00:00Z",
  endsAt: "2026-12-03T12:15:00Z",
  taken: false,
  mine: false,
  bookingId: null,
  bookable: true,
  blockReason: null,
  ...over,
});

const booking = (over: Partial<Booking> = {}): Booking => ({
  id: "b-1",
  windowId: "w-1",
  slotId: "w-1-1500",
  startsAt: "2026-12-03T12:00:00Z",
  studentId: "u-st-1",
  assignmentId: "hw-3",
  status: "active",
  cancelReason: null,
  attendance: null,
  cancellable: true,
  cancelBlockReason: null,
  ...over,
});

const entry = (b: Booking | null): DayEntry => ({
  slotId: "w-1-1500",
  windowId: "w-1",
  startsAt: "2026-12-03T12:00:00Z",
  endsAt: "2026-12-03T12:15:00Z",
  hostId: "u-as-1",
  booking: b,
  studentName: b ? "Анна Смирнова" : null,
  assignmentTitle: b ? "ДЗ-3. Интерполяция" : null,
});

const BEFORE = new Date("2026-12-03T11:00:00Z");
const DURING = new Date("2026-12-03T12:05:00Z");
const AFTER = new Date("2026-12-03T12:30:00Z");

describe("state-map §1 слоты", () => {
  it("taken=false, bookable=true → free «Свободен»", () => {
    expect(slotView(slot())).toEqual({ variant: "free", label: "Свободен", selectable: true });
  });
  it("выбран пользователем → selected", () => {
    expect(slotView(slot(), { selectedId: "w-1-1500" }).variant).toBe("selected");
  });
  it("taken=true, mine=false → taken, недоступен", () => {
    expect(slotView(slot({ taken: true, bookable: false, blockReason: "SLOT_TAKEN" }))).toMatchObject({ variant: "taken", selectable: false });
  });
  it("mine=true → mine «Ваша: …»", () => {
    expect(slotView(slot({ taken: true, mine: true, bookable: false }), { mineTitle: "ДЗ-3" }).label).toBe("Ваша: ДЗ-3");
  });
  it("taken=false, bookable=false → closed «Запись закрыта» (флаг сервера, не часы браузера)", () => {
    expect(slotView(slot({ bookable: false, blockReason: "TOO_LATE" }))).toMatchObject({ variant: "closed", label: "Запись закрыта", selectable: false });
  });
  it("после 409 SLOT_TAKEN на этом слоте → lost «Только что заняли»", () => {
    expect(slotView(slot({ taken: true }), { lostId: "w-1-1500" }).variant).toBe("lost");
  });
});

describe("state-map §2 мои записи", () => {
  it("active, cancellable=true → active, «можно до HH:MM» = startsAt − 2 ч по МСК", () => {
    const v = bookingView(booking(), { serverNow: BEFORE });
    expect(v.variant).toBe("active");
    expect(v.canCancel).toBe(true);
    expect(v.note).toBe("Отменить самостоятельно можно до 13:00.");
  });
  it("active, cancellable=false, слот не начался → active-late, кнопка недоступна, текст §4.2", () => {
    const v = bookingView(booking({ cancellable: false, cancelBlockReason: "TOO_LATE" }), { serverNow: BEFORE, host: "Мария Орлова" });
    expect(v.variant).toBe("active-late");
    expect(v.canCancel).toBe(false);
    expect(v.note).toContain("Обратитесь к принимающему (Мария Орлова)");
  });
  it("status=cancelled → cancelled с причиной и «неявкой не считается»", () => {
    const v = bookingView(booking({ status: "cancelled", cancellable: false, cancelReason: "окно отменено" }), { serverNow: BEFORE });
    expect(v.variant).toBe("cancelled");
    expect(v.note).toBe("Отменена: «окно отменено». Неявкой не считается.");
  });
  it("status=cancelled, cancelReason=null (самостоятельная отмена) → «Вы отменили запись», без «без причины»", () => {
    const v = bookingView(booking({ status: "cancelled", cancellable: false, cancelReason: null }), { serverNow: BEFORE });
    expect(v.note).toBe("Вы отменили запись. Неявкой не считается.");
  });
  it("слот прошёл, attendance=no_show → past «Не пришёл» и счётчик неявок", () => {
    const v = bookingView(booking({ attendance: "no_show", cancellable: false }), { serverNow: AFTER, noShowCount: 1 });
    expect(v.tag.text).toBe("Не пришёл");
    expect(v.note).toContain("1 из 2");
  });
  it("слот прошёл, attendance=null → past «Ждёт отметки принимающего»", () => {
    expect(bookingView(booking({ cancellable: false }), { serverNow: AFTER }).note).toBe("Ждёт отметки принимающего");
  });
  it("cancellable решает сервер: флаг true при любом времени браузера → можно отменить", () => {
    // Время браузера в тесте вообще не используется; флаг сервера — единственный источник права.
    expect(bookingView(booking({ cancellable: true }), { serverNow: BEFORE }).canCancel).toBe(true);
    expect(bookingView(booking({ cancellable: false }), { serverNow: BEFORE }).canCancel).toBe(false);
  });
});

describe("state-map §3 список на день", () => {
  it("booking=null → empty «Свободно»", () => {
    expect(dayRowView(entry(null), { role: "assistant", serverNow: BEFORE }).variant).toBe("empty");
  });
  it("booking.status=cancelled → cancelled «… · не неявка»", () => {
    const v = dayRowView(entry(booking({ status: "cancelled", cancelReason: "Попросил перенести" })), { role: "assistant", serverNow: BEFORE });
    expect(v).toMatchObject({ variant: "cancelled", hint: "Попросил перенести · не неявка", markable: false });
  });
  it("активна, слот не начался → upcoming, отметка недоступна, можно отменить", () => {
    expect(dayRowView(entry(booking()), { role: "assistant", serverNow: BEFORE })).toMatchObject({ variant: "upcoming", markable: false, cancellable: true });
  });
  it("активна, слот идёт → now, можно отметить", () => {
    expect(dayRowView(entry(booking()), { role: "assistant", serverNow: DURING })).toMatchObject({ variant: "now", markable: true });
  });
  it("активна, слот прошёл, attendance=null → due, можно отметить", () => {
    expect(dayRowView(entry(booking()), { role: "assistant", serverNow: AFTER })).toMatchObject({ variant: "due", markable: true });
  });
  it("attendance≠null, ассистент → read-only с подсказкой §5.2", () => {
    const v = dayRowView(entry(booking({ attendance: "attended" })), { role: "assistant", serverNow: AFTER });
    expect(v).toMatchObject({ variant: "marked-readonly", markable: false });
  });
  it("attendance≠null, преподаватель → может исправить", () => {
    expect(dayRowView(entry(booking({ attendance: "no_show" })), { role: "teacher", serverNow: AFTER })).toMatchObject({ variant: "marked", markable: true });
  });
});

describe("state-map §4 ошибки → Banner", () => {
  it("409 ASSIGNMENT_ALREADY_BOOKED → warn, «Перейти к записи», код и §3.2", () => {
    const v = errorView("ASSIGNMENT_ALREADY_BOOKED", {
      place: "booking",
      slotStartsAt: "2026-12-03T12:30:00Z",
      assignmentTitle: "ДЗ-3. Интерполяция",
      existing: booking({ startsAt: "2026-12-03T14:00:00Z" }),
    });
    expect(v.kind).toBe("warn");
    expect(v.title).toBe("На «ДЗ-3. Интерполяция» вы уже записаны");
    expect(v.body).toContain("Чтобы сдать в 15:30, сначала отмените запись на 17:00.");
    expect(v.then).toBe("goto-booking");
    expect(v.reference).toBe("ASSIGNMENT_ALREADY_BOOKED · регламент §3.2");
  });
  it("409 SLOT_TAKEN → слот помечается lost и окно перечитывается", () => {
    expect(errorView("SLOT_TAKEN", { place: "booking", slotStartsAt: "2026-12-03T12:30:00Z" })).toMatchObject({ then: "mark-lost", title: "Слот 15:30 только что заняли" });
  });
  it("409 ATTENDANCE_ALREADY_SET при отмене — запись с отметкой явки не отменяется (§5.2, D-20)", () => {
    const v = errorView("ATTENDANCE_ALREADY_SET", { place: "cancel" });
    expect(v.title).toBe("Явка уже отмечена — запись не отменяется");
    expect(v.reference).toBe("ATTENDANCE_ALREADY_SET · регламент §5.2");
  });

  it("409 TOO_LATE при записи и при отмене — разные тексты и пункты (§3.4 / §4.2)", () => {
    expect(errorView("TOO_LATE", { place: "booking" }).reference).toBe("TOO_LATE · регламент §3.4");
    const c = errorView("TOO_LATE", { place: "cancel", host: "Мария Орлова" });
    expect(c.reference).toBe("TOO_LATE · регламент §4.2");
    expect(c.title).toBe("Отменить самостоятельно уже нельзя");
  });
  it("401 UNKNOWN_USER → на экран выбора пользователя", () => {
    expect(errorView("UNKNOWN_USER", { place: "any" }).then).toBe("relogin");
  });
  it("у каждого кода контракта есть строка карты (switch исчерпывающий)", () => {
    const codes = [
      "UNKNOWN_USER", "FORBIDDEN", "NOT_FOUND", "VALIDATION_ERROR", "WINDOW_NOT_DIVISIBLE", "REASON_REQUIRED",
      "SLOT_TAKEN", "ASSIGNMENT_ALREADY_BOOKED", "TOO_LATE", "NO_SHOW_LIMIT", "WINDOW_CANCELLED",
      "BOOKING_NOT_ACTIVE", "SLOT_NOT_STARTED", "ATTENDANCE_ALREADY_SET", "INTERNAL",
    ] as const;
    for (const code of codes) expect(errorView(code, { place: "any" }).title, code).toBeTruthy();
  });
});
