# Оценка бота поддержки (evals)

Бот поддержки отвечает студентам по действующему регламенту (`docs/reglament/`) и справке (`docs/help/`).
Поиск — `tools/support/` (фильтр применимости → BM25 → порог отказа), без моделей и эмбеддингов.

```sh
uv run --python 3.12 --with pyyaml evals/run_retrieval.py          # таблица → evals/results/retrieval.md
uv run --python 3.12 --with pyyaml evals/run_retrieval.py --gate   # регрессионный гейт (как в CI)
python3 tools/support/ask.py "можно отменить запись за час?" --date 2026-12-01
python3 tools/support/ask.py "..." --llm --model <модель>          # с OPENAI_API_KEY / OPENAI_BASE_URL
```

| Файл | Что |
|---|---|
| `golden.yaml` | 48 вопросов: dev 19 (подбор порога), test 19, holdout 10 (дописан после первого прогона, ничего не подбиралось) |
| `gate.yaml` | пороги регрессии: текущие значения минус 5 п.п., утечка неприменимых редакций — 0 |
| `results/retrieval.md` | текущая таблица и разбор по каждому вопросу |
| `results/run1-*.md`, `run2-*.md` | прогоны до исправлений — для сравнения |
| `prompts/`, `answers.veai.jsonl`, `results/answers-grading.md` | генерация по 10 вопросам test и оценка по рубрике |

Ограничения: генератор и оценщик ответов — один и тот же агент; набор маленький (≈ ±15 п.п. на одну часть),
выводы — о направлении, а не о третьем знаке.
