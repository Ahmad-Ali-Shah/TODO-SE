---
description: Launch Software Design STs (/todo) — Design-First Multi-Agent Discovery, UML, Prototype & Scrum Automation
---

Activate the **Software Design STs** (`/todo`) plugin immediately for the user's request: `$ARGUMENTS`.

1. Read `skills/todo/SKILL.md` (located in `.agents/skills/todo/SKILL.md` or `~/.gemini/config/plugins/software-design-sts/skills/todo/SKILL.md`).
2. **Pushback First:** Do NOT jump into writing code.
3. **Boot Model Router (`task-dispatcher`):** Run or follow `agents/MODEL_ROUTER_AGENT.md` (`scripts/model_router.py`) to assign each specialist role to the cheapest qualifying model available (Qwen, DeepSeek, Gemini, Claude, GPT, Ollama, Image models).
4. **Start the 3-Agent Client-Call Discovery Squad (`agents/CLIENT_DISCOVERY_SQUAD.md`):**
   - `client-liaison` talks to the user in warm, everyday, jargon-free English (2–3 simple questions at a time — NEVER mention SSD, Leaf Controller, FURPS+, or SQL join tables).
   - `note-taker` silently initializes/updates `brain.md` (`templates/brain.md`).
   - `gap-questioner` silently checks for missing real-world edge cases until the user is 100% satisfied.
5. **Run Gates 1 → 6 with Admin Sign-Off at every gate:**
   - Gate 1–4: Craig Larman UML (Use Cases, Domain Model + SQL `*..*` Proof, SSD, Design SD, DCD, Package, Component, Deployment, Activity) + All 9 GRASP & 11 GoF Patterns.
   - Gate 5: Interactive Animated HTML/CSS/SVG Prototype (get user sign-off BEFORE coding!).
   - Gate 6: Scrum Sprints + Right-to-Left (`Leaf → Controller`) coding + Small Verifier QA + Admin Checkpoints!
