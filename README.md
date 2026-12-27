<p align="center">
  <img src="./assets/todo_se_banner.svg" alt="TODO SE : Plan, Route, Verify and Ship by Ahmad Ali Shah" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Ahmad-Ali-Shah/TODO-SE/stargazers">
    <img src="https://img.shields.io/github/stars/Ahmad-Ali-Shah/TODO-SE?style=flat-square&color=FF5500&labelColor=0B0B0D" alt="GitHub Stars" />
  </a>
  &nbsp;
  <a href="https://github.com/Ahmad-Ali-Shah">
    <img src="https://img.shields.io/badge/Author-Ahmad_Ali_Shah-0B0B0D?style=flat-square&labelColor=16161A" alt="Ahmad Ali Shah" />
  </a>
  &nbsp;
  <a href="https://current-portfolio-seven-sigma.vercel.app">
    <img src="https://img.shields.io/badge/Portfolio-Visit_Site-0B0B0D?style=flat-square&labelColor=16161A" alt="Ahmad Ali Shah Portfolio" />
  </a>
</p>

## What It Does

**TODO SE** by **Ahmad Ali Shah** helps you plan, design, build, and check software with AI tools in one clean flow. It stops you from wasting expensive AI calls on simple jobs and asks clear questions before building anything.

## How to Start

1. Clone the repo and open the folder:
```bash
git clone https://github.com/Ahmad-Ali-Shah/TODO-SE.git
cd TODO-SE
```
2. Open the interactive console:
```bash
python3 scripts/todo_console.py
```
3. Press **`5`** to save your own API key locally (Groq, OpenRouter, Gemini, DeepSeek, OpenAI, or Anthropic). You can also use **`6`** to connect any custom AI provider.

## How to Link to Your AI Tool

| Tool | How to Use |
| :--- | :--- |
| **Claude Code** | Run the install script, then type `/todo` with your idea |
| **Gemini CLI** | Run the install script, then type `/todo` with your idea |
| **Antigravity** | Install the plugin, then type `/todo` with your idea |
| **Cursor / Windsurf** | Copy the rule file into your project, then type `/todo` |
| **Any Other AI** | Use `python3 scripts/todo_console.py` with your own key |

## Features

1. **Plan Before Coding** : Asks simple, everyday questions first so your app matches what you actually want.
2. **Smart Model Choice** : Picks the right AI for each step instead of sending every small job to the most expensive model.
3. **Automatic Backup Switch** : If one AI hits a limit or fails, it moves to your next backup AI automatically.
4. **Dynamic Branching** : Small tasks use 1 branch while larger projects split into multiple focused branches.
5. **Independent Quality Check** : Another AI reviews the result and upgrades weak branches when needed.
6. **Saved History** : Keeps a clean log of every task, chosen AI, status, and score on your computer.

## Cost Estimate Note

Percentage savings in the routing plan are **estimates** from a static local cost catalog, not measured billing invoices:

- **vs. `gemini-2.5-pro` (`6.0x` baseline):** Weighted routed roles (`0.503x` to `0.584x`) equal **`90.3%` to `91.6%`** estimated savings (matching the `91.6%` screenshot below).
- **vs. All-Opus (`15.0x` baseline in `references/MODEL_CAPABILITY_MATRIX.md`):** Weighted routed roles (`0.50x`) equal **`96.7%`** estimated savings.
- **Single cheap role (`0.15x` vs. `6.0x`):** The `97.5%` shown in the failover screenshot applies only to that single lightweight `task-dispatcher` call, not a full project run.

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

These mocked unit tests verify routing, failover switching, and dynamic branching behavior only (no API keys required). They do not prove real API cost savings.

## Console Proof

1. **Live Console** : Shows your connected models and clean menu right in the terminal.

<p align="center">
  <img src="./assets/proof/01_home_live.png" alt="TODO SE Live Console" width="760" />
</p>

2. **API Key Vault** : Add, update, or clear any provider key directly inside the console.

<p align="center">
  <img src="./assets/proof/02_api_keys_vault.png" alt="TODO SE API Key Vault" width="760" />
</p>

3. **Backup Failover** : Shows a failed primary AI switching smoothly to the backup AI.

<p align="center">
  <img src="./assets/proof/03_live_failover_29in_27out.png" alt="TODO SE Failover Switch" width="760" />
</p>

4. **Dynamic Branching (Small Task)** : Uses only 1 focused branch when the task is simple.

<p align="center">
  <img src="./assets/proof/07_simple_ui_1branch.png" alt="TODO SE Single Branch for Simple Task" width="760" />
</p>

5. **Multi Branch Graph with Escalation** : Splits larger work into branches and upgrades any weak branch automatically.

<p align="center">
  <img src="./assets/proof/04_graph_escalation.png" alt="TODO SE Multi Branch Graph" width="760" />
</p>

6. **Routing Plan** : Shows which AI handles each role, relative cost, fit score, and backup.

<p align="center">
  <img src="./assets/proof/05_routing_plan.png" alt="TODO SE Routing Plan" width="760" />
</p>

7. **Recent Activity** : Displays clean saved logs of your recent tasks and graph runs.

<p align="center">
  <img src="./assets/proof/06_recent_activity.png" alt="TODO SE Recent Activity" width="760" />
</p>

## Chat & Design Proof

8. **One Command Setup** : Attaches `/todo` across your AI coding tools in one step.

<p align="center">
  <img src="./assets/proof/01_install.png" alt="One Command Install Across AI Tools" width="760" />
</p>

9. **Plain English Chat Discovery** : Asks clear everyday questions first and saves every decision in `brain.md`.

<p align="center">
  <img src="./assets/proof/02_pushback_chat.png" alt="Plain English Discovery Chat" width="760" />
</p>

10. **Use Cases & Domain Model** : Maps user flows and clean data structure before writing code.

<p align="center">
  <img src="./assets/proof/03_use_cases.png" alt="Use Cases Diagram" width="46%" />
  &nbsp;
  <img src="./assets/proof/03b_domain_model.png" alt="Domain Model Diagram" width="46%" />
</p>

11. **Design Sequence Diagram** : Shows how each piece talks to the next cleanly.

<p align="center">
  <img src="./assets/proof/03c_design_sd.png" alt="Design Sequence Diagram" width="760" />
</p>

12. **Clickable Preview Before Build** : Shows a working UI preview for approval first.

<p align="center">
  <img src="./assets/proof/04_html_prototype.png" alt="Clickable HTML Preview" width="760" />
</p>

13. **Sign Off & Code Style Lock** : Locks your preferred style before building starts.

<p align="center">
  <img src="./assets/proof/05_signoff_codestyle.png" alt="Sign Off and Code Style Lock" width="760" />
</p>

<br/>

<p align="center">
  If this project helps you, give it a star on <a href="https://github.com/Ahmad-Ali-Shah/TODO-SE">GitHub</a>.<br/>
  Built by <a href="https://github.com/Ahmad-Ali-Shah">Ahmad Ali Shah</a> : <a href="https://linkedin.com/in/ahmad-ali-fastianstarhash">LinkedIn</a> : <a href="https://current-portfolio-seven-sigma.vercel.app">Portfolio</a><br/>
  <b>Hope you like it :p </b>
</p>
