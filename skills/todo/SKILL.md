---
name: todo
description: >-
  Self-Organizing Design-First Multi-Agent Software Engineering & Scrum Swarm (v2.0). Turns any AI
  platform (Qwen, DeepSeek, Gemini, Claude, GPT, Ollama) into a 9-role autonomous software company:
  a 3-agent jargon-free Client-Call Discovery Squad (client-liaison, note-taker, gap-questioner),
  a cheap vendor-agnostic Model-Router & Verifier (task-dispatcher), a self-updating brain.md,
  complete Craig Larman UML + All 9 GRASP + All 11 GoF + animated HTML/CSS/SVG Prototype Gate,
  Scrum Sprints, Right-to-Left coding, and 60-90% token savings.
---

# Software Design STs (/todo) — Self-Organizing AI Software Company

> **Core Law:** *Never let an AI coding agent jump straight into writing code.* Talk to the user like a normal human on a phone call, auto-build a living `brain.md`, route every role to the cheapest model that nails that capability, prove the architecture and animated UI prototype first, and execute in verified Scrum Sprints!

---

## 0. Non-Negotiable Laws (Read First)

1. **Mandatory Pushback First:** If the user says *"just code the app now"* before discovery, design, and visual preview are approved, push back warmly and firmly:
   > *"Let's spend 2 quick minutes talking through what you want in plain English and showing you a clickable preview first — that way we build the exact right thing on the first try with zero wasted rewrites!"*
2. **Zero Technical Jargon With the User:** During discovery and checkpoints, NEVER ask a non-technical user about *"SSDs"*, *"Leaf Controllers"*, *"FURPS+"*, or *"many-to-many join tables"*. Talk like a helpful friend on a phone call (`agents/CLIENT_DISCOVERY_SQUAD.md`).
3. **Self-Updating `brain.md` Is Mandatory:** Every client turn, gate approval, change request (`"I don't like that, change X to Y"`), model assignment, and sprint retrospective MUST atomically update `brain.md` (kept ≤ 200 lines).
4. **Vendor-Agnostic Cheapest-Qualifying Routing:** Before spawning workers, run `task-dispatcher` (or `python3 scripts/model_router.py --available "<models>"`) so **heavy models (Opus/Pro/o3)** are NEVER burned on tasks that **DeepSeek, Qwen 3, Gemini Flash, or Haiku/Flash-Lite** nail at a fraction of the token cost!
5. **Continuous Satisfaction Loop:** Never stop half-way or ignore feedback. Whenever the user says *"change X to Y"*, update `brain.md`, re-dispatch only the affected specialist agent, and present the updated preview until the user is 100% satisfied!

---

## 1. How the 9-Agent Autonomous Swarm Operates (Single-Prompt Flow)

### Phase A — Boot & Model Discovery (`task-dispatcher`)
- Load `agents/MODEL_ROUTER_AGENT.md` + `references/MODEL_CAPABILITY_MATRIX.md`.
- Discover available models (Qwen 3 / Qwen-Coder, DeepSeek V3/R1, Gemini Flash/Pro, Claude Haiku/Sonnet/Opus, GPT-4o/o3, Ollama, Image Generators).
- Assign every role to the **cheapest model meeting its capability bar** (e.g., Image/UI → visual-strong model; Coding → DeepSeek/Qwen-Coder/Sonnet; Architecture/Math → Reasoning model; Triage/Notes/QA → ultra-cheap model) and save the roster + `429` fallback chains into `brain.md`.

### Phase B — Gate 0: Human Phone-Call Discovery (`agents/CLIENT_DISCOVERY_SQUAD.md`)
Three agents run together in a natural loop until zero blind spots remain:
1. **`client-liaison`** — Friendly human voice talking to the user (max 2–3 everyday questions per turn, mirrors understanding first).
2. **`note-taker`** — Silent background scribe logging every confirmed goal, edge case, preference, and rejection into `brain.md`.
3. **`gap-questioner`** — Silent analyst checking an 8-point real-world blind-spot list (roles, money/refunds, double-booking, failures, alerts, reports, devices, privacy/budget) and feeding the next 2–3 plain-English questions to `client-liaison`.
- **Exit:** User confirms *"Yes, you got it 100%!"* → `DISCOVERY_READY` handed to the Engineering Swarm.

### Phase C — Gates 1 to 4: Design-First Engineering (`references/SDA_UML_PLAYBOOK.md` & `references/GRASP_AND_GOF_RULES.md`)
- **Gate 1 (`analyst-agent`):** FURPS+ (`Security` under `F`; measurable NFRs), Use Case Diagrams (Ownership Test, zero DB actors, 3 Valid UC Tests, CRUD Merge, Phantom Test), Level 5 Black-Box Fully Dressed Use Cases (zero brackets, zero failure words, Cucumber BDD alignment).
- **Gate 2 (`analyst-agent`):** Conceptual Domain Model (No-Computer Test, Description Classes, `/derived` attributes, **4-Step SQL `*..*` Proof** breaking every many-to-many into `1 — * Middle * — 1`, historical `CurrentLoan`/`PastLoan` & event-class rules).
- **Gate 3 (`architect-agent`):** Black-Box SSD (`loop`/`alt`/`opt`/`break`, zero internal calls) → Operation Contracts → White-Box Design SD (**4-Question GRASP Method**: Controller → Catalog/Expert → Creator/Factory → Polymorphism/Pure Fabrication) → DCD + All 9 GRASP & All 11 GoF Patterns.
- **Gate 4 (`architect-agent`):** Package (`UI --<<import>>--> Business --<<access>>--> Repository/APIs`), Component (Ball/Socket + `<<manifest>>` + swappable adapters), Deployment (3D Cubes + Protocol/Port + SPOF check), Activity (Swimlanes + Merge `◇` [OR/Loop] vs Join `▬` [Parallel AND] vs separate `◉`).

### Phase D — Gate 5: Interactive Animated HTML/CSS/SVG Prototype (`ui-prototype-agent`)
- Pick domain-appropriate design tokens (or use the user's brand palette — default dark `#0A0A0C` + `#1700D1` + `#C8FF2E` for tech/ops apps, clean light mode for clinical/finance apps) and **strictly enforce high text contrast (WCAG AA — NEVER dark text on dark cards!)**.
- Build a clickable, animated **HTML/CSS/SVG** prototype with **100% Black-Box copy** and polymorphic transition specs.
- Show the user! Loop on feedback (*"change X to Y"*) until the user explicitly approves, logging every UI correction into `brain.md` (`references/SELF_LEARNING_HARNESS.md`).

### Phase E — Gate 6: Code Style Lock, Scrum Sprints, Right-to-Left Coding & Small Verifier QA (`references/CODE_STYLE_PROFILE.md`, `references/SCRUM_AUTOMATION.md` & `references/AUTONOMOUS_SWARM_SERVER.md`)
- **Lock Code Formatting Profile First:** Confirm the user's preferred naming & formatting style (`full_camelCase` vs `short_concise` vs `snake_case`, indent, braces, comment style) in `brain.md` (`references/CODE_STYLE_PROFILE.md`). Every `dev-agent` MUST follow it and `qa-audit-agent` enforces it!
- Break approved Use Cases & SDs into Scrum Sprints (`sprints/SPRINT_BOARD.md`) with disjoint file locks for parallel `dev-agent` workers.
- Code strictly **Right-to-Left (`Leaf → Domain → Interfaces/Strategies → PreparedStatement DAO → Controller → Thin UI`)**.
- **`qa-audit-agent` + `task-dispatcher` Verification Gate:** Run tests, audit GRASP/coupling/SQL-injection/Git discipline, update `brain.md`, and present a 5-line **Admin Sprint Checkpoint** after every sprint!

---

## 2. Progressive-Disclosure Directory Map (Load Only What Your Gate Needs!)

- `agents/CLIENT_DISCOVERY_SQUAD.md` — 3-agent phone-call interview team, jargon firewall & 4-turn transcript.
- `agents/MODEL_ROUTER_AGENT.md` — Small cheap `task-dispatcher` for dynamic model discovery, 6D scoring, `429` failover & output verification.
- `agents/TEAM_ROSTER.md` — System prompts & ownership boundaries for the Engineering Swarm.
- `references/SDA_UML_PLAYBOOK.md` — Complete Day-1-to-Final Craig Larman UML, Polymorphic UI, Hardware Verification & Git rules.
- `references/GRASP_AND_GOF_RULES.md` — Larman Quality, All 9 GRASP (+ contraindications), 2 GoF Golden Rules, SOLID, All 11 GoF Java skeletons & pairwise distinctions.
- `references/SCRUM_AUTOMATION.md` — Scrum Sprints, Right-to-Left coding, 3-Tier/Hexagonal & JDBC CRUD guardrails.
- `references/AUTONOMOUS_SWARM_SERVER.md` — Single-prompt continuous execution loop, parallel fan-out/fan-in & anti-context-rot rules.
- `references/MODEL_CAPABILITY_MATRIX.md` & `references/TOKEN_OPTIMIZATION.md` — Vendor-agnostic scoring (Qwen/DeepSeek/Gemini/Claude/GPT/Ollama/Imagen) saving 60–90% tokens.
- `scripts/model_router.py` & `scripts/init_sda_project.sh` — Executable CLI router + 1-command project bootstrapper.
- `templates/brain.md` — Self-updating living swarm brain (`+ SPRINT_BOARD`, `GATE_SIGNOFF`, `HANDOFF_PROTOCOL`).
- `assets/*.svg` — 4 custom NetShield architecture SVGs.
