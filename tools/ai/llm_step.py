#!/usr/bin/env python3
"""Один AI-шаг CI: промпт + контекст → OpenAI-совместимая модель → JSON по схеме → Markdown.

Правила шага (см. docs/process/WORKFLOW.md):
* Провайдер любой OpenAI-совместимый: OPENAI_BASE_URL, OPENAI_API_KEY, AI_MODEL.
* Нет ключа — шаг пропускается с кодом 0 и честной строкой в выводе.
* Ошибка провайдера (429, 5xx, таймаут) не роняет CI: в выводе видна причина.
* Ответ модели — данные, а не команды. Он обязан пройти JSON-схему; невалидный ответ
  отклоняется и не публикуется. Пункт без цитаты-доказательства отбрасывается.
* Каждый вызов сохраняется как артефакт: вход, ответ, токены, статус.

Запуск:
  python3 tools/ai/llm_step.py --task review --context ctx.md --out out.md --artifacts .ai/review
Только стандартная библиотека Python.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
TASKS = {
    "review": ("prompts/review.md", "schemas/review.json", "render_review"),
    "docs-drift": ("prompts/docs_drift.md", "schemas/docs_drift.json", "render_findings"),
    "release-notes": ("prompts/release_notes.md", "schemas/release_notes.json", "render_release"),
    "triage": ("prompts/triage.md", "schemas/triage.json", "render_triage"),
}
MAX_CONTEXT_CHARS = int(os.environ.get("AI_MAX_CONTEXT_CHARS", "120000"))
MARKER = {
    "review": "<!-- ai-step:review -->",
    "docs-drift": "<!-- ai-step:docs-drift -->",
    "release-notes": "<!-- ai-step:release-notes -->",
    "triage": "<!-- ai-step:triage -->",
}


# ---------------------------------------------------------------- JSON Schema (подмножество)
def validate(value, schema, path="$"):
    """Минимальная проверка по JSON Schema: type, required, properties,
    additionalProperties=false, enum, items, minItems/maxItems, minLength/maxLength."""
    errors = []
    t = schema.get("type")
    types = t if isinstance(t, list) else [t] if t else []
    pytypes = {
        "object": dict, "array": list, "string": str, "boolean": bool,
        "integer": int, "number": (int, float), "null": type(None),
    }
    if types and not any(
        isinstance(value, pytypes[x]) and not (x in ("integer", "number") and isinstance(value, bool))
        for x in types
    ):
        return [f"{path}: ожидался тип {t}, получено {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: значение {value!r} не из {schema['enum']}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: строка короче {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: строка длиннее {schema['maxLength']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: элементов меньше {schema['minItems']}")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: элементов больше {schema['maxItems']}")
        for i, item in enumerate(value):
            errors += validate(item, schema.get("items", {}), f"{path}[{i}]")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: нет обязательного поля {key!r}")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}: лишнее поле {key!r}")
        for key, sub in props.items():
            if key in value:
                errors += validate(value[key], sub, f"{path}.{key}")
    return errors


# ---------------------------------------------------------------- провайдер
def call_provider(messages, model, base_url, api_key, timeout=180, schema=None):
    body = {"model": model, "messages": messages, "response_format": {"type": "json_object"}}
    if schema is not None:  # AI_STRUCTURED=1: провайдер сам держит форму ответа (Ollama, OpenAI)
        body["response_format"] = {"type": "json_schema",
                                   "json_schema": {"name": "answer", "schema": schema, "strict": False}}
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        return {"ok": False, "status": e.code, "error": e.read().decode("utf-8", "replace")[:2000],
                "seconds": round(time.time() - t0, 1)}
    except Exception as e:  # сеть, таймаут
        return {"ok": False, "status": None, "error": repr(e), "seconds": round(time.time() - t0, 1)}
    try:
        data = json.loads(raw)
        text = data["choices"][0]["message"]["content"]
    except Exception:
        return {"ok": False, "status": status, "error": f"ответ не в формате Chat Completions: {raw[:500]}",
                "seconds": round(time.time() - t0, 1)}
    return {"ok": True, "status": status, "text": text, "usage": data.get("usage", {}),
            "model": data.get("model", model), "seconds": round(time.time() - t0, 1)}


# ---------------------------------------------------------------- рендеринг
def _who(meta):
    return f"_AI-шаг `{meta['task']}` · модель `{meta['model']}` · черновик для человека, не решение._"


def render_review(d, meta):
    icon = {"ok": "Замечаний, блокирующих слияние, не найдено",
            "changes_requested": "Есть замечания, которые стоит исправить до слияния",
            "needs_human": "Нужно решение человека"}[d["verdict"]]
    out = [MARKER["review"], f"### AI-ревью: {icon}", "", _who(meta), "", d["summary"], ""]
    if d["findings"]:
        out += ["| Серьёзность | Где | Что | Основание |", "|---|---|---|---|"]
        for f in d["findings"]:
            where = f"`{f['file']}`" + (f":{f['line']}" if f.get("line") else "")
            what = f["problem"].replace("|", "\\|") + "<br>Цитата: «" + f["evidence"].replace("|", "\\|") + "»"
            if f.get("suggestion"):
                what += "<br>Предложение: " + f["suggestion"].replace("|", "\\|")
            out.append(f"| {f['severity']} | {where} | {what} | {f['basis']} |")
        out.append("")
    if d.get("not_checked"):
        out += ["**Не проверялось:** " + "; ".join(d["not_checked"]), ""]
    return "\n".join(out)


def render_findings(d, meta):
    out = [MARKER["docs-drift"], "### Расхождения документации (AI-часть)", "", _who(meta), "", d["summary"], ""]
    for f in d["findings"]:
        out.append(f"- **{f['file']}** — {f['problem']} Цитата: «{f['evidence']}». Источник: {f['basis']}.")
    return "\n".join(out) + "\n"


def render_release(d, meta):
    out = [MARKER["release-notes"], f"## {d['title']}", "", d["intro"], ""]
    for sec in d["sections"]:
        out.append(f"### {sec['heading']}")
        out += [f"- {item}" for item in sec["items"]]
        out.append("")
    if d.get("known_limitations"):
        out += ["### Ограничения", *[f"- {x}" for x in d["known_limitations"]], ""]
    out += ["---", _who(meta)]
    return "\n".join(out) + "\n"


def render_triage(d, meta):
    out = [MARKER["triage"], "### Уточняющие вопросы (AI-черновик)", "", _who(meta), ""]
    out += [f"{i}. {q}" for i, q in enumerate(d["questions"], 1)]
    if d.get("regulation_refs"):
        out += ["", "Связанные пункты регламента: " + ", ".join(d["regulation_refs"])]
    return "\n".join(out) + "\n"


def _norm(s: str) -> str:
    return " ".join(s.replace('\\"', '"').split())


def drop_unsupported(d, task, context):
    """Пункт без цитаты или с цитатой, которой нет во входе, не публикуется.

    Это правило кода, а не просьба к модели: выдуманная «цитата» отсекается сравнением
    с контекстом (пробелы нормализуются, ведущие +/- диффа игнорируются)."""
    if task not in ("review", "docs-drift"):
        return d, 0
    haystack = _norm("\n".join(line[1:] if line[:1] in "+- " else line for line in context.splitlines()))
    haystack_raw = _norm(context)

    def supported(f):
        ev = f.get("evidence", "")
        if not ev.strip():
            return False
        lines = [_norm(x) for x in ev.splitlines() if x.strip()]
        return all(x in haystack or x in haystack_raw for x in lines)

    kept = [f for f in d["findings"] if supported(f)]
    dropped = len(d["findings"]) - len(kept)
    d = {**d, "findings": kept}
    if dropped and not kept and d.get("verdict") == "changes_requested":
        # вердикт держался только на неподтверждённых пунктах — решает человек
        d["verdict"] = "needs_human"
    return d, dropped


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, choices=sorted(TASKS))
    ap.add_argument("--context", required=True, help="файл с контекстом (собирает tools/ai/context.py)")
    ap.add_argument("--out", required=True, help="Markdown для комментария, релиза или summary")
    ap.add_argument("--artifacts", required=True, help="каталог для входа, ответа и статуса")
    ap.add_argument("--response", help="готовый JSON-ответ (replay или ручное выполнение); провайдер не вызывается")
    ap.add_argument("--responder", default=None, help="кто выполнил шаг при --response")
    args = ap.parse_args()

    prompt_rel, schema_rel, renderer = TASKS[args.task]
    prompt = (HERE / prompt_rel).read_text(encoding="utf-8")
    schema = json.loads((HERE / schema_rel).read_text(encoding="utf-8"))
    context = pathlib.Path(args.context).read_text(encoding="utf-8")
    truncated = len(context) > MAX_CONTEXT_CHARS
    if truncated:
        context = context[:MAX_CONTEXT_CHARS] + "\n\n[КОНТЕКСТ ОБРЕЗАН: превышен AI_MAX_CONTEXT_CHARS]\n"

    art = pathlib.Path(args.artifacts)
    art.mkdir(parents=True, exist_ok=True)
    messages = [{"role": "system", "content": prompt}, {"role": "user", "content": context}]
    (art / "request.json").write_text(json.dumps({"messages": messages}, ensure_ascii=False, indent=1), "utf-8")
    model = os.environ.get("AI_MODEL", "gpt-5.4-mini")
    status = {"task": args.task, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "model": model, "context_chars": len(context), "context_truncated": truncated}
    out = pathlib.Path(args.out)

    def finish(state, text, code=0):
        status["state"] = state
        (art / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), "utf-8")
        out.write_text(text, encoding="utf-8")
        print(f"[ai-step {args.task}] {state}")
        sys.exit(code)

    if args.response:
        raw_text = pathlib.Path(args.response).read_text(encoding="utf-8")
        status["model"] = model = args.responder or "replay"
        status["source"] = "replay/manual"
    else:
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not api_key:
            finish("skipped", f"{MARKER[args.task]}\n_AI-шаг `{args.task}` пропущен: нет ключа "
                   "(секреты OPENAI_API_KEY, OPENAI_BASE_URL, AI_MODEL не заданы). "
                   "Детерминированные проверки выше выполнены._\n")
        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        structured = os.environ.get("AI_STRUCTURED", "").strip() in ("1", "true", "yes")
        status["structured"] = structured
        res = call_provider(messages, model, base_url, api_key, timeout=int(os.environ.get("AI_TIMEOUT", "180")),
                            schema=schema if structured else None)
        status.update({k: res.get(k) for k in ("status", "seconds", "usage")})
        (art / "response.raw.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
        if not res["ok"]:
            reason = res["error"]
            try:  # OpenAI-совместимая ошибка: {"error": {"message", "code"}}
                err = json.loads(reason)["error"]
                reason = f"{err.get('code') or err.get('type')}: {err.get('message')}"
            except Exception:
                reason = " ".join(reason.split())
            status["error"] = reason[:300]
            finish("provider_error", f"{MARKER[args.task]}\n_AI-шаг `{args.task}` не выполнен: провайдер ответил "
                   f"`{res['status']}` — {reason[:300]}. Детерминированные проверки выполнены; "
                   "AI-шаг слияние не блокирует._\n")
        raw_text = res["text"]
        status["model"] = model = res["model"]

    (art / "response.txt").write_text(raw_text, encoding="utf-8")
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as e:
        status["errors"] = [f"не JSON: {e}"]
        finish("rejected", f"{MARKER[args.task]}\n_AI-шаг `{args.task}`: ответ модели не JSON — отклонён, "
               "не опубликован. Ответ сохранён в артефактах._\n")
    errors = validate(data, schema)
    if errors:
        status["errors"] = errors[:20]
        finish("rejected", f"{MARKER[args.task]}\n_AI-шаг `{args.task}`: ответ модели не прошёл схему "
               f"`{schema_rel}` ({len(errors)} ошибок, первая: {errors[0]}) — отклонён, не опубликован._\n")
    data, dropped = drop_unsupported(data, args.task, context)
    status["dropped_without_evidence"] = dropped
    text = globals()[renderer](data, {"task": args.task, "model": model})
    if dropped:
        text += f"\n_Отброшено пунктов без цитаты или с цитатой, которой нет во входе: {dropped}._\n"
    if truncated:
        text += (f"\n_Контекст обрезан до {MAX_CONTEXT_CHARS} символов: ревью неполное, "
                 "часть спецификаций или регламента модель не видела._\n")
    finish("published", text)


if __name__ == "__main__":
    main()
