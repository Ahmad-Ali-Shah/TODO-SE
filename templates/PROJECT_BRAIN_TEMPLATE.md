# Project Brain — Living Single Source of Truth

> **Rule:** Every agent reads THIS file first (max ~150 lines) instead of re-reading raw chat logs or 50 source files.

## 1. Plain-English Product Vision (Gate 0 — Admin Approved: [YES / PENDING])
- **Problem We Solve:** `<1-2 plain sentences>`
- **Primary Users (Left Actors):** `<e.g., Customer, Admin>`
- **External Services (Right Actors):** `<e.g., Stripe Payment Gateway, Email Service>`
- **Top 3 Measurable NFRs (FURPS+):**
  1. Performance: `<e.g., Checkout response < 2s>`
  2. Reliability / Security: `<e.g., 99.9% uptime, BCrypt password hashing>`
  3. Implementation (`+`): `<e.g., Java 21 + JavaFX + PostgreSQL>`

## 2. Gate Sign-Off Tracker
| Gate | Artifact Path | Status | Admin Approved |
| :--- | :--- | :---: | :---: |
| Gate 0 — Discovery & Brain | `brain/PROJECT_BRAIN.md` | `[ ]` | `[ ]` |
| Gate 1 — FURPS+ & Use Cases | `docs/uml/01_use_cases.md` | `[ ]` | `[ ]` |
| Gate 2 — Domain Model & SQL `*..*` | `docs/uml/02_domain_model.md` | `[ ]` | `[ ]` |
| Gate 3 — SSD, Design SD & DCD | `docs/uml/03_interactions_dcd.md` | `[ ]` | `[ ]` |
| Gate 4 — Pkg/Comp/Deploy/Activity | `docs/uml/04_architecture.md` | `[ ]` | `[ ]` |
| Gate 5 — Animated HTML Prototype | `prototype/index.html` | `[ ]` | `[ ]` |
| Gate 6 — Scrum Sprints & QA | `sprints/SPRINT_BOARD.md` | `[ ]` | `[ ]` |

## 3. Locked Architectural Invariants & Pattern Decisions
- **Layering:** `presentation -> application -> domain <- infrastructure`
- **Broken `*..*` Relationships:** `<e.g., Order 1—* OrderItem *—1 Product>`
- **Applied GoF Patterns:** `<e.g., Strategy (Payment), Observer (Alerts), Adapter (SMS), Factory (DAO)>`
- **Design Tokens:** Primary `#1700D1`, Accent `#C8FF2E`, Surface `#0A0A0C`

## 4. Lessons & Traps Log (Updated After Every Sprint Retrospective)
- `[YYYY-MM-DD]` `<Record any bug, edge case, or constraint so no agent repeats it>`
