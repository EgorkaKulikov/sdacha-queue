/** Время на экране — МСК, в API — UTC (design/state-map.md, D-13). */
const TZ = "Europe/Moscow";

const hm = new Intl.DateTimeFormat("ru-RU", { timeZone: TZ, hour: "2-digit", minute: "2-digit" });
const dayLong = new Intl.DateTimeFormat("ru-RU", { timeZone: TZ, weekday: "short", day: "numeric", month: "long" });
const dayShort = new Intl.DateTimeFormat("ru-RU", { timeZone: TZ, weekday: "short", day: "numeric", month: "short" });
const isoDay = new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" });

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const asDate = (v: string | Date) => (typeof v === "string" ? new Date(v) : v);

/** «15:30» */
export const fmtTime = (v: string | Date) => hm.format(asDate(v));
/** «Чт, 3 декабря» */
export const fmtDay = (v: string | Date) => cap(dayLong.format(asDate(v)));
/** «Чт, 3 дек» */
export const fmtDayShort = (v: string | Date) => cap(dayShort.format(asDate(v)).replace(".", ""));
/** «2026-12-03» — календарный день по Москве, формат параметров `date`/`from`/`to`. */
export const msDay = (v: string | Date) => isoDay.format(asDate(v));

/** Сдвиг календарного дня (без привязки к часам браузера: считаем от строки ГГГГ-ММ-ДД). */
export function addDays(day: string, n: number): string {
  const d = new Date(`${day}T12:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}
