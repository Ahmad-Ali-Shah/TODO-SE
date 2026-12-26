#!/usr/bin/env python3
"""
TODO-SE Interactive Console (Zero-Dependency Python 3)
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

# Clean ANSI palette (matte carbon / International Orange #FF5500 / crisp white)
USE_COLOR = sys.stdout.isatty() or os.environ.get("TODO_FORCE_COLOR") == "1"


def c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text


ORANGE = lambda t: c("38;2;255;85;0;1", t)
WHITE = lambda t: c("38;2;245;245;242;1", t)
MUTED = lambda t: c("38;2;138;144;160", t)
GREEN = lambda t: c("38;2;74;222;128;1", t)
CYAN = lambda t: c("38;2;64;224;255;1", t)
AMBER = lambda t: c("38;2;251;191;36;1", t)
BORDER = lambda t: c("38;2;56;62;76", t)

BANNER = r"""
  ████████╗ ██████╗ ██████╗  ██████╗       ███████╗███████╗
  ╚══██╔══╝██╔═══██╗██╔══██╗██╔═══██╗      ██╔════╝██╔════╝
     ██║   ██║   ██║██║  ██║██║   ██║█████╗███████╗█████╗
     ██║   ██║   ██║██║  ██║██║   ██║╚════╝╚════██║██╔══╝
     ██║   ╚██████╔╝██████╔╝╚██████╔╝      ███████║███████╗
     ╚═╝    ╚═════╝ ╚═════╝  ╚═════╝       ╚══════╝╚══════╝"""

DISPATCH_LOG = Path("brain/DISPATCH_LOG.jsonl")
GRAPH_TRACE = Path("brain/GRAPH_TRACE.jsonl")
PROVIDERS_FILE = Path("providers.json")


def clear() -> None:
    if sys.stdout.isatty():
        os.system("clear" if os.name != "nt" else "cls")


def print_header(live_models: list[str]) -> None:
    print(ORANGE(BANNER))
    print("  " + WHITE("Plan : Route : Verify : Ship") + MUTED("   |   Multi-Agent AI Console"))
    print()
    bar = BORDER("  " + "─" * 58)
    print(bar)
    if live_models:
        preview = ", ".join(live_models[:4])
        extra = f" +{len(live_models) - 4}" if len(live_models) > 4 else ""
        status = GREEN(f"● LIVE ({len(live_models)} model{'s' if len(live_models) != 1 else ''})")
        print(f"  {MUTED('Status')}    :  {status}  {MUTED('[' + preview + extra + ']')}")
    else:
        print(f"  {MUTED('Status')}    :  {AMBER('● READY')}  {MUTED('(Demo mode active — connect any key via [5])')}")
    print(f"  {MUTED('History')}   :  {CYAN(str(DISPATCH_LOG))}  {MUTED('|')}  {CYAN(str(GRAPH_TRACE))}")
    print(bar)
    print()


def print_menu() -> None:
    items = [
        ("1", "Run a Task", "Auto-picks the best agent and handles failover"),
        ("2", "Run Multi-Branch Graph", "Splits work into branches with AI quality check"),
        ("3", "View Agent Routing Plan", "See which AI handles each role"),
        ("4", "View Recent Activity", "Inspect saved run history and scores"),
        ("5", "Connect Any AI Provider", "Add any API key or local model (no coding)"),
        ("0", "Exit", ""),
    ]
    for key, title, desc in items:
        badge = ORANGE(f"[{key}]")
        if desc:
            print(f"  {badge}  {WHITE(title.ljust(24))} {MUTED(desc)}")
        else:
            print(f"  {badge}  {MUTED(title)}")
    print()


def run_single(live_models: list[str]) -> None:
    task = input(ORANGE("\n  > ") + WHITE("Describe your task: ")).strip()
    if not task:
        return
    use_dry = (not live_models) or input(MUTED("  Use demo mode without API calls? (y/N): ")).strip().lower() == "y"
    pool = live_models if (live_models and not use_dry) else ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "claude-opus-4"]
    sim_429 = use_dry and input(MUTED("  Simulate rate-limit switch to backup AI? (y/N): ")).strip().lower() == "y"
    print(MUTED("\n  Routing task to best available agent...\n"))
    res = da.dispatch(
        task=task,
        role=None,
        available_ids=pool,
        log_path=DISPATCH_LOG,
        dry_run=use_dry,
        simulate_429_primary=sim_429,
    )
    print(f"  {WHITE('Role')}     :  {CYAN(res['role'])}")
    print(f"  {WHITE('Selected')} :  {GREEN(str(res['selected_model']))}")
    print(f"  {WHITE('Status')}   :  {GREEN(res['status']) if 'OK' in res['status'] else AMBER(res['status'])}")
    if res.get("estimated_savings_pct") is not None:
        print(f"  {WHITE('Savings')}  :  {ORANGE(str(res['estimated_savings_pct']) + '%')} {MUTED('estimated vs single flagship')}")
    if res.get("attempts"):
        print(f"\n  {MUTED('Attempts:')}")
        for att in res["attempts"]:
            st = GREEN(att["status"]) if att["status"] == "OK" else AMBER(att["status"])
            print(f"    {MUTED('-')} {WHITE(att['model'].ljust(22))} {st}  {MUTED(str(att['latency_ms']) + 'ms')}")
    if res.get("output"):
        print(f"\n  {MUTED(res['output'])}")
    input(MUTED("\n  Press Enter to return..."))


def run_graph_cli(live_models: list[str]) -> None:
    task = input(ORANGE("\n  > ") + WHITE("Describe your project: ")).strip()
    if not task:
        return
    raw_n = input(MUTED("  Max branches [4]: ")).strip()
    max_b = int(raw_n) if raw_n.isdigit() and int(raw_n) >= 1 else 4
    use_dry = (not live_models) or input(MUTED("  Use demo mode without API calls? (y/N): ")).strip().lower() == "y"
    pool = live_models if (live_models and not use_dry) else ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "gemini-2.5-flash", "claude-opus-4"]
    sim_fail = "b2" if (use_dry and max_b >= 2 and input(MUTED("  Simulate quality check escalation on branch b2? (y/N): ")).strip().lower() == "y") else None
    print(MUTED("\n  Planning and executing branches...\n"))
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
    print(f"  {WHITE('Branches')} :  {CYAN(str(res['branches_created']))} created")
    for b in res["branches"]:
        sc = b["final_critic_score"]
        flag = AMBER(" (escalated)") if b["escalated"] else ""
        print(f"    {ORANGE(b['id'])}  {WHITE(b['role'].ljust(20))} ->  {GREEN(b['final_model'].ljust(18))}  score {CYAN(str(sc) + '/100')}{flag}")
    input(MUTED("\n  Press Enter to return..."))


def show_routing_table(live_models: list[str]) -> None:
    pool = live_models or ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "gemini-2.5-flash", "claude-opus-4"]
    routing = mr.route_swarm(pool, mr.DEFAULT_CATALOG)
    cs = routing["cost_summary"]
    print()
    print(f"  {ORANGE('ROLE'.ljust(20))} {WHITE('PRIMARY AI'.ljust(20))} {MUTED('COST'.ljust(8))} {CYAN('SCORE'.ljust(7))} {MUTED('BACKUP')}")
    print(BORDER("  " + "─" * 78))
    for item in routing["assignments"]:
        fb = item["fallback_chain"][0] if item["fallback_chain"] else "none"
        cost_s = f"{item['relative_cost']:.2f}x"
        score_s = f"{item['role_fit_score']:.1f}"
        print(
            f"  {WHITE(item['role'].ljust(20))} "
            f"{GREEN(item['primary_model'].ljust(20))} "
            f"{MUTED(cost_s.ljust(8))} "
            f"{CYAN(score_s.ljust(7))} "
            f"{MUTED(fb)}"
        )
    print(BORDER("  " + "─" * 78))
    sw = cs["weighted_swarm_cost_index"]
    fl = cs["single_flagship_cost_index"]
    print(
        f"  {WHITE('Estimated Savings')} :  {ORANGE(str(cs['estimated_savings_vs_flagship_pct']) + '%')}  "
        f"{MUTED(f'({sw}x vs {fl}x single flagship)')}"
    )
    input(MUTED("\n  Press Enter to return..."))


def show_logs() -> None:
    print(f"\n  {ORANGE('RECENT TASKS')} {MUTED('(' + str(DISPATCH_LOG) + ')')}")
    print(BORDER("  " + "─" * 78))
    if not DISPATCH_LOG.exists():
        print(MUTED("  (no runs yet)"))
    else:
        for raw in DISPATCH_LOG.read_text(encoding="utf-8").splitlines()[-6:]:
            try:
                rec = json.loads(raw)
                ts = str(rec.get("timestamp", ""))[11:19]
                role = str(rec.get("role", "?")).ljust(19)
                model = str(rec.get("selected_model") or "none").ljust(18)
                st_raw = str(rec.get("status", "?"))
                st = GREEN(st_raw.ljust(18)) if "OK" in st_raw else AMBER(st_raw.ljust(18))
                print(f"  {MUTED(ts)}  {WHITE(role)} {CYAN(model)} {st}")
            except Exception:
                continue

    print(f"\n  {ORANGE('RECENT GRAPHS')} {MUTED('(' + str(GRAPH_TRACE) + ')')}")
    print(BORDER("  " + "─" * 78))
    if not GRAPH_TRACE.exists():
        print(MUTED("  (no graph runs yet)"))
    else:
        for raw in GRAPH_TRACE.read_text(encoding="utf-8").splitlines()[-4:]:
            try:
                rec = json.loads(raw)
                ts = str(rec.get("timestamp", ""))[11:19]
                n_b = rec.get("branches_created", 0)
                task = str(rec.get("task", ""))[:46]
                print(f"  {MUTED(ts)}  {ORANGE(f'{n_b} branches')}  {WHITE(task)}")
            except Exception:
                continue
    input(MUTED("\n  Press Enter to return..."))


def add_custom_provider() -> None:
    print(WHITE("\n  Connect Any OpenAI-Compatible Provider") + MUTED(" (no key saved to file)"))
    mid = input(MUTED("  Alias ID (e.g. my-llama): ")).strip()
    base_url = input(MUTED("  Base URL (e.g. https://api.groq.com/openai/v1): ")).strip()
    model_name = input(MUTED(f"  Model name [{mid}]: ")).strip() or mid
    env_key = input(MUTED("  Env variable name [TODO_API_KEY]: ")).strip() or "TODO_API_KEY"
    cost_str = input(MUTED("  Relative cost [0.5]: ")).strip() or "0.5"
    if not mid or not base_url:
        print(AMBER("  Cancelled."))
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
    print(GREEN(f"  Saved '{mid}' to {PROVIDERS_FILE}."))
    print(MUTED(f"  Run: export {env_key}=\"your-key\" and reopen console."))
    input(MUTED("\n  Press Enter to return..."))


def main() -> int:
    while True:
        clear()
        live = da.discover_live_models()
        print_header(live)
        print_menu()
        choice = input(ORANGE("  select > ")).strip()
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
            print(MUTED("\n  Goodbye.\n"))
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
