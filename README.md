# Очередь на сдачу

Учебный продукт курса «AI-driven разработка»: студенты записываются на сдачу домашних заданий и лабораторных к преподавателю и ассистентам. Сервис заменяет общую гугл-таблицу, где записи затирали друг друга, один студент занимал три слота, а неявки никто не учитывал.

Репозиторий проходит весь путь от идеи до релиза с AI-агентами. Каждый шаг оставляет артефакт, который проверяется машиной или человеком.

## Как устроен репозиторий

| Шаг | Артефакт | Чем проверяется |
|---|---|---|
| Идея | [`docs/product/idea.md`](docs/product/idea.md) — исходные слова владельца | — |
| Требования | [`docs/product/owner-decisions.md`](docs/product/owner-decisions.md) (решения D-NN; нумерация — по самому файлу, новое решение получает следующий свободный номер), [`docs/product/PRD.md`](docs/product/PRD.md), [`docs/product/glossary.md`](docs/product/glossary.md) | ревью владельца |
| Норма | регламент курса [`docs/reglament/`](docs/reglament/README.md): каталог редакций, действующая `REG-QUEUE-2`, архив и черновик | отбор по `status` и `effective_from` |
| Спецификация | OpenSpec [`openspec/specs/`](openspec/specs/): `windows`, `booking`, `attendance` | `openspec validate --strict` |
| Контракт | [`api/openapi.yaml`](api/openapi.yaml) — 12 операций, единый для backend и frontend | `redocly lint` |
| Трассировка | каждое требование и каждый код ошибки ссылаются на пункт регламента | `tools/check_refs.py` |
| Правила для агентов | [`AGENTS.md`](AGENTS.md) | — |

Дизайн-система, backend, frontend и CI появятся следующими шагами.

## Проверки

```sh
python3 tools/check_refs.py
npx -y @fission-ai/openspec@2.2.0 validate --all --strict
npx -y @redocly/cli@2.85.0 lint api/openapi.yaml
```

## Вызовы LLM

`tools/llm.py` — минимальный клиент для любого OpenAI-совместимого провайдера: `OPENAI_API_KEY` и при необходимости `OPENAI_BASE_URL` (OpenRouter, DeepSeek, локальный сервер и т. п.). Каждый вызов пишет полный запрос и ответ в `$LLM_LOG_DIR/raw/`, а строку с токенами и оценкой стоимости — в `$LLM_LOG_DIR/usage.jsonl`.

Код и идентификаторы — на английском, интерфейс и документация — на русском.
