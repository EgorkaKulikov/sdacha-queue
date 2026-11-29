/**
 * Клиент API — только из контракта: типы `schema.d.ts` генерирует `npm run gen`
 * (openapi-typescript из ../api/openapi.yaml), запросы делает openapi-fetch.
 * Ручных типов API в проекте нет (AGENTS.md).
 */
import createClient, { type Middleware } from "openapi-fetch";
import type { components, paths } from "./schema";

export type Schemas = components["schemas"];
export type User = Schemas["User"];
export type Assignment = Schemas["Assignment"];
export type Window = Schemas["Window"];
export type Slot = Schemas["Slot"];
export type Booking = Schemas["Booking"];
export type DayEntry = Schemas["DayEntry"];
export type ErrorCode = Schemas["ErrorCode"];
export type ApiError = Schemas["Error"];
export type Role = Schemas["Role"];

let currentUserId: string | null = null;

/** Учебный вход (D-12): текущий пользователь уходит заголовком `X-User-Id`. */
export function setCurrentUser(id: string | null): void {
  currentUserId = id;
}

const userHeader: Middleware = {
  onRequest({ request }) {
    if (currentUserId) request.headers.set("X-User-Id", currentUserId);
    return request;
  },
};

export const api = createClient<paths>({ baseUrl: "" });
api.use(userHeader);

/**
 * Момент, на который сервер вычислил `bookable`/`cancellable` (контракт 0.2.0, заголовок
 * `X-Server-Time`). Клиент не берёт время из браузера (REG-QUEUE-2 §1.2).
 */
export function serverTimeOf(response: Response): Date | null {
  const raw = response.headers.get("X-Server-Time");
  return raw ? new Date(raw) : null;
}

/** Тело ошибки по контракту или синтетический INTERNAL при сбое сети. */
export function asApiError(error: unknown): ApiError {
  if (error && typeof error === "object" && "code" in error) return error as ApiError;
  return { code: "INTERNAL", message: "Сервер не ответил" };
}
