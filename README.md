<p align="center">
  <img src="./assets/logo.svg" alt="Software Design STs — /todo Robot Logo" width="200" />
</p>

<h1 align="center">Software Design STs (<code>/todo</code>)</h1>

<p align="center">
  <b>Design-First Multi-Agent Software Engineering &amp; Scrum Plugin for Any AI Tool</b><br />
  Type <code>/todo</code> in any AI coding agent to interview like a human, auto-update <code>brain.md</code>, route to the cheapest capable models, prove UML + animated HTML prototypes first, and ship clean code in Scrum sprints.
</p>

---

## Install in 1 Command

Run this inside any project folder (attaches `/todo` globally and to your current repo):

```bash
curl -sSL https://raw.githubusercontent.com/Ahmad-Ali-Shah/TODO-SE/main/install.sh | bash
```

Or clone and run locally:

```bash
git clone https://github.com/Ahmad-Ali-Shah/TODO-SE.git
bash TODO-SE/install.sh
```

> Use `--global` to install system-wide only, or `--project` to attach to the current folder only.

---

## How to Include & Trigger `/todo` in Any AI Tool

| AI Tool | Where `install.sh` Attaches | How You Trigger It |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/plugins/software-design-sts/` & `.agents/skills/todo/` | Type `/todo <your idea>` |
| **Claude Code** | `~/.claude/commands/todo.md` & `.claude/commands/todo.md` | Type `/todo <your idea>` |
| **Gemini CLI** | `~/.gemini/commands/todo.toml` & `.gemini/commands/todo.toml` | Type `/todo <your idea>` |
| **Cursor / Windsurf** | `.cursor/rules/todo.mdc` | Type `/todo <your idea>` |
| **Codex / Copilot / OpenCode / Any Agent** | `AGENTS.md` & `.agents/skills/todo/SKILL.md` | Type `/todo <your idea>` |

---

## Optional: Pick the Cheapest Models Automatically

Works with **Qwen 3, DeepSeek, Gemini, Claude, GPT, Ollama, and Image models** — never burns expensive tokens on simple tasks:

```bash
python3 .agents/skills/todo/scripts/model_router.py \
  --available "qwen3,deepseek-v3,gemini-flash,claude-opus,imagen-3"
```

---

## What Happens When You Type `/todo`

1. **Phone-Call Discovery (Zero Jargon):** A 3-agent squad (`client-liaison`, `note-taker`, `gap-questioner`) chats with you in simple everyday words and updates `brain.md` automatically.
2. **Smart Model Routing:** A tiny cheap `task-dispatcher` assigns each role to the cheapest model that nails that capability (with automatic `429` failover).
3. **Design Before Code:** Builds Use Cases, Domain Model (breaking every many-to-many with SQL proof), SSD, Design SD, DCD, Package, Component, Deployment, and Activity diagrams using GRASP & GoF patterns.
4. **Animated HTML Preview First:** Shows you a clickable HTML/CSS/SVG prototype and loops until you say *"Approved"*.
5. **Your Code Style + Scrum Sprints & QA:** Locks your exact coding & naming preference (`full camelCase`, short concise vars like `s`/`sum`, `snake_case`, braces, comments) in `brain.md`, codes Right-to-Left (`Leaf -> Controller`), verifies every task with a cheap QA auditor, and updates you at every sprint checkpoint.

---

<h2 align="center">Proof</h2>

<p align="center">
  <img src="./assets/proof/01_install.png" alt="1-Command Install Across All AI Tools" width="820" /><br />
  <sub>1. One-command install attaching <code>/todo</code> globally and per-project</sub>
</p>

<p align="center">
  <img src="./assets/proof/02_pushback_chat.png" alt="/todo Pushback-First & Jargon-Free Discovery" width="820" /><br />
  <sub>2. Pushback-First refusal to code blindly + plain-English discovery + auto-created <code>brain.md</code></sub>
</p>

<p align="center">
  <img src="./assets/proof/03_use_cases.png" alt="Gate 1 FURPS+ & Craig Larman Use Cases" width="44%" />
  &nbsp;
  <img src="./assets/proof/03b_domain_model.png" alt="Gate 2 Conceptual Domain Model" width="44%" /><br />
  <sub>3. Measurable FURPS+ Use Cases &amp; Conceptual Domain Model (zero methods, broken <code>*..*</code>)</sub>
</p>

<p align="center">
  <img src="./assets/proof/03c_design_sd.png" alt="Gate 3 White-Box Design Sequence Diagram (4-Question GRASP)" width="820" /><br />
  <sub>4. White-Box Design Sequence Diagram applying 4-Question GRASP + GoF Strategy / Factory / Observer / Adapter</sub>
</p>

<p align="center">
  <img src="./assets/proof/04_html_prototype.png" alt="Clickable Animated HTML Prototype Before Coding" width="820" /><br />
  <sub>5. Clickable HTML/CSS/SVG prototype shown for approval before writing backend code</sub>
</p>

<p align="center">
  <img src="./assets/proof/05_signoff_codestyle.png" alt="Gate 5 Sign-Off & Code Style Lock" width="760" /><br />
  <sub>6. Explicit Admin Sign-Off + user-selectable code style before Sprint 1 coding</sub>
</p>

<p align="center">
  <img src="./assets/proof/07_todo_console.png" alt="TODO-SE Interactive Terminal Console" width="760" /><br />
  <sub>7. Interactive CLI console (<code>python3 scripts/todo_console.py</code>) — live dispatch, N-branch graph, routing plan &amp; history</sub>
</p>

---

## Interactive Console & Live Multi-Agent Scripts

```bash
python3 scripts/todo_console.py
```

- **Zero hardcoded API keys:** Fresh clones start at `0 models` in demo mode; connect any key via env vars (`GROQ_API_KEY`, `OPENROUTER_API_KEY`, `GEMINI_API_KEY`, `DEEPSEEK_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`), local Ollama (`TODO_USE_OLLAMA=1`), or any custom OpenAI-compatible endpoint (`providers.json`).
- **`scripts/dispatch_agent.py`:** Live single-task dispatcher with automatic `429`/error failover and `brain/DISPATCH_LOG.jsonl` audit log.
- **`scripts/graph_orchestrator.py`:** Dynamic `1..N` branch planner with independent Critic verification (`0–100`), selective escalation, and `brain/GRAPH_TRACE.jsonl`.

---

## Dynamic Model Router Benchmark (9 Agent Roles • 96.1% Cost Reduction)

`scripts/model_router.py` routes tasks across **9 specialist agent roles** (defined in [`agents/TEAM_ROSTER.md`](./agents/TEAM_ROSTER.md)) by matching each role's capability bar to the lowest-cost qualifying model with automatic `429` / quota failover chains.

### Reproduce Locally
```bash
python3 scripts/model_router.py --available "qwen3,deepseek-v3,gemini-flash,claude-opus,imagen-3"
```

### Measured Output (`0.584x` vs. `15.0x` Single-Flagship Cost Index → `96.1%` Savings)

| Swarm Role (9 Total) | Primary Model | Rel. Cost | Fit Score | Automatic Failover Chain |
| :--- | :--- | :---: | :---: | :--- |
| `task-dispatcher` | `deepseek-v3` | `0.50x` | `86.9` | `qwen3-235b` → `gemini-2.5-flash` → `claude-opus-4` |
| `client-liaison` | `deepseek-v3` | `0.50x` | `86.5` | `qwen3-235b` → `gemini-2.5-flash` → `claude-opus-4` |
| `note-taker` | `deepseek-v3` | `0.50x` | `87.2` | `qwen3-235b` → `gemini-2.5-flash` → `claude-opus-4` |
| `gap-questioner` | `deepseek-v3` | `0.50x` | `86.5` | `qwen3-235b` → `gemini-2.5-flash` → `claude-opus-4` |
| `analyst-agent` | `deepseek-v3` | `0.50x` | `86.5` | `qwen3-235b` → `gemini-2.5-flash` → `claude-opus-4` |
| `architect-agent` | `qwen3-235b` | `0.80x` | `90.2` | `claude-opus-4` → `deepseek-v3` → `gemini-2.5-flash` |
| `ui-prototype-agent` | `gemini-2.5-flash` + `imagen-3` | `1.00x` | `86.9` | `claude-opus-4` → `qwen3-235b` → `deepseek-v3` |
| `dev-agent` | `deepseek-v3` | `0.50x` | `90.1` | `qwen3-235b` → `claude-opus-4` → `gemini-2.5-flash` |
| `qa-audit-agent` | `deepseek-v3` | `0.50x` | `88.5` | `qwen3-235b` → `gemini-2.5-flash` → `claude-opus-4` |

- **Weighted Swarm Cost Index:** `0.584x` vs. All-Flagship (`claude-opus-4`) `15.0x` → **96.1% estimated token cost reduction** (`61.5%` on budget-only pools such as `deepseek-r1,qwen3-coder,gemini-flash-lite`).

---

## License

MIT
