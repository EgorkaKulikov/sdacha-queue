import { useCallback, useEffect, useMemo, useState } from "react";
import { api, asApiError, serverTimeOf, type DayEntry, type User } from "./api/client";
import { fmtDay, fmtTime, msDay } from "./format";
import { Banner, Icon } from "./ui";
import { dayRowView, errorView, type BannerView } from "./view";

interface Props {
  me: User;
  users: User[];
  onServerTime: (t: Date | null) => void;
}

/** Список на день — design/screens/teacher-day.html. */
export function TeacherDay({ me, users, onServerTime }: Props) {
  const [day, setDay] = useState<string | null>(null);
  const [entries, setEntries] = useState<DayEntry[]>([]);
  const [serverNow, setServerNow] = useState<Date | null>(null);
  const [banner, setBanner] = useState<BannerView | null>(null);
  const [reasonFor, setReasonFor] = useState<string | null>(null);
  const [reason, setReason] = useState("");
  const [reasonError, setReasonError] = useState<string | null>(null);

  const hostName = useCallback((id: string) => users.find((u) => u.id === id)?.name ?? id, [users]);

  const load = useCallback(
    async (d: string | null) => {
      // Первый запрос без даты нельзя: дату по умолчанию берём из X-Server-Time ответа /api/bookings/my.
      // После setDay эффект перезапустится с датой — второй раз список не грузим.
      if (!d) {
        const probe = await api.GET("/api/bookings/my");
        const now = serverTimeOf(probe.response);
        if (now) setDay(msDay(now));
        return;
      }
      const { data, response } = await api.GET("/api/schedule/day", { params: { query: { date: d } } });
      const now = serverTimeOf(response);
      setServerNow(now);
      onServerTime(now);
      if (data) setEntries(data.entries);
    },
    [onServerTime],
  );

  useEffect(() => {
    // Загрузка с сервера — внешняя система; setState вызывается после await, не синхронно.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load(day);
  }, [load, day]);

  const groups = useMemo(() => {
    const m = new Map<string, DayEntry[]>();
    for (const e of entries) m.set(e.windowId, [...(m.get(e.windowId) ?? []), e]);
    return [...m.entries()];
  }, [entries]);

  async function mark(e: DayEntry, attendance: "attended" | "no_show") {
    if (!e.booking) return;
    const { error } = await api.PUT("/api/bookings/{bookingId}/attendance", {
      params: { path: { bookingId: e.booking.id } },
      body: { attendance },
    });
    setBanner(error ? errorView(asApiError(error).code, { place: "attendance", slotStartsAt: e.startsAt }) : null);
    await load(day);
  }

  async function cancel(e: DayEntry) {
    if (!e.booking) return;
    const { error } = await api.POST("/api/bookings/{bookingId}/cancel", {
      params: { path: { bookingId: e.booking.id } },
      body: { reason },
    });
    if (error) {
      const err = asApiError(error);
      if (err.code === "REASON_REQUIRED") {
        setReasonError("Укажите причину — её увидит студент.");
        return;
      }
      setBanner(errorView(err.code, { place: "cancel" }));
    }
    setReasonFor(null);
    setReason("");
    setReasonError(null);
    await load(day);
  }

  return (
    <main id="content" className="page">
      <div className="page__head">
        <h1>Список на день</h1>
        <div className="field" style={{ gridAutoFlow: "column", alignItems: "center", gap: "var(--space-3)" }}>
          <label htmlFor="day">Дата</label>
          <input id="day" type="date" value={day ?? ""} onChange={(ev) => ev.target.value && setDay(ev.target.value)} />
        </div>
      </div>

      {banner && <Banner view={banner} />}
      {groups.length === 0 && <p className="muted">На этот день окон приёма нет.</p>}

      {groups.map(([windowId, rows]) => {
        const start = rows[0].startsAt;
        const end = rows[rows.length - 1].endsAt;
        const booked = rows.filter((r) => r.booking?.status === "active");
        const came = booked.filter((r) => r.booking?.attendance === "attended").length;
        const missed = booked.filter((r) => r.booking?.attendance === "no_show").length;
        return (
          <section key={windowId} className="stack" aria-labelledby={`${windowId}-title`} style={{ marginTop: "var(--space-6)" }}>
            <div className="window-header">
              <h2 id={`${windowId}-title`} className="window-header__date">{fmtDay(start)}</h2>
              <span className="window-header__time">{fmtTime(start)}–{fmtTime(end)}</span>
              <span className="window-header__meta">
                {rows[0].hostId === me.id ? "ваше окно" : `принимает ${hostName(rows[0].hostId)}`}
              </span>
              <span className="window-header__stats">
                записано {booked.length} · пришли {came} · не пришли {missed}
              </span>
            </div>
            <table className="day-table">
              <caption className="visually-hidden">Записи окна {fmtTime(start)}–{fmtTime(end)}</caption>
              <thead>
                <tr>
                  <th scope="col">Время</th>
                  <th scope="col">Студент</th>
                  <th scope="col">Задание</th>
                  <th scope="col">Статус</th>
                  <th scope="col">Явка</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((e) => {
                  const v = dayRowView(e, { role: me.role, serverNow });
                  const t = fmtTime(e.startsAt);
                  if (v.variant === "empty")
                    return (
                      <tr key={e.slotId} className="row--empty" data-testid={`row-${e.slotId}`} data-variant={v.variant}>
                        <th scope="row">{t}</th>
                        <td className="cell-who" colSpan={4}>Свободно</td>
                      </tr>
                    );
                  const att = e.booking?.attendance ?? null;
                  return (
                    <tr
                      key={e.slotId}
                      className={v.variant === "now" ? "row--now" : v.variant === "cancelled" ? "row--cancelled" : undefined}
                      data-testid={`row-${e.slotId}`}
                      data-variant={v.variant}
                    >
                      <th scope="row">{t}</th>
                      <td className="cell-who who">{e.studentName}</td>
                      <td className="cell-what">{e.assignmentTitle}</td>
                      <td className="cell-status">
                        {v.cancellable && me.role !== "student" ? (
                          reasonFor === e.slotId ? (
                            <form
                              className={`field${reasonError ? " field--error" : ""}`}
                              onSubmit={(ev) => {
                                ev.preventDefault();
                                void cancel(e);
                              }}
                            >
                              <label htmlFor={`reason-${e.slotId}`} className="small">Причина отмены</label>
                              <input
                                id={`reason-${e.slotId}`}
                                value={reason}
                                autoFocus
                                aria-describedby={reasonError ? `reason-err-${e.slotId}` : undefined}
                                onChange={(ev) => setReason(ev.target.value)}
                              />
                              {reasonError && <span className="field__error" id={`reason-err-${e.slotId}`}>{reasonError}</span>}
                              <button className="btn btn--danger-quiet" type="submit">Отменить запись</button>
                            </form>
                          ) : (
                            <button
                              className="btn btn--secondary"
                              type="button"
                              style={{ minHeight: 36, fontSize: "var(--text-sm)" }}
                              onClick={() => {
                                setReasonFor(e.slotId);
                                setReasonError(null);
                              }}
                            >
                              Отменить…
                            </button>
                          )
                        ) : v.variant === "cancelled" ? (
                          <>
                            <span className="status-tag status-tag--muted">Отменена</span> <span className="small muted">{v.hint}</span>
                          </>
                        ) : (
                          <span className="muted">{v.status}</span>
                        )}
                      </td>
                      <td className="cell-att">
                        {v.variant === "upcoming" ? (
                          <span className="small muted">
                            <Icon id="lock" /> {v.hint}
                          </span>
                        ) : v.variant === "cancelled" ? null : (
                          <div
                            className="seg"
                            role="radiogroup"
                            aria-label={`Явка: ${e.studentName}, ${t}`}
                            title={v.hint ?? undefined}
                          >
                            <label>
                              <input
                                type="radio"
                                name={`att-${e.slotId}`}
                                value="attended"
                                checked={att === "attended"}
                                disabled={!v.markable}
                                onChange={() => void mark(e, "attended")}
                              />
                              <span><Icon id="check" />Пришёл</span>
                            </label>
                            <label>
                              <input
                                type="radio"
                                name={`att-${e.slotId}`}
                                value="no_show"
                                checked={att === "no_show"}
                                disabled={!v.markable}
                                onChange={() => void mark(e, "no_show")}
                              />
                              <span><Icon id="x" />Не пришёл</span>
                            </label>
                          </div>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </section>
        );
      })}
    </main>
  );
}
