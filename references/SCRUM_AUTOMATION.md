# Scrum Automation, Right-to-Left Coding & 3-Tier / JDBC Standards

Load this reference during **Gate 6 (Scrum Sprint Execution & QA Audit)**.

---

## 1. AI-Native Scrum Lifecycle (Zero Drift, Maximum Visibility)
1. **Product Backlog (`sprints/SPRINT_BOARD.md`):** Every approved Use Case from Gate 1 becomes a prioritized User Story (`As a <Actor>, I want <Use Case> so that <Business Goal>`) with explicit Acceptance Criteria from the Fully Dressed Postconditions & Extensions.
2. **Sprint Planning:** Pull 2–4 cohesive stories into **Sprint N**. Assign each story to `dev-agent` + `qa-audit-agent` with exact references to the approved SD & DCD.
3. **Right-to-Left Execution (`Leaf → Controller`):**
   - **Never start coding from the UI or Controller!**
   - Start from the **RIGHTMOST leaf classes** on the Design SD (classes with only incoming arrows and zero outgoing arrows) → Domain Entities → Strategy/Repository Interfaces → Infrastructure Adapters / DAOs → Controller → Thin UI View!
   - **1-to-1 SD → Code Mapping:**
     * Every incoming solid arrow on `:ClassB` = a method defined in `ClassB`.
     * Every outgoing arrow from `:ClassA` to `:ClassB` = a field or parameter reference in `ClassA`.
     * Every `<<create>>` arrow = `new ClassB(...)`.
     * Every `loop` = `for` / `while` / `do-while`; every `alt` = `if / else`.
4. **Daily / Story Admin Checkpoint:** After each completed vertical slice, `orchestrator` posts a **5-line Admin Update**:
   - Completed Story ID & files touched
   - Tests run & pass/fail count
   - Any architectural decision or blocker requiring Admin input
   - Next story queued
5. **Sprint Review & Retrospective:** Demo working code against the Gate 5 HTML Prototype & Acceptance Criteria; log any discovered traps into `brain/PROJECT_BRAIN.md` so the swarm never repeats a mistake!

---

## 2. Clean 3-Tier / Hexagonal Code Boundaries
```text
src/
├── presentation/     # Thin Views (JavaFX / React / CLI) — ZERO SQL, ZERO business math!
├── application/      # Use-Case Controllers & Port Interfaces (Repository, PaymentGateway)
├── domain/           # Pure Business Entities, Value Objects, Domain Rules (ZERO framework imports!)
└── infrastructure/   # Concrete Adapters (MySQL/Postgres DAO, Email, Payment APIs, File I/O)
```

## 3. Database & JDBC CRUD Guardrails (Mandatory)
- **Always use `PreparedStatement` with `?` placeholders** (1-indexed: `ps.setInt(1, id)`) to eliminate SQL injection.
- **Always use `try-with-resources`** so `Connection`, `PreparedStatement`, and `ResultSet` never leak.
- **`executeQuery()`** for `SELECT` (returns `ResultSet`, iterate via `while (rs.next())`).
- **`executeUpdate()`** for `INSERT`, `UPDATE`, `DELETE` (returns affected row count).
- **Transactions:** Wrap multi-table writes in `con.setAutoCommit(false)` → `commit()` / `rollback()`.
- **Swappable Persistence:** Hide concrete DB drivers (`MySQL`, `Oracle`, `PostgreSQL`, `SQLite`) behind a `Repository` / `PersistenceHandler` interface (Protected Variations).
