# Backend «Очереди на сдачу»

FastAPI + SQLite. Форма обмена — `../api/openapi.yaml`, Pydantic-модели генерируются из него в `app/generated/` (руками не правим). Правила регламента REG-QUEUE-2 — в одном модуле `app/rules.py` со ссылками на §.

```sh
uv sync                                   # зависимости по uv.lock
sh scripts/gen.sh                         # модели из контракта
uv run pytest -q                          # сценарии OpenSpec, границы, гонка, schemathesis
uv run ruff check . && uv run ruff format --check .
SDACHA_DB=demo.db uv run uvicorn app.main:app_factory --factory --port 8000   # демо-данные при пустой БД
```

- Учебный вход — заголовок `X-User-Id` (`GET /api/users` даёт список).
- Время — только с сервера. `SDACHA_NOW=2026-12-03T12:00:00Z` фиксирует часы для демонстрации; в тестах часы подменяются (`app.clock.FixedClock`).
- `SDACHA_DEMO=0` — без демо-данных. `SDACHA_CORS` — разрешённые источники для frontend (по умолчанию Vite на 5173).

| Тесты | Что проверяют |
|---|---|
| `tests/test_spec_*.py` | по одному тесту на сценарий `openspec/specs/*`; имя = спецификация + требование + сценарий |
| `tests/test_boundaries.py` | пороги ровно на границе и на секунду раньше/позже; ожидания — числами из регламента |
| `tests/test_concurrency.py` | 4 одновременных записи на один слот через настоящий HTTP: ровно одна успешна |
| `tests/test_contract.py` | schemathesis по `api/openapi.yaml`: схема ответов, задокументированные статусы, 401 без входа |
