"""Minimal OpenAI-compatible chat client with call logging.

Works with any provider that implements the OpenAI Chat Completions API:
set OPENAI_API_KEY and, if needed, OPENAI_BASE_URL (default https://api.openai.com/v1).

Every call is logged:
  * LLM_LOG_DIR/raw/<timestamp>-<step>-<label>-<model>.json  -- full request and response
  * LLM_LOG_DIR/usage.jsonl                                  -- one line per call: tokens and cost estimate
LLM_LOG_DIR defaults to ./.llm-log (ignored by git).

Library use:
    from tools.llm import chat
    text = chat([{"role": "user", "content": "..."}], model="gpt-5.4-mini", step="01", label="interview")

CLI use:
    python tools/llm.py --model gpt-5.4-mini --system prompt.md --user input.md --step 01 --label prd > out.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

# USD per 1M tokens: (input, output). Rough estimates for a cost report,
# not billing data -- check your provider's price list.
PRICES = {
    "gpt-4.1": (2.00, 8.00),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1-nano": (0.10, 0.40),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-5": (1.25, 10.00),
    "gpt-5-mini": (0.25, 2.00),
    "gpt-5-nano": (0.05, 0.40),
    "gpt-5.4": (2.50, 15.00),
    "gpt-5.4-mini": (0.75, 4.50),
    "gpt-5.4-nano": (0.20, 1.25),
    "gpt-5.5": (5.00, 30.00),
}


def _price(model: str):
    if model in PRICES:
        return PRICES[model]
    base = re.sub(r"-\d{4}-\d{2}-\d{2}$", "", model)
    return PRICES.get(base)


def _log_dir() -> pathlib.Path:
    d = pathlib.Path(os.environ.get("LLM_LOG_DIR", ".llm-log"))
    (d / "raw").mkdir(parents=True, exist_ok=True)
    return d


def chat(
    messages: list,
    model: str,
    *,
    step: str = "misc",
    label: str = "call",
    reasoning_effort: str | None = None,
    response_format: dict | None = None,
    max_tokens: int | None = None,
    timeout: int = 600,
) -> str:
    """Send a chat request, log it, return the assistant text."""
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        # local OpenAI-compatible servers (mlx_lm.server, ollama, LM Studio) ignore the key
        if "127.0.0.1" in base_url or "localhost" in base_url:
            api_key = "local"
        else:
            raise RuntimeError("OPENAI_API_KEY is not set")

    body: dict = {"model": model, "messages": messages}
    if reasoning_effort:
        body["reasoning_effort"] = reasoning_effort
    if response_format:
        body["response_format"] = response_format
    if max_tokens:
        body["max_completion_tokens"] = max_tokens

    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    started = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode('utf-8', 'replace')}") from None
    seconds = round(time.time() - started, 1)

    text = data["choices"][0]["message"].get("content") or ""
    usage = data.get("usage") or {}
    pin, pout = usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
    reasoning = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
    local = "127.0.0.1" in base_url or "localhost" in base_url
    price = (0.0, 0.0) if local else _price(model)
    cost = round(pin / 1e6 * price[0] + pout / 1e6 * price[1], 5) if price else None

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    safe = lambda s: re.sub(r"[^A-Za-z0-9._-]+", "_", s)
    log = _log_dir()
    raw_name = f"{stamp}-{safe(step)}-{safe(label)}-{safe(model)}.json"
    (log / "raw" / raw_name).write_text(
        json.dumps({"request": body, "response": data, "seconds": seconds}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    record = {
        "time": dt.datetime.now().isoformat(timespec="seconds"),
        "step": step,
        "label": label,
        "model": model,
        "base_url": base_url,
        "reasoning_effort": reasoning_effort,
        "prompt_tokens": pin,
        "completion_tokens": pout,
        "reasoning_tokens": reasoning,
        "seconds": seconds,
        "cost_usd_estimate": cost,
        "raw": f"raw/{raw_name}",
    }
    with open(log / "usage.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return text


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True)
    p.add_argument("--system", help="file with the system prompt")
    p.add_argument("--user", action="append", required=True, help="file(s) joined into the user message")
    p.add_argument("--step", default="misc")
    p.add_argument("--label", default="call")
    p.add_argument("--reasoning-effort")
    args = p.parse_args()

    messages = []
    if args.system:
        messages.append({"role": "system", "content": pathlib.Path(args.system).read_text(encoding="utf-8")})
    user = "\n\n".join(pathlib.Path(u).read_text(encoding="utf-8") for u in args.user)
    messages.append({"role": "user", "content": user})
    sys.stdout.write(
        chat(messages, args.model, step=args.step, label=args.label, reasoning_effort=args.reasoning_effort)
    )


if __name__ == "__main__":
    main()
