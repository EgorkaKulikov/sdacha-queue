/**
 * Сквозные сценарии: настоящий UI → настоящий HTTP → настоящий backend с фиксированными часами
 * (SERVER_NOW = 13:30 МСК 3 декабря). Демо-данные backend: окна на 4 декабря; свои окна на
 * «сегодня» тест создаёт через API, как преподаватель.
 */
import { expect, test, type APIRequestContext, type Page } from "@playwright/test";

const API = "http://127.0.0.1:8010";
const SHOTS = "../../case-log/06-frontend/png";

async function asTeacher(request: APIRequestContext, path: string, data: unknown) {
  const r = await request.post(`${API}${path}`, { data, headers: { "X-User-Id": "u-te-1" } });
  expect(r.ok(), `${path}: ${r.status()} ${await r.text()}`).toBeTruthy();
  return r.json();
}

async function login(page: Page, name: string) {
  await page.goto("/");
  await page.getByRole("button", { name: new RegExp(`^${name} ·`) }).click();
}

test("студент: запись, отказ «уже записан на задание», отмена", async ({ page, request }) => {
  // Окно «сегодня» 15:00–16:00 МСК: при 13:30 слот 15:00 закрыт (1,5 ч), 15:30 — ровно 2 ч, открыт (§3.4).
  const today = await asTeacher(request, "/api/windows", {
    startsAt: "2026-12-03T12:00:00Z",
    endsAt: "2026-12-03T13:00:00Z",
    slotMinutes: 30,
    hostId: "u-as-1",
  });

  await login(page, "Анна Смирнова");
  await expect(page.getByTestId("server-time")).toContainText("13:30");

  // Флаги сервера на экране: закрыт / ровно на границе — открыт.
  await expect(page.getByTestId(`slot-${today.id}-1500`)).toHaveAttribute("data-variant", "closed");
  await expect(page.getByTestId(`slot-${today.id}-1530`)).toHaveAttribute("data-variant", "free");

  // 1. Запись на 4 декабря 15:30, ДЗ-3.
  await page.getByTestId("slot-w-1-1530").click();
  await page.getByLabel("Задание").selectOption({ label: "ДЗ-3. Интерполяция" });
  const created = page.waitForResponse((r) => r.url().endsWith("/api/bookings") && r.request().method() === "POST");
  await page.getByRole("button", { name: "Записаться на 15:30" }).click();
  const ok = await created;
  expect(ok.status()).toBe(201);
  expect(ok.request().headers()["x-user-id"]).toBe("u-st-1");
  const booking = await ok.json();
  await expect(page.getByTestId("banner")).toContainText("Вы записаны");
  await expect(page.getByTestId("slot-w-1-1530")).toHaveAttribute("data-variant", "mine");
  await expect(page.getByTestId(`booking-${booking.id}`)).toHaveAttribute("data-variant", "active");

  // 2. Второй слот на то же задание → 409 ASSIGNMENT_ALREADY_BOOKED (§3.2).
  await page.getByTestId("slot-w-1-1600").click();
  await page.getByLabel("Задание").selectOption({ label: "ДЗ-3. Интерполяция" });
  const refused = page.waitForResponse((r) => r.url().endsWith("/api/bookings") && r.request().method() === "POST");
  await page.getByRole("button", { name: "Записаться на 16:00" }).click();
  const no = await refused;
  expect(no.status()).toBe(409);
  expect((await no.json()).code).toBe("ASSIGNMENT_ALREADY_BOOKED");
  const banner = page.getByTestId("banner");
  await expect(banner).toContainText("На «ДЗ-3. Интерполяция» вы уже записаны");
  await expect(banner).toContainText("ASSIGNMENT_ALREADY_BOOKED · регламент §3.2");
  await page.screenshot({ path: `${SHOTS}/student-409.png`, fullPage: true, animations: "disabled" });

  // «Перейти к записи» переводит фокус на карточку существующей записи.
  await banner.getByRole("button", { name: "Перейти к записи на 15:30" }).click();
  const card = page.getByTestId(`booking-${booking.id}`);
  await expect(card).toBeFocused();

  // 3. Отмена через подтверждение в карточке.
  await card.getByRole("button", { name: "Отменить запись" }).click();
  const cancelled = page.waitForResponse((r) => r.url().endsWith(`/api/bookings/${booking.id}/cancel`));
  await card.getByRole("button", { name: "Да, отменить" }).click();
  expect((await cancelled).status()).toBe(200);
  await expect(card).toHaveAttribute("data-variant", "cancelled");
  await expect(card).toContainText("Вы отменили запись");
  await expect(page.getByTestId("slot-w-1-1530")).toHaveAttribute("data-variant", "free");
  // Баннер «сначала отмените запись на 15:30» после отмены устарел и должен исчезнуть.
  await expect(page.getByTestId("banner")).toHaveCount(0);
  // Теперь та же запись на 16:00 проходит.
  const again = page.waitForResponse((r) => r.url().endsWith("/api/bookings") && r.request().method() === "POST");
  await page.getByRole("button", { name: "Записаться на 16:00" }).click();
  expect((await again).status()).toBe(201);
  await expect(page.getByTestId("slot-w-1-1600")).toHaveAttribute("data-variant", "mine");
  await page.screenshot({ path: `${SHOTS}/student-after-cancel.png`, fullPage: true, animations: "disabled" });
});

test("преподаватель: отметка неявки в списке на день", async ({ page, request }) => {
  // Окно «сегодня» 13:00–14:00 МСК, принимает сам преподаватель; записывает студентов он же
  // (запись через преподавателя — без порога 2 часа, §3.4).
  const w = await asTeacher(request, "/api/windows", {
    startsAt: "2026-12-03T10:00:00Z",
    endsAt: "2026-12-03T11:00:00Z",
    slotMinutes: 15,
    hostId: "u-te-1",
  });
  await asTeacher(request, "/api/bookings", { slotId: `${w.id}-1300`, assignmentId: "hw-1", studentId: "u-st-1" });
  await asTeacher(request, "/api/bookings", { slotId: `${w.id}-1315`, assignmentId: "lab-1", studentId: "u-st-3" });
  await asTeacher(request, "/api/bookings", { slotId: `${w.id}-1330`, assignmentId: "hw-2", studentId: "u-st-2" });

  await login(page, "Егор Куликов");
  await expect(page.getByRole("heading", { name: "Список на день" })).toBeVisible();
  await expect(page.getByLabel("Дата")).toHaveValue("2026-12-03");

  const row = page.getByTestId(`row-${w.id}-1315`);
  await expect(row).toHaveAttribute("data-variant", "due");
  await expect(page.getByTestId(`row-${w.id}-1330`)).toHaveAttribute("data-variant", "now");
  await expect(page.getByTestId(`row-${w.id}-1345`)).toHaveAttribute("data-variant", "empty");

  const put = page.waitForResponse((r) => r.url().includes("/attendance") && r.request().method() === "PUT");
  // Прозрачный input сегмента лежит поверх подписи (design/components.css .seg input) — клик пользователя
  // попадает в него. Так же делаем и в тесте: радиокнопка по доступному имени.
  await row.getByRole("radio", { name: "Не пришёл" }).click();
  const res = await put;
  expect(res.status()).toBe(200);
  expect(res.request().postDataJSON()).toEqual({ attendance: "no_show" });
  expect((await res.json()).attendance).toBe("no_show");
  await expect(row.getByRole("radio", { name: "Не пришёл" })).toBeChecked();
  await expect(page.locator("section", { has: row }).getByText(/не пришли 1/)).toBeVisible();
  await page.screenshot({ path: `${SHOTS}/teacher-no-show.png`, fullPage: true, animations: "disabled" });
});
