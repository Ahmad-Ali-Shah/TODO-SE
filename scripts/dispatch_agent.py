#!/usr/bin/env python3
"""
TODO-SE Live Agent Dispatcher (Zero-Dependency Python 3)
Selects the cheapest qualifying model for a task/role via model_router.py,
dispatches the prompt to the real provider API (or local Ollama), automatically
fails over on HTTP 429 / quota / network errors, and appends a structured
execution record to brain/DISPATCH_LOG.jsonl.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Reuse router logic from sibling script
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import model_router as mr  # noqa: E402

# Map catalog IDs -> (provider_protocol, api_model_id, api_key_env, endpoint_url)
PROVIDER_MAP: dict[str, tuple[str, str, str, str]] = {
    "deepseek-v3": ("openai", "deepseek-chat", "DEEPSEEK_API_KEY", "https://api.deepseek.com/v1/chat/completions"),
    "deepseek-r1": ("openai", "deepseek-reasoner", "DEEPSEEK_API_KEY", "https://api.deepseek.com/v1/chat/completions"),
    "gpt-4o-mini": ("openai", "gpt-4o-mini", "OPENAI_API_KEY", "https://api.openai.com/v1/chat/completions"),
    "gpt-4o": ("openai", "gpt-4o", "OPENAI_API_KEY", "https://api.openai.com/v1/chat/completions"),
    "o3": ("openai", "o3-mini", "OPENAI_API_KEY", "https://api.openai.com/v1/chat/completions"),
    "gemini-2.5-flash-lite": ("gemini", "gemini-2.5-flash-lite", "GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/models"),
    "gemini-2.5-flash": ("gemini", "gemini-2.5-flash", "GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/models"),
    "gemini-2.5-pro": ("gemini", "gemini-2.5-pro", "GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/models"),
    "claude-haiku-3.5": ("anthropic", "claude-3-5-haiku-latest", "ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/messages"),
    "claude-sonnet-4": ("anthropic", "claude-sonnet-4-20250514", "ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/messages"),
    "claude-opus-4": ("anthropic", "claude-opus-4-20250514", "ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/messages"),
    "llama-3.3-70b": ("openai", "llama-3.3-70b-versatile", "GROQ_API_KEY", "https://api.groq.com/openai/v1/chat/completions"),
    "qwen3-8b": ("openrouter", "qwen/qwen3-8b", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions"),
    "qwen3-235b": ("openrouter", "qwen/qwen3-235b-a22b", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions"),
    "qwen3-coder": ("openrouter", "qwen/qwen3-coder", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions"),
    "mistral-large": ("openrouter", "mistralai/mistral-large", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions"),
    "ollama-qwen-coder": ("ollama", "qwen2.5-coder:7b", "", "http://127.0.0.1:11434/api/chat"),
    "ollama-deepseek-r1": ("ollama", "deepseek-r1:14b", "", "http://127.0.0.1:11434/api/chat"),
}

# Lightweight keyword-based task -> swarm role classifier
ROLE_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("architect-agent", ("architecture", "diagram", "schema", "design system", "uml", "microservice", "database design")),
    ("ui-prototype-agent", ("html", "css", "ui", "ux", "layout", "wireframe", "svg", "button", "responsive", "frontend")),
    ("qa-audit-agent", ("test", "bug", "audit", "review", "lint", "qa", "edge case", "verify", "regression")),
    ("dev-agent", ("implement", "code", "function", "class", "api", "refactor", "build", "endpoint", "fix")),
    ("note-taker", ("summarize", "summary", "notes", "brain.md", "compress", "changelog")),
    ("gap-questioner", ("risk", "missing", "assumption", "ambigu", "clarify")),
    ("analyst-agent", ("requirement", "use case", "spec", "user story", "domain")),
    ("client-liaison", ("explain", "email", "client", "plain english", "pitch")),
]


def classify_task(task: str) -> str:
    low = task.lower()
    for role, words in ROLE_KEYWORDS:
        if any(w in low for w in words):
            return role
    return "task-dispatcher"


def load_custom_providers() -> list[str]:
    """
    Generic provider loader: supports ANY OpenAI-compatible API via:
      1. Env vars: TODO_API_BASE + TODO_API_KEY + TODO_MODEL (comma-separated models)
      2. Optional file: providers.json -> [{"id": "...", "base_url": "...", "api_key_env": "...", "model": "...", "relative_cost": 0.5}]
    Zero hardcoded vendor lock-in.
    """
    added: list[str] = []

    base = os.environ.get("TODO_API_BASE", "").strip()
    key_val = os.environ.get("TODO_API_KEY", "").strip()
    models_env = os.environ.get("TODO_MODEL", "").strip()
    if base and key_val and models_env:
        url = base.rstrip("/")
        if not url.endswith("/chat/completions"):
            url += "/chat/completions"
        for m in [x.strip() for x in models_env.split(",") if x.strip()]:
            mr.DEFAULT_CATALOG[m] = mr.normalize_custom_model(
                m, {"vendor": "Custom", "relative_cost": float(os.environ.get("TODO_MODEL_COST", "0.5"))}
            )
            PROVIDER_MAP[m] = ("openai", m, "TODO_API_KEY", url)
            added.append(m)

    for cfg_path in (Path("providers.json"), SCRIPT_DIR.parent / "providers.json"):
        if cfg_path.exists():
            try:
                entries = json.loads(cfg_path.read_text(encoding="utf-8"))
                for item in entries if isinstance(entries, list) else []:
                    mid = str(item["id"])
                    url = str(item["base_url"]).rstrip("/")
                    if not url.endswith("/chat/completions"):
                        url += "/chat/completions"
                    env_name = str(item.get("api_key_env", "TODO_API_KEY"))
                    api_model = str(item.get("model", mid))
                    mr.DEFAULT_CATALOG[mid] = mr.normalize_custom_model(mid, item)
                    PROVIDER_MAP[mid] = ("openai", api_model, env_name, url)
                    if os.environ.get(env_name):
                        added.append(mid)
            except Exception:
                pass
            break
    return added


def discover_live_models() -> list[str]:
    """Detect models that have credentials configured (built-in + ANY custom provider)."""
    available: list[str] = list(load_custom_providers())
    for mid, (proto, _api_id, env_key, _url) in PROVIDER_MAP.items():
        if mid in available:
            continue
        if proto == "ollama":
            if os.environ.get("OLLAMA_HOST") or os.environ.get("TODO_USE_OLLAMA") == "1":
                available.append(mid)
        elif env_key and os.environ.get(env_key):
            available.append(mid)
    return available


def _http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "TODO-SE/2.0",
            **headers,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_provider(model_id: str, prompt: str, system: str, timeout: int = 45) -> dict[str, Any]:
    proto, api_model, env_key, url = PROVIDER_MAP[model_id]
    api_key = os.environ.get(env_key, "").strip() if env_key else ""

    if proto in ("openai", "openrouter"):
        headers = {"Authorization": f"Bearer {api_key}"}
        payload = {
            "model": api_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }
        res = _http_post_json(url, payload, headers, timeout)
        text = res["choices"][0]["message"]["content"]
        usage = res.get("usage", {})
        return {
            "text": text,
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
        }

    if proto == "anthropic":
        headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01"}
        payload = {
            "model": api_model,
            "max_tokens": 1024,
            "system": system,
            "messages": [{"role": "user", "content": prompt}],
        }
        res = _http_post_json(url, payload, headers, timeout)
        text = "".join(block.get("text", "") for block in res.get("content", []))
        usage = res.get("usage", {})
        return {
            "text": text,
            "prompt_tokens": usage.get("input_tokens"),
            "completion_tokens": usage.get("output_tokens"),
        }

    if proto == "gemini":
        safe_key = urllib.parse.quote(api_key, safe="")
        endpoint = f"{url}/{api_model}:generateContent?key={safe_key}"
        payload = {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        }
        res = _http_post_json(endpoint, payload, {}, timeout)
        text = res["candidates"][0]["content"]["parts"][0]["text"]
        usage = res.get("usageMetadata", {})
        return {
            "text": text,
            "prompt_tokens": usage.get("promptTokenCount"),
            "completion_tokens": usage.get("candidatesTokenCount"),
        }

    if proto == "ollama":
        host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
        payload = {
            "model": api_model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }
        res = _http_post_json(f"{host}/api/chat", payload, {}, timeout)
        return {
            "text": res["message"]["content"],
            "prompt_tokens": res.get("prompt_eval_count"),
            "completion_tokens": res.get("eval_count"),
        }

    raise ValueError(f"Unsupported provider protocol: {proto}")


def append_log(log_path: Path, record: dict[str, Any]) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def dispatch(
    task: str,
    role: str | None,
    available_ids: list[str],
    log_path: Path,
    dry_run: bool = False,
    simulate_429_primary: bool = False,
    timeout: int = 45,
) -> dict[str, Any]:
    chosen_role = role or classify_task(task)
    routing = mr.route_swarm(available_ids, mr.DEFAULT_CATALOG)
    role_plan = next(r for r in routing["assignments"] if r["role"] == chosen_role)

    candidates = [role_plan["primary_model"]] + [
        m for m in role_plan["fallback_chain"] if m in PROVIDER_MAP
    ]
    baseline_cost = routing["cost_summary"]["single_flagship_cost_index"]
    system_prompt = f"You are the {role_plan['title']} ({chosen_role}). Be concise, accurate, and actionable."

    attempts: list[dict[str, Any]] = []
    final_model = None
    output_text = ""
    prompt_tokens = None
    completion_tokens = None
    status = "ERROR"

    for idx, model_id in enumerate(candidates):
        t0 = time.perf_counter()
        if dry_run:
            if simulate_429_primary and idx == 0:
                attempts.append({"model": model_id, "status": "HTTP_429_SIMULATED", "latency_ms": 12})
                continue
            final_model = model_id
            output_text = f"[DRY-RUN] Dispatched role '{chosen_role}' to '{model_id}'."
            status = "DRY_RUN_FAILOVER_OK" if idx > 0 else "DRY_RUN_OK"
            attempts.append({"model": model_id, "status": "OK", "latency_ms": int((time.perf_counter() - t0) * 1000)})
            break

        try:
            res = call_provider(model_id, task, system_prompt, timeout=timeout)
            final_model = model_id
            output_text = res["text"]
            prompt_tokens = res["prompt_tokens"]
            completion_tokens = res["completion_tokens"]
            status = "FAILOVER_OK" if idx > 0 else "OK"
            attempts.append({"model": model_id, "status": "OK", "latency_ms": int((time.perf_counter() - t0) * 1000)})
            break
        except urllib.error.HTTPError as e:
            hint = ""
            if e.code == 402:
                hint = "_NO_CREDITS"
            elif e.code == 401:
                hint = "_BAD_KEY"
            attempts.append({"model": model_id, "status": f"HTTP_{e.code}{hint}", "latency_ms": int((time.perf_counter() - t0) * 1000)})
        except Exception as e:
            attempts.append({"model": model_id, "status": f"ERR:{type(e).__name__}", "latency_ms": int((time.perf_counter() - t0) * 1000)})

    selected_cost = mr.DEFAULT_CATALOG[final_model]["relative_cost"] if final_model else None
    est_savings_pct = (
        round((1.0 - selected_cost / baseline_cost) * 100.0, 1)
        if selected_cost is not None and baseline_cost > 0
        else None
    )

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "role": chosen_role,
        "task_preview": task[:120],
        "selected_model": final_model,
        "relative_cost": selected_cost,
        "baseline_flagship_cost": baseline_cost,
        "estimated_savings_pct": est_savings_pct,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "status": status,
        "attempts": attempts,
    }
    append_log(log_path, record)
    return {**record, "output": output_text}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Dispatch a task to the cheapest qualifying AI agent with failover & logging.")
    ap.add_argument("--task", required=True, help="Task prompt to dispatch.")
    ap.add_argument("--role", default=None, help="Optional explicit swarm role (auto-classified if omitted).")
    ap.add_argument("--available", default="", help='Comma-separated model override, e.g. "llama-3.3-70b,deepseek-v3,claude-opus"')
    ap.add_argument("--log", type=Path, default=Path("brain/DISPATCH_LOG.jsonl"), help="Audit log JSONL path.")
    ap.add_argument("--dry-run", action="store_true", help="Test routing, failover, and logging without live API calls.")
    ap.add_argument("--simulate-429-primary", action="store_true", help="With --dry-run, simulate HTTP 429 on primary model to verify failover.")
    ap.add_argument("--timeout", type=int, default=45, help="Per-provider HTTP timeout in seconds.")
    args = ap.parse_args(argv)

    if args.available:
        resolved, unknown = mr.resolve_available_models(args.available.split(","), mr.DEFAULT_CATALOG)
        if unknown:
            print(f"Warning: ignoring unknown models: {', '.join(unknown)}", file=sys.stderr)
        available_ids = [m for m in resolved if m in PROVIDER_MAP]
    else:
        available_ids = discover_live_models()

    if not available_ids:
        print(
            "Error: No live provider API keys found. Set GROQ_API_KEY, DEEPSEEK_API_KEY, OPENAI_API_KEY, "
            "GEMINI_API_KEY, ANTHROPIC_API_KEY, OPENROUTER_API_KEY, or TODO_USE_OLLAMA=1 "
            "(or pass --available with --dry-run).",
            file=sys.stderr,
        )
        return 2

    res = dispatch(
        task=args.task,
        role=args.role,
        available_ids=available_ids,
        log_path=args.log,
        dry_run=args.dry_run,
        simulate_429_primary=args.simulate_429_primary,
        timeout=args.timeout,
    )
    print(json.dumps(res, indent=2))
    return 0 if "OK" in res["status"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
