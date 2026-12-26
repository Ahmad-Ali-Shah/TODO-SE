#!/usr/bin/env python3
"""
TODO-SE Interactive Terminal Console (Zero-Dependency Python 3)
Run right after cloning:
    python3 scripts/todo_console.py
Supports any built-in OR custom OpenAI-compatible provider (providers.json / env vars).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import dispatch_agent as da  # noqa: E402
import graph_orchestrator as go  # noqa: E402
import model_router as mr  # noqa: E402

BANNER = r"""
  _____ ___  ____   ___       ____  _____
 |_   _/ _ \|  _ \ / _ \     / ___|| ____|
   | || | | | | | | | | |____\___ \|  _|
   | || |_| | |_| | |_| |_____|__) | |___
   |_| \___/|____/ \___/     |____/|_____|
  Multi-Agent Routing : Live Dispatch : N-Branch Graph
"""

DISPATCH_LOG = Path("brain/DISPATCH_LOG.jsonl")
GRAPH_TRACE = Path("brain/GRAPH_TRACE.jsonl")
PROVIDERS_FILE = Path("providers.json")


def clear() -> None:
    if sys.stdout.isatty():
        os.system("clear" if os.name != "nt" else "cls")


def show_status(live_models: list[str]) -> None:
    print(f"  Providers detected : {len(live_models)} model(s)")
    if live_models:
        preview = ", ".join(live_models[:6])
        if len(live_models) > 6:
            preview += f" (+{len(live_models) - 6} more)"
        print(f"  Active models      : {preview}")
    else:
        print("  Active models      : none (dry-run mode available, or add any provider via [5])")
    print(f"  Logs               : {DISPATCH_LOG}  |  {GRAPH_TRACE}")
    print("-" * 64)


def run_single(live_models: list[str]) -> None:
    task = input("\nTask prompt: ").strip()
    if not task:
        return
    use_dry = (not live_models) or input("Dry-run without API calls? (y/N): ").strip().lower() == "y"
    pool = live_models if (live_models and not use_dry) else ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "claude-opus-4"]
    sim_429 = use_dry and input("Simulate HTTP 429 failover on primary model? (y/N): ").strip().lower() == "y"
    print("\nDispatching...")
    res = da.dispatch(
        task=task,
        role=None,
        available_ids=pool,
        log_path=DISPATCH_LOG,
        dry_run=use_dry,
        simulate_429_primary=sim_429,
    )
    print(json.dumps(res, indent=2))
    input("\nPress Enter to return to menu...")


def run_graph_cli(live_models: list[str]) -> None:
    task = input("\nProject task: ").strip()
    if not task:
        return
    raw_n = input("Max dynamic branches [4]: ").strip()
    max_b = int(raw_n) if raw_n.isdigit() and int(raw_n) >= 1 else 4
    use_dry = (not live_models) or input("Dry-run without API calls? (y/N): ").strip().lower() == "y"
    pool = live_models if (live_models and not use_dry) else ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "gemini-2.5-flash", "claude-opus-4"]
    sim_fail = "b2" if (use_dry and max_b >= 2 and input("Simulate low critic score on branch b2? (y/N): ").strip().lower() == "y") else None
    print("\nRunning dynamic graph...")
    res = go.run_graph(
        task=task,
        available_ids=pool,
        max_branches=max_b,
        min_score=80,
        max_escalations=2,
        trace_path=GRAPH_TRACE,
        dry_run=use_dry,
        simulate_low_score_branch=sim_fail,
    )
    print(json.dumps(res, indent=2))
    input("\nPress Enter to return to menu...")


def show_routing_table(live_models: list[str]) -> None:
    pool = live_models or ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "gemini-2.5-flash", "claude-opus-4"]
    routing = mr.route_swarm(pool, mr.DEFAULT_CATALOG)
    print("\n" + mr.format_markdown(routing, explain=False))
    input("\nPress Enter to return to menu...")


def show_logs() -> None:
    for label, path in (("DISPATCH LOG", DISPATCH_LOG), ("GRAPH TRACE", GRAPH_TRACE)):
        print(f"\n=== {label} ({path}) ===")
        if not path.exists():
            print("  (empty)")
            continue
        lines = path.read_text(encoding="utf-8").splitlines()[-5:]
        for line in lines:
            print(" ", line)
    input("\nPress Enter to return to menu...")


def add_custom_provider() -> None:
    print("\nAdd ANY OpenAI-compatible provider (saved to providers.json, no API key stored):")
    mid = input("  Model alias ID (e.g. my-llama): ").strip()
    base_url = input("  Base URL (e.g. https://api.groq.com/openai/v1): ").strip()
    model_name = input(f"  Provider model name [{mid}]: ").strip() or mid
    env_key = input("  Env var holding your API key [TODO_API_KEY]: ").strip() or "TODO_API_KEY"
    cost_str = input("  Relative cost index [0.5]: ").strip() or "0.5"
    if not mid or not base_url:
        print("Cancelled.")
        return
    try:
        entries = json.loads(PROVIDERS_FILE.read_text(encoding="utf-8")) if PROVIDERS_FILE.exists() else []
    except Exception:
        entries = []
    entries.append({
        "id": mid,
        "vendor": "Custom",
        "base_url": base_url,
        "model": model_name,
        "api_key_env": env_key,
        "relative_cost": float(cost_str),
    })
    PROVIDERS_FILE.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    print(f"Saved '{mid}' to {PROVIDERS_FILE}. Set `export {env_key}=...` and restart console.")
    input("\nPress Enter to return to menu...")


def main() -> int:
    while True:
        clear()
        print(BANNER)
        live = da.discover_live_models()
        show_status(live)
        print("  [1] Run Single Task Dispatch (with failover)")
        print("  [2] Run Dynamic N-Branch Graph (with Critic & escalation)")
        print("  [3] View Model Routing Table")
        print("  [4] View Recent Audit Logs")
        print("  [5] Add Any Custom OpenAI-Compatible Provider")
        print("  [0] Exit")
        choice = input("\nSelect option: ").strip()
        if choice == "1":
            run_single(live)
        elif choice == "2":
            run_graph_cli(live)
        elif choice == "3":
            show_routing_table(live)
        elif choice == "4":
            show_logs()
        elif choice == "5":
            add_custom_provider()
        elif choice == "0":
            print("Bye.")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
