# Token Optimization & Multi-Model Routing Playbook (Save 60–80% Tokens)

AI coding agents burn massive tokens when they dump entire codebases into heavy reasoning models for trivial work. Follow these **5 engineering tricks** on every project:

---

## 1. Strict 3-Tier Model Routing Matrix

| Task Type | Model Tier | Examples | Relative Cost |
| :--- | :--- | :--- | :---: |
| **Tier 1 — Heavy Reasoning** | `Pro` / `Opus` / `o3` | Gate 3–4 GRASP/GoF architecture, complex Design SDs, hard concurrency/security bugs | `10x` (use sparingly!) |
| **Tier 2 — Fast Balanced** | `Flash` / `Sonnet` | Gate 0 Discovery, PlantUML diagrams, HTML/CSS/SVG prototypes, Right-to-Left Sprint coding | `2x` (default workhorse) |
| **Tier 3 — Ultra-Light** | `Flash-Lite` / `Haiku` | File search/grep, running unit tests, antipattern lint checks, compact Sprint summaries | `0.3x` (high-volume ops) |

**Rule:** Never run `qa-audit-agent` or boilerplate CRUD on a Tier-1 model, and never ask a Tier-3 model to invent system architecture!

---

## 2. Progressive Disclosure (Never Load Everything Upfront)
- Keep `SKILL.md` short (~150 lines). Load `references/*.md` **only when entering that specific gate**.
- Agents should NEVER read all 50 files in a repo. Read:
  1. `brain/PROJECT_BRAIN.md` (1-page compressed truth of decisions, invariants, and current gate)
  2. `graphify-out/GRAPH_REPORT.md` (if a Knowledge Graph exists — instant architecture map in 500 tokens instead of 50,000!)
  3. Only the 1–3 exact target files needed for the current Sprint ticket.

---

## 3. Compact Inter-Agent Handoffs (`templates/HANDOFF_PROTOCOL.md`)
- When `orchestrator` delegates to `dev-agent`, pass a **15-line structured brief** (Goal, Target Files, Exact SD/DCD Reference, Acceptance Criteria, Forbidden Touches) — NEVER paste 2,000 lines of chat history!
- When a worker finishes, it returns a **10-line summary** (Files Modified, Tests Verified, Blockers) and updates `brain/PROJECT_BRAIN.md`.

---

## 4. Diagram-First & Prototype-First = Zero Expensive Rewrites
- Fixing a broken many-to-many relationship or Bloated Controller in a **30-line PlantUML diagram** costs ~400 tokens.
- Fixing that same mistake *after* writing 2,000 lines of backend + UI code costs **40,000+ tokens**.
- **Gate 0–5 is the single biggest token saver in software engineering!**

---

## 5. Surgical Edits & Output Discipline
- Use targeted line-range reads and patch edits (`edit_file`) instead of rewriting entire 500-line files.
- Write concise, high-signal Admin updates — no filler intros or repeating unchanged code blocks.
