# Frontend «Очереди на сдачу»

Vite + React + TypeScript. Типы API генерируются из `../api/openapi.yaml` (`openapi-typescript` →
`src/api/schema.d.ts`), запросы — `openapi-fetch`. Стили — `../design/tokens.css` и
`../design/components.css` без копий и без своих цветов. Варианты компонентов выбираются по
`../design/state-map.md` (код — `src/view.ts`, тесты — `src/view.test.ts`).

## Запуск

```sh
# 1. backend с демо-данными и фиксированными часами (из backend/)
cd ../backend && uv sync
SDACHA_DB=demo.db SDACHA_NOW=2026-12-03T10:30:00Z uv run uvicorn app.main:app_factory --factory --port 8000

# 2. frontend (из frontend/, в другом терминале)
npm ci
npm run dev            # http://localhost:5173, /api проксируется на 127.0.0.1:8000
```

Демо-данные создаются при пустой базе; чтобы начать заново, удалите `backend/demo.db`. Другой адрес
backend — `SDACHA_BACKEND=http://127.0.0.1:8001 npm run dev`.

## Проверки

| Команда | Что проверяет |
|---|---|
| `npm run gen && git diff --exit-code src/api` | клиент совпадает с контрактом |
| `npm run typecheck` | код соответствует сгенерированным типам |
| `npm run lint` | eslint; ручные типы API (`interface Slot` и т. п.) запрещены правилом |
| `npm test` | vitest: строки `state-map.md` → вариант компонента |
| `npx playwright install chromium && npm run e2e` | e2e: свой backend на 8010 с `SDACHA_NOW`, настоящий UI и HTTP |

## Правила

- Право на запись и отмену — только флаги сервера `bookable` / `cancellable`. Время на экране и
  «слот начался» — по заголовку `X-Server-Time`, не по часам браузера (REG-QUEUE-2 §1.2).
- Тексты отказов — из `state-map.md` §4 по `Error.code`, не из `message` сервера.
- Контракт поменялся → `npm run gen` → `npm run typecheck` покажет, что поправить.
