# Autonomous Swarm Server — Single-Prompt Operational Blueprint (v2.0)

This playbook turns Software Design STs (`/todo`) into a **wholly functioning, single-prompt autonomous server of specialized agents** synchronized by ONE self-updating persistent memory (`brain.md`) and structural code graph (`graphify`).

---

## 1. Core Architecture: Never 1 Giant Overloaded Agent

A single monolithic agent suffers from context bloat, forgets earlier user preferences, skips UML/GRASP rigor, and burns expensive frontier tokens on boilerplate. Instead, a **single user prompt** boots three coordinated subsystems:

1. **The 3-Agent Human Client-Call Squad (Front Desk):**
   - `client-liaison` — Talks to the user in natural, jargon-free English; shows visual previews; confirms satisfaction.
   - `note-taker` — Silently listens to every turn and atomically patches `brain.md` (Confirmed Facts, Open Questions, Change Requests).
   - `gap-questioner` — Continuously scans `brain.md` for missing edge cases, unstated NFRs, and hidden ambiguities, feeding 2–3 crisp plain-English questions back to `client-liaison`.
2. **The Persistent Core (`brain.md` + `task-dispatcher`):**
   - **`brain.md`** — The living, self-updating single source of truth (kept ≤ 200 lines).
   - **`task-dispatcher`** — A small, ultra-fast model-agnostic router (`Flash-Lite` / `Qwen-Fast` / `Haiku`) that reads `brain.md`, slices work into parallel tickets, assigns each ticket to the cheapest capable model tier, enforces file write-locks, and handles `429`/quota fallbacks.
3. **The Parallel Scrum Software Engineering Swarm (Factory Floor):**
   - `analyst`, `architect`, `ui-prototype`, `dev` (1..N parallel workers), and `qa-audit` (small verifier).

---

## 2. Single-Prompt Boot Sequence (End-to-End Autonomous Loop)

When the user sends **one initial prompt** (e.g., *"Build me a smart clinic booking & billing system"*):

```text
STEP 1: BOOTSTRAP
  - Check if `brain.md` exists; if not, scaffold from `templates/brain.md`.
  - Initialize `sprints/SPRINT_BOARD.md` and `graphify-out/` (if codebase exists).

STEP 2: HUMAN CLIENT-CALL LOOP (Gate 0)
  - Spawn `client-liaison`, `note-taker`, and `gap-questioner`.
  - Interview user in plain English (max 3–4 focused questions per turn).
  - After EVERY user reply: `note-taker` updates `brain.md` → `gap-questioner` checks remaining blind spots.
  - Loop until `gap-questioner` reports 0 critical blockers AND user explicitly approves the plain-English summary in `brain.md`.

STEP 3: GATED DESIGN & PROTOTYPE PIPELINE (Gates 1–5)
  - `task-dispatcher` reads `brain.md` and dispatches:
      Gate 1–2: `analyst` (FURPS+, Use Cases, Domain Model + SQL *..*)
      Gate 3–4: `architect` (SSD → Design SD → DCD, Package/Component/Deploy/Activity, GRASP/GoF)
      Gate 5:   `ui-prototype` (Clickable, animated HTML/CSS/SVG preview)
  - After each Gate: `client-liaison` presents a plain-English summary + visual preview to the User.
  - If User requests ANY change → trigger the Continuous Satisfaction Feedback Loop (Section 3).

STEP 4: AUTONOMOUS SCRUM SPRINT SERVER (Gate 6)
  - Convert approved Use Cases into a prioritized Product Backlog (`sprints/SPRINT_BOARD.md`).
  - Run Scrum Sprints (Section 6) until all backlog stories pass Small Verifier QA and Admin Sprint Review.
```

---

## 3. Continuous Satisfaction Feedback Loop ("Change X to Y")

The swarm **never** treats a deliverable as fire-and-forget. It loops until the user explicitly confirms satisfaction:

1. **User Critiques:** *"Yeah, I don't like that layout, change the sidebar to a top bar and add a quick-refund button."*
2. **Atomic Brain Patch (`note-taker`):** Immediately appends `[CR-XX]` to Section 2 of `brain.md` and updates Section 1/5 invariants so **no future worker reverts the change**.
3. **Targeted Re-Dispatch (`task-dispatcher`):** Inspects `[CR-XX]` to determine the **minimal blast radius**:
   - UI-only tweak → re-dispatch `ui-prototype` only.
   - New feature / workflow change → re-dispatch `analyst` (update Use Case) → `architect` (patch SD/DCD) → `ui-prototype` (refresh preview).
   - Code behavior tweak → create a high-priority hotfix ticket in the current Sprint for `dev` + `qa-audit`.
4. **Regenerate & Re-Present:** Worker regenerates ONLY the affected artifact; `client-liaison` presents the updated visual preview or 5-line diff and asks: *"Does this match what you wanted, or should we tweak anything else?"*
5. **Exit Condition:** Loop terminates ONLY when the User replies with explicit sign-off (`Approve` / `Looks good` / `Proceed`), at which point `brain.md` Gate Ledger flips to `APPROVED`.

---

## 4. Safe Parallel Subagent Execution Protocol

To run multiple subagents concurrently without race conditions, overwritten files, or duplicated effort:

1. **Strict Disjoint File Ownership (Write-Locks):**
   - Every parallel ticket in `brain.md` Section 6 declares an explicit `Owned Files (Lock)` glob (e.g., `dev-1` owns `src/domain/Invoice.java`, `dev-2` owns `src/infrastructure/InvoiceDao.java`).
   - Two parallel workers may NEVER write to the same file. If a shared file (e.g., `AppConfig.java` or `brain.md`) needs updates, workers return a **structured patch note** and `task-dispatcher` applies it sequentially.
2. **Isolated Workspaces for Heavy Parallel Edits:**
   - When parallel `dev` workers run builds/tests simultaneously, launch them in shared/branched workspaces (`workspace: "share"` or git worktrees) and merge verified commits into the main branch after QA passes.
3. **Compact Handoff Briefs (Max 15 Lines):**
   - `task-dispatcher` NEVER pastes raw chat history. Each worker receives ONLY:
     - Path to `brain.md` (read first)
     - Exact ticket ID & Acceptance Criteria
     - Exact target files to read/write + relevant `graphify` node IDs
     - Exact Definition of Done (command to verify)
4. **Reactive Fan-Out / Fan-In (Zero Polling):**
   - Spawn independent parallel workers in a single turn, then wait reactively for completion notifications. Never busy-poll subagents in a loop.

---

## 5. Model-Agnostic Routing & Seamless `429` / Quota Fallback

`task-dispatcher` routes work by **cognitive complexity**, not by hardcoding one vendor. Every role maps to a **Capability Tier** with an automatic fallback chain:

| Capability Tier | Best Fit Roles | Example Model Pool (Interchangeable) |
| :--- | :--- | :--- |
| **Ultra-Light / Verifier** | `note-taker`, `task-dispatcher`, `qa-audit` | `Gemini Flash-Lite` ↔ `Qwen-Fast` ↔ `Claude Haiku` ↔ `DeepSeek-Chat` |
| **Fast Balanced / Coder** | `client-liaison`, `gap-questioner`, `analyst`, `ui-prototype`, `dev` | `Claude Sonnet` ↔ `Gemini Flash` ↔ `Qwen-Coder` ↔ `DeepSeek-V3` |
| **Heavy Reasoning** | `architect` (Gates 3–4 & major escalations ONLY) | `Gemini Pro` ↔ `Claude Opus` ↔ `DeepSeek-R1` ↔ `Qwen-Max` |
| **Visual / Image** | `ui-prototype` (mockups, hero graphics, icons) | `Image Generator` ↔ `SVG Code Synthesis` |

### Zero-Loss `429` / Quota Exhaustion Protocol
When ANY subagent hits HTTP `429`, rate limit, or provider quota exhaustion:
1. **Checkpoint State:** Ensure any partial file edits are saved and log the incomplete ticket status (`[PAUSED: 429]`) in `brain.md`.
2. **Failover to Next Model in Chain:** `task-dispatcher` re-assigns the exact same compact handoff brief (plus `brain.md`) to the next available model in Section 3's Fallback Chain — **without** losing prior context because all state lives in `brain.md` and on disk.
3. **Downgrade Gracefully, Never Stall:** If Heavy Reasoning is exhausted during non-architectural work, drop immediately to Fast Balanced. Only pause and notify the User if ALL fallback providers in the chain are unavailable.

---

## 6. Automated Scrum Sprint Ceremonies (Gate 6)

Once Gates `0–5` are approved in `brain.md`, `task-dispatcher` runs strict, repeatable Scrum Sprints:

1. **Product Backlog Creation:**
   - Every approved Gate 1 Use Case becomes a prioritized User Story in `sprints/SPRINT_BOARD.md` with Acceptance Criteria copied verbatim from Fully Dressed Postconditions & Extensions.
2. **Sprint Planning:**
   - Select 2–4 cohesive stories (a shippable vertical slice).
   - Break each story into **Right-to-Left (`Leaf → Domain → Interfaces → DAO → Controller → Thin UI`)** subtasks with explicit dependency edges and disjoint file locks in `brain.md` Section 6.
3. **Parallel Sprint Execution:**
   - Fan out independent leaf/domain/DAO tickets to parallel `dev` workers (`dev-1`, `dev-2`, ...).
   - Once leaf dependencies finish, fan in and dispatch Controller + Thin UI tickets.
   - Update `brain.md` Section 6 after every completed ticket.
4. **Small Verifier QA Check (Mandatory Before Demo):**
   - Before showing anything to the Admin, `task-dispatcher` invokes the ultra-light `qa-audit` verifier to:
     - Execute unit/integration tests and record exact pass/fail counts.
     - Audit against `brain.md` Section 5 invariants (no SQL in UI, `PreparedStatement` + `try-with-resources`, no Bloated Controllers, 100% Black-Box UI copy).
     - If QA fails → auto-bounce ticket back to `dev` with exact line numbers (max 2 auto-retries before escalating to Admin).
5. **Admin Sprint Review (Interactive Demo):**
   - `client-liaison` presents a concise **5-line Admin Checkpoint** + runnable demo/preview:
     - Stories completed & QA Pass/Fail scorecard
     - How to test / visual diff against Gate 5 Prototype
     - Explicit prompt: *"Approve Sprint N, or tell me what to change?"*
   - Any critique triggers the Continuous Satisfaction Feedback Loop (Section 3).
6. **Sprint Retrospective (Auto-Learning):**
   - `task-dispatcher` appends discovered traps, edge cases, schema quirks, and user preferences to `brain.md` Section 7 (`Lessons & Error-Prevention Log`).
   - Refreshes `graphify-out/` so the next Sprint starts with an accurate structural map.

---

## 7. Preventing Context Rot Across 100+ Turns (`brain.md` + `graphify`)

Long-running autonomous projects fail when agents re-read 100 turns of stale chat or 40 full source files. This swarm eliminates context rot with a **two-layer memory architecture**:

| Memory Layer | File / Store | What It Holds | Token Cost per Worker |
| :--- | :--- | :--- | :--- |
| **Semantic & Decision Memory** | `brain.md` (≤ 200 lines) | Vision, Confirmed vs Open Gaps, Change Requests, Gate Ledger, Locked UML/GoF Invariants, Active Sprint Tickets, Error-Prevention Log | ~1,200 tokens (always fresh) |
| **Structural Code & Doc Memory** | `graphify-out/` (`graph.json` + `GRAPH_REPORT.md`) | AST/doc knowledge graph, god nodes, call/import edges, community clusters, exact file-to-symbol paths | ~300–800 tokens per targeted query |

### Anti-Rot Operating Rules
1. **Cold-Start Resilience:** Any worker (or a brand-new conversation after `/compact`) can reconstruct the entire project state in 1 read of `brain.md` + 1 targeted `graphify` query.
2. **Never Grep Blindly:** When `graphify-out/` exists, workers query the graph first (`god_nodes`, `shortest_path`, `community` neighborhood) before opening raw files.
3. **Aggressive Compaction:** Whenever `brain.md` exceeds 200 lines, `task-dispatcher` archives completed Sprint tables into `sprints/SPRINT_BOARD.md` and compresses resolved Change Requests into 1-line invariants in Section 5.
4. **Update After Every Milestone:** `brain.md` is updated after **every** user turn, gate approval, sprint ticket, and bug fix; `graphify` is refreshed after every Sprint Retrospective or major refactor.
