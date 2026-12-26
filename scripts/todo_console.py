#!/usr/bin/env python3
"""
TODO-SE Interactive Retro Console (Zero-Dependency Python 3)
Run right after cloning:
    python3 scripts/todo_console.py
Features:
  - Centered boxed retro UI with smooth ANSI transitions
  - In-app API key manager (saves to local gitignored .env.local, never echoes keys)
  - Live single-task dispatch with automatic failover
  - Dynamic N-branch graph orchestrator with independent Critic verification
  - Custom OpenAI-compatible provider wizard (providers.json)
  - Built-in retro ASCII jump mini-game
"""

from __future__ import annotations

import getpass
import json
import os
import random
import shutil
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import dispatch_agent as da  # noqa: E402
import graph_orchestrator as go  # noqa: E402
import model_router as mr  # noqa: E402

USE_COLOR = sys.stdout.isatty() or os.environ.get("TODO_FORCE_COLOR") == "1"
ENV_LOCAL = Path(".env.local")
DISPATCH_LOG = Path("brain/DISPATCH_LOG.jsonl")
GRAPH_TRACE = Path("brain/GRAPH_TRACE.jsonl")
PROVIDERS_FILE = Path("providers.json")

KEY_SLOTS = [
    ("GROQ_API_KEY", "Groq", "Fast free Llama 3.3 70B"),
    ("OPENROUTER_API_KEY", "OpenRouter", "Qwen, Mistral, multi-model"),
    ("GEMINI_API_KEY", "Google Gemini", "AI Studio keys (AIza...)"),
    ("DEEPSEEK_API_KEY", "DeepSeek", "DeepSeek V3 / R1"),
    ("OPENAI_API_KEY", "OpenAI", "GPT-4o / GPT-4o-mini / o3"),
    ("ANTHROPIC_API_KEY", "Anthropic", "Claude Haiku/Sonnet/Opus"),
]


def c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text


ORANGE = lambda t: c("38;2;255;85;0;1", t)
WHITE = lambda t: c("38;2;245;245;242;1", t)
MUTED = lambda t: c("38;2;138;144;160", t)
GREEN = lambda t: c("38;2;74;222;128;1", t)
CYAN = lambda t: c("38;2;64;224;255;1", t)
AMBER = lambda t: c("38;2;251;191;36;1", t)
BORDER = lambda t: c("38;2;66;72;88", t)

BANNER_LINES = [
    r"████████╗ ██████╗ ██████╗  ██████╗       ███████╗███████╗",
    r"╚══██╔══╝██╔═══██╗██╔══██╗██╔═══██╗      ██╔════╝██╔════╝",
    r"   ██║   ██║   ██║██║  ██║██║   ██║█████╗███████╗█████╗  ",
    r"   ██║   ██║   ██║██║  ██║██║   ██║╚════╝╚════██║██╔══╝  ",
    r"   ██║   ╚██████╔╝██████╔╝╚██████╔╝      ███████║███████╗",
    r"   ╚═╝    ╚═════╝ ╚═════╝  ╚═════╝       ╚══════╝╚══════╝",
]


def term_width() -> int:
    try:
        return max(72, min(110, shutil.get_terminal_size((84, 28)).columns))
    except Exception:
        return 84


def center_pad(visible_len: int) -> str:
    return " " * max(0, (term_width() - visible_len) // 2)


def clear() -> None:
    if sys.stdout.isatty():
        os.system("clear" if os.name != "nt" else "cls")


def wipe_transition(label: str) -> None:
    if not sys.stdout.isatty():
        return
    w = 46
    pad = center_pad(w)
    for i in range(1, 6):
        clear()
        filled = "█" * int(w * (i / 5))
        empty = "░" * (w - len(filled))
        print("\n" * 6)
        print(pad + ORANGE(f"  » {label}"))
        print(pad + ORANGE(filled) + BORDER(empty))
        time.sleep(0.085)


def load_env_local() -> None:
    if not ENV_LOCAL.exists():
        return
    for line in ENV_LOCAL.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and v and not os.environ.get(k):
            os.environ[k] = v


def save_env_key(env_name: str, value: str) -> None:
    existing: dict[str, str] = {}
    if ENV_LOCAL.exists():
        for line in ENV_LOCAL.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                existing[k.strip()] = v.strip()
    if value:
        existing[env_name] = value
        os.environ[env_name] = value
    else:
        existing.pop(env_name, None)
        os.environ.pop(env_name, None)
    body = "\n".join(f"{k}={v}" for k, v in existing.items()) + ("\n" if existing else "")
    ENV_LOCAL.write_text(body, encoding="utf-8")


def mask_key(val: str) -> str:
    if not val:
        return "not set"
    if len(val) <= 8:
        return "****"
    return f"{val[:4]}...{val[-4:]}"


def draw_box(lines: list[tuple[str, int]], box_w: int = 66) -> None:
    """Draws a crisp centered Unicode card. Each item is (rendered_text, visible_length)."""
    pad = center_pad(box_w + 2)
    print(pad + BORDER("╭" + "─" * box_w + "╮"))
    for text, vlen in lines:
        right = " " * max(0, box_w - vlen)
        print(pad + BORDER("│") + text + right + BORDER("│"))
    print(pad + BORDER("╰" + "─" * box_w + "╯"))


def print_home(live_models: list[str]) -> None:
    clear()
    print()
    for line in BANNER_LINES:
        print(center_pad(len(line)) + ORANGE(line))
    tag = "PLAN  :  ROUTE  :  VERIFY  :  SHIP"
    print(center_pad(len(tag)) + WHITE(tag))
    print()

    box_w = 66
    if live_models:
        s_txt = f"  ● LIVE   {len(live_models)} models ready"
        s_ren = f"  {GREEN('● LIVE')}   {WHITE(f'{len(live_models)} models ready')}"
    else:
        s_txt = "  ● READY  Demo mode  (Press [5] to add any API key)"
        s_ren = f"  {AMBER('● READY')}  {MUTED('Demo mode  (Press [5] to add any API key)')}"

    menu_rows = [
        ("1", "Run a Task", "Auto-selects best AI + failover"),
        ("2", "Run Multi-Branch Graph", "Dynamic branches + AI critic"),
        ("3", "View Routing Plan", "Which AI handles each role"),
        ("4", "View Recent Activity", "Saved run history & scores"),
        ("5", "Add / Manage API Keys", "Saved locally (.env.local)"),
        ("6", "Custom AI Provider", "Any OpenAI-compatible URL"),
        ("0", "Exit", ""),
    ]

    lines: list[tuple[str, int]] = [
        ("", 0),
        (s_ren, len(s_txt)),
        (MUTED("  " + "─" * (box_w - 4)), box_w - 2),
        ("", 0),
    ]
    for key, title, desc in menu_rows:
        left_plain = f"   [{key}]  {title.ljust(24)}"
        if desc:
            full_plain = f"{left_plain}{desc}"
            rendered = f"   {ORANGE('[' + key + ']')}  {WHITE(title.ljust(24))}{MUTED(desc)}"
        else:
            full_plain = left_plain
            rendered = f"   {ORANGE('[' + key + ']')}  {MUTED(title.ljust(24))}"
        lines.append((rendered, len(full_plain)))
    lines.append(("", 0))
    draw_box(lines, box_w)
    print()


def manage_keys() -> None:
    wipe_transition("API KEY VAULT (.env.local)")
    while True:
        clear()
        box_w = 66
        title_plain = "   ADD OR UPDATE API KEYS  (stored only in .env.local)"
        rows: list[tuple[str, int]] = [
            ("", 0),
            (f"   {WHITE('ADD OR UPDATE API KEYS')}  {MUTED('(stored only in .env.local)')}", len(title_plain)),
            (MUTED("  " + "─" * (box_w - 4)), box_w - 2),
        ]
        for idx, (env_name, label, hint) in enumerate(KEY_SLOTS, 1):
            val = os.environ.get(env_name, "")
            st_txt = "SET" if val else "---"
            badge = GREEN(st_txt) if val else MUTED(st_txt)
            plain = f"   [{idx}]  {label.ljust(15)}{hint.ljust(28)}{st_txt}"
            rend = f"   {ORANGE('[' + str(idx) + ']')}  {WHITE(label.ljust(15))}{MUTED(hint.ljust(28))}{badge}"
            rows.append((rend, len(plain)))
        rows.append(("", 0))
        rows.append((f"   {ORANGE('[0]')}  {MUTED('Back to menu')}", 19))
        rows.append(("", 0))
        print("\n")
        draw_box(rows, box_w)
        sel = input(center_pad(28) + ORANGE("  key slot > ")).strip()
        if sel == "0" or not sel:
            return
        if sel.isdigit() and 1 <= int(sel) <= len(KEY_SLOTS):
            env_name, label, _ = KEY_SLOTS[int(sel) - 1]
            cur = os.environ.get(env_name, "")
            print(center_pad(50) + MUTED(f"  Current {label}: {mask_key(cur)}"))
            new_val = getpass.getpass(center_pad(50) + WHITE(f"  Paste {label} key (blank to clear): ")).strip()
            save_env_key(env_name, new_val)
            msg = f"Saved {label} ({mask_key(new_val)})" if new_val else f"Cleared {label}"
            print(center_pad(50) + GREEN(f"  ✓ {msg}"))
            time.sleep(0.9)


def run_single(live_models: list[str]) -> None:
    wipe_transition("SINGLE TASK DISPATCH")
    clear()
    print("\n")
    task = input(center_pad(52) + ORANGE("  > ") + WHITE("Describe your task: ")).strip()
    if not task:
        return
    use_dry = (not live_models) or input(center_pad(52) + MUTED("  Demo mode without API calls? (y/N): ")).strip().lower() == "y"
    pool = live_models if (live_models and not use_dry) else ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "claude-opus-4"]
    sim_429 = use_dry and input(center_pad(52) + MUTED("  Simulate backup switch (429)? (y/N): ")).strip().lower() == "y"
    print(center_pad(52) + MUTED("\n  Routing task..."))
    res = da.dispatch(
        task=task, role=None, available_ids=pool,
        log_path=DISPATCH_LOG, dry_run=use_dry, simulate_429_primary=sim_429,
    )
    print()
    st_plain = res["status"]
    st_col = GREEN(st_plain) if "OK" in st_plain else AMBER(st_plain)
    rows: list[tuple[str, int]] = [
        ("", 0),
        (f"   {MUTED('Role     :')}  {CYAN(res['role'])}", 15 + len(res["role"])),
        (f"   {MUTED('Selected :')}  {GREEN(str(res['selected_model']))}", 15 + len(str(res["selected_model"]))),
        (f"   {MUTED('Status   :')}  {st_col}", 15 + len(st_plain)),
    ]
    if res.get("prompt_tokens") is not None or res.get("completion_tokens") is not None:
        tok_s = f"{res.get('prompt_tokens') or 0} in / {res.get('completion_tokens') or 0} out"
        rows.append((f"   {MUTED('Tokens   :')}  {CYAN(tok_s)}", 15 + len(tok_s)))
    if res.get("estimated_savings_pct") is not None:
        sv = f"{res['estimated_savings_pct']}% estimated vs single flagship"
        rows.append((f"   {MUTED('Savings  :')}  {ORANGE(sv)}", 15 + len(sv)))
    for att in res.get("attempts", []):
        line_p = f"     - {att['model'].ljust(20)} {att['status'].ljust(18)} {att['latency_ms']}ms"
        st_a = GREEN(att["status"].ljust(18)) if att["status"] == "OK" else AMBER(att["status"].ljust(18))
        rows.append((f"     {MUTED('-')} {WHITE(att['model'].ljust(20))} {st_a} {MUTED(str(att['latency_ms']) + 'ms')}", len(line_p)))
    rows.append(("", 0))
    draw_box(rows, 66)
    if res.get("output"):
        print("\n" + center_pad(62) + MUTED(res["output"][:240]))
    input(center_pad(40) + MUTED("\n  Press Enter to return..."))


def run_graph_cli(live_models: list[str]) -> None:
    wipe_transition("MULTI-BRANCH GRAPH")
    clear()
    print("\n")
    task = input(center_pad(52) + ORANGE("  > ") + WHITE("Describe your project: ")).strip()
    if not task:
        return
    raw_n = input(center_pad(52) + MUTED("  Max branches (Enter = auto): ")).strip()
    max_b = int(raw_n) if raw_n.isdigit() and int(raw_n) >= 1 else 6
    use_dry = (not live_models) or input(center_pad(52) + MUTED("  Demo mode without API calls? (y/N): ")).strip().lower() == "y"
    pool = live_models if (live_models and not use_dry) else ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "gemini-2.5-flash", "claude-opus-4"]
    sim_fail = "b2" if (use_dry and max_b >= 2 and input(center_pad(52) + MUTED("  Simulate critic escalation on b2? (y/N): ")).strip().lower() == "y") else None
    res = go.run_graph(
        task=task, available_ids=pool, max_branches=max_b, min_score=80,
        max_escalations=2, trace_path=GRAPH_TRACE, dry_run=use_dry,
        simulate_low_score_branch=sim_fail,
    )
    hdr_plain = f"   GRAPH EXECUTION COMPLETE  {res['branches_created']} branches"
    rows: list[tuple[str, int]] = [
        ("", 0),
        (f"   {WHITE('GRAPH EXECUTION COMPLETE')}  {CYAN(str(res['branches_created']) + ' branches')}", len(hdr_plain)),
    ]
    if use_dry:
        note = "   (demo sample pool — connect live keys via [5])"
        rows.append((MUTED(note), len(note)))
    rows.append((MUTED("  " + "─" * 62), 64))
    for b in res["branches"]:
        sc = f"{b['final_critic_score']}/100"
        esc = " [ESC]" if b["escalated"] else ""
        plain = f"   {b['id']}  {b['role'].ljust(18)} {b['final_model'].ljust(18)} {sc}{esc}"
        rend = f"   {ORANGE(b['id'])}  {WHITE(b['role'].ljust(18))} {GREEN(b['final_model'].ljust(18))} {CYAN(sc)}{AMBER(esc)}"
        rows.append((rend, len(plain)))
    rows.append(("", 0))
    print()
    draw_box(rows, 66)
    input(center_pad(40) + MUTED("\n  Press Enter to return..."))


def show_routing_table(live_models: list[str]) -> None:
    wipe_transition("AGENT ROUTING PLAN")
    clear()
    pool = live_models or ["llama-3.3-70b", "deepseek-v3", "qwen3-235b", "gemini-2.5-flash", "claude-opus-4"]
    routing = mr.route_swarm(pool, mr.DEFAULT_CATALOG)
    cs = routing["cost_summary"]
    box_w = 78
    hdr = f"  {'ROLE'.ljust(20)}{'PRIMARY AI'.ljust(23)}{'COST'.ljust(8)}{'FIT'.ljust(7)}{'BACKUP'}"
    rows: list[tuple[str, int]] = [
        ("", 0),
        (f"  {ORANGE('ROLE'.ljust(20))}{WHITE('PRIMARY AI'.ljust(23))}{MUTED('COST'.ljust(8))}{CYAN('FIT'.ljust(7))}{MUTED('BACKUP')}", len(hdr)),
        (MUTED("  " + "─" * (box_w - 4)), box_w - 2),
    ]
    for item in routing["assignments"]:
        fb = (item["fallback_chain"][0] if item["fallback_chain"] else "none")[:16]
        cost_s = f"{item['relative_cost']:.2f}x"
        fit_s = f"{item['role_fit_score']:.1f}"
        plain = f"  {item['role'].ljust(20)}{item['primary_model'].ljust(23)}{cost_s.ljust(8)}{fit_s.ljust(7)}{fb}"
        rend = f"  {WHITE(item['role'].ljust(20))}{GREEN(item['primary_model'].ljust(23))}{MUTED(cost_s.ljust(8))}{CYAN(fit_s.ljust(7))}{MUTED(fb)}"
        rows.append((rend, len(plain)))
    rows.append((MUTED("  " + "─" * (box_w - 4)), box_w - 2))
    sv = f"{cs['estimated_savings_vs_flagship_pct']}% ({cs['weighted_swarm_cost_index']}x vs {cs['single_flagship_cost_index']}x)"
    sv_plain = f"  Est. Savings :  {sv}"
    rows.append((f"  {WHITE('Est. Savings :')}  {ORANGE(sv)}", len(sv_plain)))
    rows.append(("", 0))
    print("\n")
    draw_box(rows, box_w)
    input(center_pad(40) + MUTED("\n  Press Enter to return..."))


def show_logs() -> None:
    wipe_transition("RECENT ACTIVITY")
    clear()
    rows: list[tuple[str, int]] = [("", 0), (f"   {ORANGE('RECENT TASKS')}", 15), (MUTED("  " + "─" * 62), 64)]
    if not DISPATCH_LOG.exists():
        rows.append((MUTED("   (no runs yet)"), 16))
    else:
        for raw in DISPATCH_LOG.read_text(encoding="utf-8").splitlines()[-6:]:
            try:
                rec = json.loads(raw)
                ts = str(rec.get("timestamp", ""))[11:19]
                role = str(rec.get("role", "?"))[:16].ljust(17)
                model = str(rec.get("selected_model") or "none")[:16].ljust(17)
                st_r = str(rec.get("status", "?"))[:15]
                st = GREEN(st_r) if "OK" in st_r else AMBER(st_r)
                plain = f"   {ts}  {role}{model}{st_r}"
                rows.append((f"   {MUTED(ts)}  {WHITE(role)}{CYAN(model)}{st}", len(plain)))
            except Exception:
                continue
    rows.append(("", 0))
    rows.append((f"   {ORANGE('RECENT GRAPHS')}", 16))
    rows.append((MUTED("  " + "─" * 62), 64))
    if not GRAPH_TRACE.exists():
        rows.append((MUTED("   (no graph runs yet)"), 22))
    else:
        for raw in GRAPH_TRACE.read_text(encoding="utf-8").splitlines()[-4:]:
            try:
                rec = json.loads(raw)
                ts = str(rec.get("timestamp", ""))[11:19]
                nb = f"{rec.get('branches_created', 0)}b"
                tk = str(rec.get("task", ""))[:42]
                plain = f"   {ts}  {nb}  {tk}"
                rows.append((f"   {MUTED(ts)}  {ORANGE(nb)}  {WHITE(tk)}", len(plain)))
            except Exception:
                continue
    rows.append(("", 0))
    print("\n")
    draw_box(rows, 66)
    input(center_pad(40) + MUTED("\n  Press Enter to return..."))


def add_custom_provider() -> None:
    wipe_transition("CUSTOM PROVIDER")
    clear()
    print("\n")
    mid = input(center_pad(52) + MUTED("  Alias ID (e.g. my-model): ")).strip()
    base_url = input(center_pad(52) + MUTED("  Base URL (e.g. https://api.groq.com/openai/v1): ")).strip()
    model_name = input(center_pad(52) + MUTED(f"  Model name [{mid}]: ")).strip() or mid
    env_key = input(center_pad(52) + MUTED("  Env var name [TODO_API_KEY]: ")).strip() or "TODO_API_KEY"
    cost_str = input(center_pad(52) + MUTED("  Relative cost [0.5]: ")).strip() or "0.5"
    if not mid or not base_url:
        return
    try:
        entries = json.loads(PROVIDERS_FILE.read_text(encoding="utf-8")) if PROVIDERS_FILE.exists() else []
    except Exception:
        entries = []
    entries.append({
        "id": mid, "vendor": "Custom", "base_url": base_url,
        "model": model_name, "api_key_env": env_key, "relative_cost": float(cost_str),
    })
    PROVIDERS_FILE.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    print(center_pad(52) + GREEN(f"\n  ✓ Saved '{mid}' to {PROVIDERS_FILE}."))
    input(center_pad(40) + MUTED("\n  Press Enter to return..."))


def retro_jump_game() -> None:
    """Quick turn-free retro ASCII jump arcade break (zero external deps)."""
    wipe_transition("RETRO ARCADE : BLOCK JUMPER")
    if not sys.stdout.isatty():
        return
    score = 0
    obs_x = 34
    width = 40
    for _ in range(18):
        clear()
        print("\n")
        draw_box([
            ("", 0),
            (f"   {ORANGE('TODO-SE ARCADE')}   {WHITE('SCORE: ' + str(score))}", 28 + len(str(score))),
            (MUTED("   [Enter] = RUN   |   [j + Enter] = JUMP   |   [q] = QUIT"), 59),
            ("", 0),
        ], 64)
        # Render track
        ground = ["═"] * width
        sky = [" "] * width
        obs_pos = max(0, min(width - 1, obs_x))
        act = input(center_pad(42) + MUTED("\n  action > ")).strip().lower()
        if act == "q":
            return
        jumping = act in ("j", "w", " ", "jump")
        if jumping:
            sky[5] = "M"
        else:
            ground[5] = "M"
        ground[obs_pos] = "▓"
        pad = center_pad(width + 2)
        print(pad + CYAN("".join(sky)))
        print(pad + ORANGE("".join(ground)))
        if obs_pos == 5 and not jumping:
            print("\n" + center_pad(30) + AMBER(f"  BONK! Final score: {score}"))
            break
        if obs_pos == 5 and jumping:
            score += 10
        obs_x -= random.choice([4, 5, 6])
        if obs_x < 0:
            obs_x = width - 2
            score += 5
        time.sleep(0.12)
    input(center_pad(40) + MUTED("\n  Press Enter to return..."))


def main() -> int:
    load_env_local()
    while True:
        live = da.discover_live_models()
        print_home(live)
        choice = input(center_pad(24) + ORANGE("  select > ")).strip()
        if choice == "1":
            run_single(live)
        elif choice == "2":
            run_graph_cli(live)
        elif choice == "3":
            show_routing_table(live)
        elif choice == "4":
            show_logs()
        elif choice == "5":
            manage_keys()
        elif choice == "6":
            add_custom_provider()
        elif choice == "0":
            print("\n" + center_pad(10) + MUTED("Goodbye.\n"))
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
