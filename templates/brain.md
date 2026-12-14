# Living Swarm Brain (`brain.md`) — Single Source of Truth

> **SELF-UPDATE PROTOCOL (MANDATORY FOR ALL AGENTS)**
> 1. **Read First, Always:** Every spawned subagent reads `brain.md` BEFORE opening source files or chat logs. Never dump full conversation history into worker prompts.
> 2. **Atomic Auto-Updates:** `note-taker` (during Discovery/Feedback) and `orchestrator` / `task-dispatcher` (during Gates & Sprints) MUST patch this file immediately after:
>    - Every user turn that adds, changes, or rejects a requirement (*"Yeah, I don't like that, change that to that"*)
>    - Every Gate sign-off or revision request (`Gate 0 → Gate 6`)
>    - Every locked architectural, schema, or UI token decision
>    - Every completed Scrum Sprint ticket, QA audit finding, or bug fix
> 3. **Size Discipline (Anti-Context-Rot):** Keep `brain.md` concise (**≤ 200 lines**). Compress resolved discussions into 1-line locked invariants; offload deep code/diagram details to `docs/`, `sprints/`, and `graphify-out/` and link them here by file path.
> 4. **Single-Writer Lock:** Only `note-taker` (Discovery) or `orchestrator` (Engineering) writes to `brain.md`. Parallel workers return structured 5-line delta blocks; the writer merges them atomically to prevent merge conflicts.

**Project Name:** `<Project Name>`
**Swarm Status:** `[DISCOVERY | GATES 1-5 | SPRINT N | COMPLETED]`
**User Satisfaction State:** `[EXPLORING | REFINING | APPROVED]`
**Last Updated:** `<YYYY-MM-DD HH:MM UTC>` by `<agent-role>` (Turn `#<N>`)

---

## 1. Client Plain-English Vision (Zero Technical Jargon)
- **What We Are Building:** `<1–2 plain sentences describing the product in everyday language>`
- **Who Uses It (Primary Actors):** `<e.g., Shopper, Store Owner, Support Staff>`
- **External Services (Right Actors):** `<e.g., Payment Gateway, Email/SMS Provider>`
- **Definition of Success (User's Own Words):** `<What the user must see and feel to say "Yes, ship it!">`
- **Top Measurable NFRs (FURPS+):**
  1. **Performance:** `<e.g., Page load < 1.5s, checkout < 2s>`
  2. **Security & Reliability:** `<e.g., Role-based access, hashed passwords, 99.9% uptime>`
  3. **Stack / Constraints (`+`):** `<e.g., Java 21 + JavaFX + PostgreSQL | Next.js + Supabase>`

---

## 2. Confirmed Facts vs. Open Questions & Change Log
> Maintained live by `note-taker` and `gap-questioner` during the 3-Agent Human Client-Call Loop.

### Confirmed Decisions (Locked)
- `[C-01]` `<Confirmed requirement or user preference>`
- `[C-02]` `<Confirmed workflow or constraint>`

### Open Questions / Blind Spots (Pending User Answer)
- `[Q-01]` `<Unresolved edge case or missing business rule flagged by gap-questioner>`
- `[Q-02]` `<Clarification needed before locking next Gate>`

### User Feedback & Change-Request Delta Log
> Every *"I don't like that, change X to Y"* is logged here before re-dispatching workers so no old assumption resurfaces.
- `[CR-01 | YYYY-MM-DD]` **Changed:** `<Old behavior/UI>` → **To:** `<New behavior/UI>` | **Affected Gate/Artifact:** `<e.g., Gate 5 prototype/index.html>` | **Status:** `[QUEUED | APPLIED | VERIFIED]`

---

## 3. Model-Agnostic Routing Roster & Quota Fallback Chain
> Used by `task-dispatcher` to route each role to the right cost/reasoning tier and seamlessly recover from `429` / quota limits.

| Agent Role | Squad | Primary Tier | Fallback Chain (on `429`/Timeout) | Write Scope (File Lock) |
| :--- | :--- | :--- | :--- | :--- |
| `client-liaison` | Client Call | Balanced (`Claude Sonnet` / `Gemini Flash` / `Qwen`) | `DeepSeek` → `Flash-Lite` | User chat only (read-only) |
| `note-taker` | Client Call | Ultra-Light (`Flash-Lite` / `Qwen-Fast` / `Haiku`) | `DeepSeek-Chat` → `Flash` | `brain.md` (Discovery lock) |
| `gap-questioner` | Client Call | Balanced (`Gemini Flash` / `DeepSeek-R1` / `Sonnet`) | `Qwen-Max` → `Flash` | Read-only (returns gap list) |
| `task-dispatcher` | Core Router | Small/Fast (`Flash-Lite` / `Qwen-Fast` / `Haiku`) | `Flash` → `DeepSeek` | `brain.md` (Engineering lock), `sprints/SPRINT_BOARD.md` |
| `analyst` | Scrum Swarm | Balanced (`Flash` / `Sonnet` / `DeepSeek`) | `Qwen` → `Pro` | `docs/uml/01_*`, `docs/uml/02_*` |
| `architect` | Scrum Swarm | Heavy (`Pro` / `Opus` / `DeepSeek-R1`) | `Sonnet` → `Qwen-Max` | `docs/uml/03_*`, `docs/uml/04_*` |
| `ui-prototype` | Scrum Swarm | Balanced + Image (`Sonnet` / `Flash` + `Image Model`) | `Qwen` → `Pro` | `prototype/*`, `assets/*` |
| `dev` (parallel) | Scrum Swarm | Balanced Coder (`Qwen-Coder` / `Sonnet` / `DeepSeek`) | `Flash` → `Pro` | Disjoint `src/<module>/*` per ticket |
| `qa-audit` | Scrum Swarm | Ultra-Light Verifier (`Flash-Lite` / `Haiku` / `Qwen-Fast`) | `DeepSeek` → `Flash` | `tests/*`, QA scorecard output |

---

## 4. Gate Sign-Off Ledger (Pushback-First Enforcement)
> **Rule:** Coding (`Gate 6`) CANNOT start until Gates `0–5` are marked `APPROVED` by the Human Admin.

| Gate | Deliverable Artifact | Owner | Rev | Status | Admin Sign-Off |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Gate 0** — Discovery & Vision | `brain.md` (Sections 1–2) | Client Squad | v1 | `[PENDING]` | `[ ]` |
| **Gate 1** — FURPS+ & Use Cases | `docs/uml/01_use_cases.md` | `analyst` | v0 | `[LOCKED]` | `[ ]` |
| **Gate 2** — Domain Model & SQL `*..*` | `docs/uml/02_domain_model.md` | `analyst` | v0 | `[LOCKED]` | `[ ]` |
| **Gate 3** — SSD, Design SD & DCD | `docs/uml/03_interactions_dcd.md` | `architect` | v0 | `[LOCKED]` | `[ ]` |
| **Gate 4** — Pkg/Comp/Deploy/Activity | `docs/uml/04_architecture.md` | `architect` | v0 | `[LOCKED]` | `[ ]` |
| **Gate 5** — Interactive HTML Prototype | `prototype/index.html` | `ui-prototype` | v0 | `[LOCKED]` | `[ ]` |
| **Gate 6** — Scrum Sprints & QA | `sprints/SPRINT_BOARD.md` | `dev` + `qa-audit` | v0 | `[LOCKED]` | `[ ]` |

---

## 5. Locked Architectural, Domain & UI Invariants
> Agents MUST treat these as hard constraints. Any deviation requires an explicit Change Request (`[CR-XX]`) approved by Admin.

- **Layering Boundary:** `presentation -> application -> domain <- infrastructure` (Domain has ZERO UI/SQL imports)
- **Resolved `*..*` Relationships:** `<e.g., Order 1—* OrderItem *—1 Product (verified with SQL rows)>`
- **Applied GRASP & GoF Patterns:** `<e.g., Controller, Creator, Strategy (Pricing), Adapter (Payment), Repository (JDBC)>`
- **UI Design Tokens:** Primary `#1700D1` | Accent `#C8FF2E` | Canvas `#0A0A0C` | Success `#22C55E` | Copy: `100% Black-Box`
- **User Code Formatting Profile (`references/CODE_STYLE_PROFILE.md`):**
  - `variable_naming`: `<full_camelCase | short_concise (s, sum, amt) | snake_case | custom>`
  - `class_naming`: `<PascalCase>` | `method_naming`: `<camelCase>` | `constant_naming`: `<UPPER_SNAKE_CASE>`
  - `indentation`: `<4 spaces | 2 spaces>` | `brace_style`: `<K&R same-line | Allman next-line>`
  - `comment_style`: `<minimal_why_only | none | javadoc_public>` | `coding_tone`: `<clean_direct>`
- **Graphify Knowledge Index:** `graphify-out/GRAPH_REPORT.md` (Last synced: `<YYYY-MM-DD>` | God Nodes: `<Top 3–5 symbols>`)

---

## 6. Active Scrum Sprint State
- **Current Sprint:** `Sprint <N>` — **Goal:** `<1-sentence vertical slice goal>`
- **Backlog Source:** `sprints/SPRINT_BOARD.md`
- **Active Tickets (Right-to-Left Leaf → Controller Execution):**

| Ticket ID | User Story / Slice | Owner | Owned Files (Lock) | Dev Status | Small Verifier QA |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `T-01` | `<Domain entity + unit tests>` | `dev-1` | `src/domain/X.java` | `[TODO]` | `[PENDING]` |
| `T-02` | `<Repository interface + JDBC DAO>` | `dev-2` | `src/infrastructure/XDao.java` | `[TODO]` | `[PENDING]` |
| `T-03` | `<Controller + Thin UI hookup>` | `dev-1` | `src/application/XCtrl.java` | `[BLOCKED by T-01,T-02]` | `[PENDING]` |

- **Current Blockers / Decisions Needed from Admin:** `<None | List specific blocker>`
- **Next Sprint Preview:** `Sprint <N+1>` — `<Next 2–3 Use Cases>`

---

## 7. Auto-Appended Lessons, Bug Fixes & Error-Prevention Log
> Updated automatically after every bug fix, QA rejection, user correction, or Sprint Retrospective. Never delete entries; compress old ones into invariants when > 15 lines.

- `[YYYY-MM-DD | INIT]` Project brain initialized. Follow Pushback-First and Right-to-Left coding.
