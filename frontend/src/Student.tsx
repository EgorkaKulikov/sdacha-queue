import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api, asApiError, serverTimeOf, type Assignment, type Booking, type User, type Window } from "./api/client";
import { addDays, fmtDay, fmtDayShort, fmtTime, msDay } from "./format";
import { Banner, Icon } from "./ui";
import { bookedView, bookingView, errorView, slotView, type BannerView } from "./view";

interface Props {
  me: User;
  users: User[];
  assignments: Assignment[];
  onServerTime: (t: Date | null) => void;
}

/** Экран студента — design/screens/student.html. Данные — только из API. */
export function Student({ me, users, assignments, onServerTime }: Props) {
  const [windows, setWindows] = useState<Window[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [serverNow, setServerNow] = useState<Date | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [lost, setLost] = useState<string | null>(null);
  const [assignmentId, setAssignmentId] = useState<string>(assignments[0]?.id ?? "");
  const [formBanner, setFormBanner] = useState<{ view: BannerView; gotoId?: string } | null>(null);
  const [cardBanner, setCardBanner] = useState<{ id: string; view: BannerView } | null>(null);
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const [pending, setPending] = useState(false);
  const [highlight, setHighlight] = useState<string | null>(null);
  const cardRefs = useRef<Record<string, HTMLElement | null>>({});

  const hostName = useCallback((id: string) => users.find((u) => u.id === id)?.name ?? id, [users]);
  const title = useCallback((id: string) => assignments.find((a) => a.id === id)?.title ?? id, [assignments]);

  const reload = useCallback(async () => {
    // Сначала мои записи: их ответ несёт X-Server-Time, от него считаем «сегодня» (не от браузера).
    const my = await api.GET("/api/bookings/my");
    const now = serverTimeOf(my.response);
    setServerNow(now);
    onServerTime(now);
    if (my.data) setBookings(my.data);
    const today = now ? msDay(now) : null;
    if (!today) return;
    const w = await api.GET("/api/windows", { params: { query: { from: today, to: addDays(today, 7) } } });
    if (w.data) setWindows(w.data);
  }, [onServerTime]);

  useEffect(() => {
    // Загрузка с сервера — внешняя система; setState вызывается после await, не синхронно.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void reload();
  }, [reload]);

  const allSlots = useMemo(() => windows.flatMap((w) => w.slots.map((s) => ({ ...s, window: w }))), [windows]);
  const selectedSlot = allSlots.find((s) => s.id === selected) ?? null;
  const bookingBySlot = useMemo(() => new Map(bookings.filter((b) => b.status === "active").map((b) => [b.slotId, b])), [bookings]);

  async function book() {
    if (!selectedSlot || !assignmentId) return;
    setPending(true);
    setFormBanner(null);
    const { data, error, response } = await api.POST("/api/bookings", { body: { slotId: selectedSlot.id, assignmentId } });
    setPending(false);
    if (data) {
      setFormBanner({ view: bookedView(data, { assignmentTitle: title(data.assignmentId), host: hostName(selectedSlot.window.hostId) }) });
      setSelected(null);
      await reload();
      return;
    }
    const err = asApiError(error);
    const existing = bookings.find((b) => b.status === "active" && b.assignmentId === assignmentId) ?? null;
    const view = errorView(err.code, {
      place: "booking",
      slotStartsAt: selectedSlot.startsAt,
      assignmentTitle: title(assignmentId),
      existing,
      noShowCount: me.noShowCount,
    });
    setFormBanner({ view, gotoId: existing?.id });
    if (view.then === "mark-lost") {
      setLost(selectedSlot.id);
      setSelected(null);
    }
    if (view.then === "reload" || view.then === "mark-lost") await reload();
    if (response.status >= 500) console.warn("POST /api/bookings", response.status);
  }

  async function cancel(b: Booking) {
    setPending(true);
    const { error } = await api.POST("/api/bookings/{bookingId}/cancel", { params: { path: { bookingId: b.id } }, body: {} });
    setPending(false);
    setConfirmId(null);
    if (error) {
      const view = errorView(asApiError(error).code, { place: "cancel", host: hostName(windowOf(b)?.hostId ?? "") });
      setCardBanner({ id: b.id, view });
    } else {
      setCardBanner(null);
      // Баннер формы мог относиться к этой записи («сначала отмените запись на 15:30») — после отмены он лжёт.
      setFormBanner(null);
    }
    await reload();
  }

  const windowOf = (b: Booking) => windows.find((w) => w.id === b.windowId);

  function gotoBooking(id: string) {
    setHighlight(id);
    cardRefs.current[id]?.focus();
  }

  return (
    <main id="content" className="page">
      <div className="page__head">
        <h1>Запись на сдачу</h1>
        <p className="muted">Записаться и отменить запись можно не позже чем за 2 часа до начала слота.</p>
      </div>

      <div className="layout-2">
        <div className="stack-lg">
          {windows.length === 0 && <p className="muted">Открытых окон приёма на ближайшую неделю нет.</p>}
          {windows.map((w) =>
            w.status === "cancelled" ? (
              <section key={w.id} className="panel window--cancelled" aria-labelledby={`${w.id}-title`}>
                <div className="window-header">
                  <h2 id={`${w.id}-title`} className="window-header__date">{fmtDay(w.startsAt)}</h2>
                  <span className="window-header__time">{fmtTime(w.startsAt)}–{fmtTime(w.endsAt)}</span>
                  <span className="status-tag status-tag--danger">Окно отменено</span>
                  <span className="window-header__meta">Принимает {hostName(w.hostId)}</span>
                </div>
                <p className="muted" style={{ marginTop: "var(--space-3)" }}>
                  Записи в этом окне отменены и неявками не считаются.
                </p>
              </section>
            ) : (
              <section key={w.id} className="panel" aria-labelledby={`${w.id}-title`} data-testid={`window-${w.id}`}>
                <div className="window-header">
                  <h2 id={`${w.id}-title`} className="window-header__date">{fmtDay(w.startsAt)}</h2>
                  <span className="window-header__time">{fmtTime(w.startsAt)}–{fmtTime(w.endsAt)}</span>
                  <span className="window-header__meta">
                    Принимает {hostName(w.hostId)} · слоты по {w.slotMinutes} минут
                  </span>
                  <span className="window-header__stats">
                    свободно {w.slots.filter((s) => !s.taken && s.bookable).length} из {w.slots.length}
                  </span>
                </div>
                <fieldset className="slot-grid">
                  <legend className="visually-hidden">
                    Слоты окна {fmtDay(w.startsAt)}, {fmtTime(w.startsAt)}–{fmtTime(w.endsAt)}
                  </legend>
                  <div className="slot-grid__items">
                    {w.slots.map((s) => {
                      const mineB = bookingBySlot.get(s.id);
                      const v = slotView(s, { selectedId: selected, lostId: lost, mineTitle: mineB ? shortTitle(title(mineB.assignmentId)) : null });
                      const cls = v.variant === "selected" ? "free" : v.variant === "lost" ? "taken slot--error" : v.variant;
                      return (
                        <label key={s.id} className={`slot slot--${cls}`} data-testid={`slot-${s.id}`} data-variant={v.variant}>
                          <input
                            type="radio"
                            name="slot"
                            value={s.id}
                            disabled={!v.selectable}
                            checked={selected === s.id}
                            onChange={() => {
                              setSelected(s.id);
                              setLost(null);
                              setFormBanner(null);
                            }}
                          />
                          <span className="slot__face">
                            <span className="slot__time">{fmtTime(s.startsAt)}</span>
                            <span className="slot__label">
                              {v.variant === "closed" && <Icon id="lock" />}
                              {v.variant === "mine" && <Icon id="check" />}
                              {v.label}
                            </span>
                          </span>
                        </label>
                      );
                    })}
                  </div>
                  <div className="slot-legend" aria-hidden="true">
                    <span><i style={{ background: "var(--slot-free-bg)", boxShadow: "inset 0 0 0 1px var(--slot-free-border)" }} />Свободен</span>
                    <span><i style={{ background: "var(--slot-taken-bg)", boxShadow: "inset 0 0 0 1px var(--slot-taken-border)" }} />Занят</span>
                    <span><i style={{ background: "var(--slot-mine-bg)", boxShadow: "inset 0 0 0 2px var(--slot-mine-border)" }} />Ваша запись</span>
                    <span><i style={{ background: "var(--slot-closed-bg)", boxShadow: "inset 0 0 0 1px var(--border)" }} />Меньше 2 часов до начала</span>
                  </div>
                </fieldset>
              </section>
            ),
          )}
        </div>

        <aside className="stack-lg" aria-label="Запись и мои записи">
          <form
            className="panel panel--raised stack"
            aria-labelledby="form-title"
            onSubmit={(e) => {
              e.preventDefault();
              void book();
            }}
          >
            <h2 id="form-title" className="panel__title">Новая запись</h2>
            {formBanner && (
              <Banner view={formBanner.view} id="booking-error">
                {formBanner.view.then === "goto-booking" && formBanner.gotoId && (
                  <button type="button" className="btn btn--secondary" onClick={() => gotoBooking(formBanner.gotoId!)}>
                    Перейти к записи на {fmtTime(bookings.find((b) => b.id === formBanner.gotoId)?.startsAt ?? "")}
                  </button>
                )}
              </Banner>
            )}
            <div className="field">
              <span className="small" style={{ fontWeight: 600 }}>Слот</span>
              {selectedSlot ? (
                <p>
                  <span className="num" style={{ fontSize: "var(--text-lg)", fontWeight: 600 }}>
                    {fmtTime(selectedSlot.startsAt)}–{fmtTime(selectedSlot.endsAt)}
                  </span>{" "}
                  · {fmtDay(selectedSlot.startsAt).toLowerCase()}
                </p>
              ) : (
                <p className="muted">Выберите свободный слот в сетке.</p>
              )}
            </div>
            <div className="field">
              <label htmlFor="assignment">Задание</label>
              <select id="assignment" value={assignmentId} onChange={(e) => setAssignmentId(e.target.value)}>
                {assignments.map((a) => (
                  <option key={a.id} value={a.id}>{a.title}</option>
                ))}
              </select>
            </div>
            <button className={`btn btn--primary btn--block${pending ? " btn--pending" : ""}`} type="submit" disabled={!selectedSlot || pending}>
              {pending && <span className="spinner" aria-hidden="true" />}
              {selectedSlot ? `Записаться на ${fmtTime(selectedSlot.startsAt)}` : "Записаться"}
            </button>
          </form>

          <section aria-labelledby="my-title" className="stack">
            <h2 id="my-title">Мои записи</h2>
            {bookings.length === 0 && <p className="muted">Записей пока нет.</p>}
            {bookings.map((b) => {
              const w = windowOf(b);
              const host = hostName(w?.hostId ?? "");
              const v = bookingView(b, { serverNow, host, noShowCount: me.noShowCount });
              const why = `${b.id}-why`;
              return (
                <article
                  key={b.id}
                  id={b.id}
                  ref={(el) => {
                    cardRefs.current[b.id] = el;
                  }}
                  tabIndex={-1}
                  className={`booking${v.variant === "cancelled" ? " booking--cancelled" : ""}${highlight === b.id ? " booking--highlight" : ""}`}
                  aria-labelledby={`${b.id}-what`}
                  data-testid={`booking-${b.id}`}
                  data-variant={v.variant}
                >
                  <div className="booking__top">
                    <div>
                      <p className="booking__when">{fmtDayShort(b.startsAt)} · {fmtTime(b.startsAt)}</p>
                      <p className="booking__what" id={`${b.id}-what`}>{title(b.assignmentId)}</p>
                      {v.variant !== "cancelled" && <p className="booking__meta">Принимает {host}</p>}
                    </div>
                    <span className={`status-tag status-tag--${v.tag.tone}`}>{v.tag.text}</span>
                  </div>
                  {cardBanner?.id === b.id && <Banner view={cardBanner.view} />}
                  {v.note && (
                    <p className="booking__note" id={why}>
                      <Icon id={v.variant === "active" ? "clock" : v.variant === "cancelled" ? "x" : "lock"} />
                      {v.note}
                    </p>
                  )}
                  {(v.variant === "active" || v.variant === "active-late") &&
                    (confirmId === b.id ? (
                      <div className="booking__confirm">
                        <span>Отменить запись на {fmtTime(b.startsAt)}?</span>
                        <button type="button" className="btn btn--danger-quiet" disabled={pending} onClick={() => void cancel(b)}>
                          Да, отменить
                        </button>
                        <button type="button" className="btn btn--secondary" onClick={() => setConfirmId(null)}>
                          Оставить
                        </button>
                      </div>
                    ) : (
                      <div>
                        <button
                          type="button"
                          className={v.canCancel ? "btn btn--danger-quiet" : "btn"}
                          aria-disabled={!v.canCancel}
                          aria-describedby={v.canCancel ? undefined : why}
                          onClick={() => v.canCancel && setConfirmId(b.id)}
                        >
                          Отменить запись
                        </button>
                      </div>
                    ))}
                </article>
              );
            })}
          </section>
        </aside>
      </div>
    </main>
  );
}

/** «Лабораторная 2» → «Лаб. 2», «ДЗ-3. Интерполяция» → «ДЗ-3» — подпись в узком слоте, как в прототипе. */
export function shortTitle(t: string): string {
  const dz = /^(ДЗ-\d+)/.exec(t);
  if (dz) return dz[1];
  return t.replace(/^Лабораторная/, "Лаб.");
}
