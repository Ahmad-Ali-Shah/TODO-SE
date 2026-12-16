# Self-Learning Harness — Continuous Error-Prevention Loop

Every time the swarm makes a mistake, fails a QA check, or receives a user correction (*"the text is too dark on dark cards"*, *"don't use short variables"*, *"break this many-to-many"*), it **learns permanently** so the same mistake is NEVER repeated!

---

## 1. Two-Level Self-Learning Memory
1. **Project-Local Learning (`brain.md` Section 7):**
   - After every user correction, failed test, or Sprint Retrospective, `note-taker` appends a 1-line rule:
     `[LEARN-XX] Mistake: <what went wrong> -> Permanent Rule: <exact prevention check>`
2. **Cross-Project Global Learning (`~/.gemini/config/plugins/software-design-sts/memory/GLOBAL_LESSONS.md`):**
   - Reusable engineering/UI lessons (not project-specific secrets!) are also appended to `GLOBAL_LESSONS.md`.
   - At **Gate 0 Boot**, `task-dispatcher` reads the top rules from `GLOBAL_LESSONS.md` so every brand-new project automatically starts smarter than the last!

---

## 2. Pre-Seeded High-Value Lessons (Battle-Tested!)
- `[LEARN-01]` **UI Contrast Guard (WCAG AA):** On dark surfaces (`#0A0A0C` / `#121420`), NEVER leave card titles, badges, or spot IDs with inherited dark text — explicitly set high-contrast `#F8FAFC` / `#E2E8F0` foreground text and verify visually!
- `[LEARN-02]` **Adaptive Domain Aesthetics:** Do not force one hardcoded color palette onto every domain; ask or match the brand aesthetic (clean crisp light mode for healthcare/finance, bold dark + neon-lime for developer/command dashboards, or the user's custom palette).
- `[LEARN-03]` **Zero Jargon With Non-Technical Clients:** Never mention SSD, DCD, FURPS+, or join tables during Gate 0 discovery.
- `[LEARN-04]` **Verify Before Claiming Done:** Never report tests, diagrams, or HTML prototypes as passing without inspecting the rendered output or running the test suite.
