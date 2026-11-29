/**
 * «Ответ API → вариант компонента» — переписанная в код карта design/state-map.md.
 * Каждая функция соответствует разделу карты; тексты отказов — оттуда же, а не из
 * `message` сервера. Право на запись и отмену берём только из флагов сервера
 * (`bookable`, `cancellable`); моменты «слот начался / прошёл» сравниваем с
 * `X-Server-Time`, а не с часами браузера (REG-QUEUE-2 §1.2).
 */
import type { Booking, DayEntry, ErrorCode, Role, Slot } from "./api/client";
import { fmtDay, fmtTime } from "./format";

/** Порог из регламента (§3.4, §4.1) — только для текста «можно до HH:MM». Решение — флаг сервера. */
const LEAD_MS = 2 * 60 * 60 * 1000;
const at = (iso: string) => new Date(iso).getTime();

// ── 1. Слоты ────────────────────────────────────────────────────────────────────────────

export type SlotVariant = "free" | "selected" | "taken" | "mine" | "closed" | "lost";
export interface SlotView {
  variant: SlotVariant;
  label: string;
  selectable: boolean;
}

export function slotView(
  slot: Slot,
  opts: { selectedId?: string | null; lostId?: string | null; mineTitle?: string | null } = {},
): SlotView {
  if (slot.id === opts.lostId) return { variant: "lost", label: "Только что заняли", selectable: false };
  if (slot.mine) return { variant: "mine", label: `Ваша: ${opts.mineTitle ?? "запись"}`, selectable: false };
  if (slot.taken) return { variant: "taken", label: "Занят", selectable: false };
  if (!slot.bookable) return { variant: "closed", label: "Запись закрыта", selectable: false };
  if (slot.id === opts.selectedId) return { variant: "selected", label: "Выбран", selectable: true };
  return { variant: "free", label: "Свободен", selectable: true };
}

// ── 2. Мои записи ───────────────────────────────────────────────────────────────────────

export type BookingVariant = "active" | "active-late" | "cancelled" | "past";
export interface BookingView {
  variant: BookingVariant;
  tag: { text: string; tone: "ok" | "muted" | "danger" };
  note: string | null;
  canCancel: boolean;
}

export function bookingView(
  b: Booking,
  ctx: { serverNow: Date | null; host?: string; noShowCount?: number },
): BookingView {
  if (b.status === "cancelled") {
    return {
      variant: "cancelled",
      tag: { text: "Отменена", tone: "muted" },
      // cancelReason = null бывает только у самостоятельной отмены: принимающий без причины отменить не может (§4.3).
      // В state-map этой строки не было — см. case-log/06-frontend.md, эпизод 3.
      note:
        b.cancelReason === null
          ? "Вы отменили запись. Неявкой не считается."
          : `Отменена: «${b.cancelReason}». Неявкой не считается.`,
      canCancel: false,
    };
  }
  const started = ctx.serverNow !== null && ctx.serverNow.getTime() >= at(b.startsAt);
  if (started) {
    if (b.attendance === "attended")
      return { variant: "past", tag: { text: "Пришёл", tone: "ok" }, note: null, canCancel: false };
    if (b.attendance === "no_show")
      return {
        variant: "past",
        tag: { text: "Не пришёл", tone: "danger" },
        note: `Неявок в курсе: ${ctx.noShowCount ?? 1} из 2 допустимых для самостоятельной записи.`,
        canCancel: false,
      };
    return { variant: "past", tag: { text: "Прошла", tone: "muted" }, note: "Ждёт отметки принимающего", canCancel: false };
  }
  if (b.cancellable) {
    return {
      variant: "active",
      tag: { text: "Активна", tone: "ok" },
      note: `Отменить самостоятельно можно до ${fmtTime(new Date(at(b.startsAt) - LEAD_MS))}.`,
      canCancel: true,
    };
  }
  return {
    variant: "active-late",
    tag: { text: "Активна", tone: "ok" },
    note:
      "До начала меньше 2 часов — отменить самостоятельно нельзя. " +
      `Обратитесь к принимающему (${ctx.host ?? "принимающий"}) или преподавателю.`,
    canCancel: false,
  };
}

// ── 3. Список на день ───────────────────────────────────────────────────────────────────

export type RowVariant = "empty" | "cancelled" | "upcoming" | "now" | "due" | "marked" | "marked-readonly";
export interface RowView {
  variant: RowVariant;
  status: string;
  /** Можно ли нажимать «Пришёл / Не пришёл» */
  markable: boolean;
  /** Можно ли отменить запись (принимающий / преподаватель, с причиной §4.3) */
  cancellable: boolean;
  hint: string | null;
}

export function dayRowView(e: DayEntry, ctx: { role: Role; serverNow: Date | null }): RowView {
  const b = e.booking;
  if (!b) return { variant: "empty", status: "Свободно", markable: false, cancellable: false, hint: null };
  if (b.status === "cancelled")
    return {
      variant: "cancelled",
      status: "Отменена",
      markable: false,
      cancellable: false,
      hint: `${b.cancelReason ?? "без причины"} · не неявка`,
    };
  const now = ctx.serverNow?.getTime() ?? -Infinity;
  if (b.attendance !== null) {
    return ctx.role === "teacher"
      ? { variant: "marked", status: "Отмечено", markable: true, cancellable: false, hint: null }
      : {
          variant: "marked-readonly",
          status: "Отмечено",
          markable: false,
          cancellable: false,
          hint: "Отметка уже поставлена — исправить её может преподаватель.",
        };
  }
  if (now < at(e.startsAt))
    return {
      variant: "upcoming",
      status: "Ожидается",
      markable: false,
      cancellable: true,
      hint: `Отметка — после ${fmtTime(e.startsAt)}`,
    };
  if (now < at(e.endsAt)) return { variant: "now", status: "Идёт", markable: true, cancellable: false, hint: null };
  return { variant: "due", status: "Прошёл", markable: true, cancellable: false, hint: null };
}

// ── 4. Ошибки → Banner ──────────────────────────────────────────────────────────────────

export type BannerKind = "error" | "warn" | "info" | "success";
export type ErrorPlace = "booking" | "cancel" | "attendance" | "any";
export interface BannerView {
  kind: BannerKind;
  title: string;
  body: string;
  /** Что сделать интерфейсу после показа */
  then: "reload" | "goto-booking" | "mark-lost" | "relogin" | "none";
  reference: string | null;
}

export interface ErrorContext {
  place: ErrorPlace;
  slotStartsAt?: string;
  assignmentTitle?: string;
  existing?: Booking | null;
  host?: string;
  noShowCount?: number;
}

const REF: Partial<Record<ErrorCode, string>> = {
  SLOT_TAKEN: "§3.3",
  ASSIGNMENT_ALREADY_BOOKED: "§3.2",
  TOO_LATE: "§3.4",
  NO_SHOW_LIMIT: "§3.5",
  WINDOW_CANCELLED: "§2.5",
  SLOT_NOT_STARTED: "§5.1",
  ATTENDANCE_ALREADY_SET: "§5.2",
  REASON_REQUIRED: "§4.3",
  WINDOW_NOT_DIVISIBLE: "§2.2",
};

export function errorView(code: ErrorCode, ctx: ErrorContext): BannerView {
  const reference = REF[code] ? `${code} · регламент ${code === "TOO_LATE" && ctx.place === "cancel" ? "§4.2" : REF[code]}` : code;
  const t = ctx.slotStartsAt ? fmtTime(ctx.slotStartsAt) : "";
  switch (code) {
    case "SLOT_TAKEN":
      return {
        kind: "warn",
        title: `Слот ${t} только что заняли`,
        body: "Пока вы выбирали, на него записался другой студент. Сетка обновлена — выберите другой слот.",
        then: "mark-lost",
        reference,
      };
    case "ASSIGNMENT_ALREADY_BOOKED": {
      const ex = ctx.existing;
      const exT = ex ? fmtTime(ex.startsAt) : "другое время";
      return {
        kind: "warn",
        title: `На «${ctx.assignmentTitle ?? "это задание"}» вы уже записаны`,
        body:
          (ex ? `Ваша запись — ${fmtDay(ex.startsAt).toLowerCase()}, ${exT}. ` : "") +
          "На одно задание можно иметь только одну активную запись. " +
          `Чтобы сдать в ${t}, сначала отмените запись на ${exT}.`,
        then: "goto-booking",
        reference,
      };
    }
    case "TOO_LATE":
      return ctx.place === "cancel"
        ? {
            kind: "warn",
            title: "Отменить самостоятельно уже нельзя",
            body: `До начала меньше 2 часов. Обратитесь к принимающему (${ctx.host ?? "принимающий"}) или преподавателю.`,
            then: "reload",
            reference,
          }
        : {
            kind: "warn",
            title: "До начала слота меньше 2 часов",
            body: "Самостоятельно записаться уже нельзя. Обратитесь к принимающему или преподавателю.",
            then: "reload",
            reference,
          };
    case "NO_SHOW_LIMIT":
      return {
        kind: "error",
        title: "Самостоятельная запись закрыта",
        body: `У вас ${ctx.noShowCount ?? 2} неявки. Записаться можно через преподавателя; он же может снять ограничение.`,
        then: "none",
        reference,
      };
    case "WINDOW_CANCELLED":
      return { kind: "warn", title: "Окно отменено", body: "Запись в это окно невозможна. Выберите другое окно.", then: "reload", reference };
    case "BOOKING_NOT_ACTIVE":
      return { kind: "info", title: "Запись уже отменена", body: "Список обновлён.", then: "reload", reference };
    case "SLOT_NOT_STARTED":
      return { kind: "info", title: "Слот ещё не начался", body: `Явку можно отметить после ${t}.`, then: "none", reference };
    case "ATTENDANCE_ALREADY_SET":
      return ctx.place === "cancel"
        ? {
            kind: "info",
            title: "Явка уже отмечена — запись не отменяется",
            body: "Исправить отметку может преподаватель в списке на день.",
            then: "reload",
            reference,
          }
        : { kind: "info", title: "Отметка уже поставлена", body: "Исправить её может преподаватель.", then: "reload", reference };
    case "REASON_REQUIRED":
      return { kind: "error", title: "Нужна причина", body: "Укажите причину — её увидит студент.", then: "none", reference };
    case "WINDOW_NOT_DIVISIBLE":
      return { kind: "error", title: "Проверьте поля формы", body: "Длина окна должна делиться на длину слота.", then: "none", reference };
    case "VALIDATION_ERROR":
      return { kind: "error", title: "Проверьте поля формы", body: "Запрос не прошёл проверку сервера.", then: "none", reference };
    case "FORBIDDEN":
      return { kind: "error", title: "Недостаточно прав", body: "Это действие вам недоступно.", then: "none", reference };
    case "UNKNOWN_USER":
      return { kind: "error", title: "Пользователь не найден", body: "Выберите пользователя заново.", then: "relogin", reference };
    case "NOT_FOUND":
      return { kind: "warn", title: "Запись или окно не найдены", body: "Возможно, их уже удалили. Список обновлён.", then: "reload", reference };
    case "INTERNAL":
      return {
        kind: "error",
        title: "Не удалось сохранить",
        body: "Сервер не ответил. Ваш выбор сохранён на экране — повторите попытку.",
        then: "none",
        reference,
      };
  }
}

export function bookedView(b: Booking, ctx: { assignmentTitle: string; host: string }): BannerView {
  return {
    kind: "success",
    title: `Вы записаны: ${fmtDay(b.startsAt).toLowerCase()}, ${fmtTime(b.startsAt)}`,
    body: `${ctx.assignmentTitle} · принимает ${ctx.host}. Отменить можно до ${fmtTime(new Date(at(b.startsAt) - LEAD_MS))}.`,
    then: "reload",
    reference: null,
  };
}
