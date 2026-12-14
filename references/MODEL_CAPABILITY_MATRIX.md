# Vendor-Agnostic Model Capability Matrix & Cost-Saving Playbook (60–85% Savings)

> **Philosophy:** Models are interchangeable commodities with distinct strengths. Match the **task dimension** to the **cheapest model that clears the quality bar** — whether it comes from Qwen, DeepSeek, Gemini, Claude, OpenAI, Mistral, Meta/Llama, local Ollama, or a dedicated Image Generator.

---

## 1. Master Model Capability Catalog (`0–100` Scale)

Scores reflect practical engineering performance for SDA workflows. `Rel. Cost` is normalized relative to `gemini-2.5-flash` (`1.0x`), where `0.0x` = local Ollama hardware (zero API spend) and `15.0x` = frontier flagship reasoning.

| Model ID (Aliases) | Vendor / Runtime | `arch_reason` | `coding` | `ui_visual` | `math_logic` | `fast_triage` | `cost_eff` | Rel. Cost | Best-Fit Roles |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`qwen3-8b`** | Alibaba / Open | 72 | 76 | 70 | 74 | 86 | 96 | `0.15x` | `task-dispatcher`, `note-taker`, `qa-audit-agent` |
| **`qwen3-235b`** (`qwen3`) | Alibaba / Open | 90 | 91 | 84 | 90 | 84 | 82 | `0.8x` | `architect-agent`, `dev-agent`, `analyst-agent`, `gap-questioner` |
| **`qwen3-coder`** (`qwen-coder`) | Alibaba / Open | 82 | 94 | 82 | 86 | 82 | 88 | `0.6x` | **`dev-agent`**, `qa-audit-agent`, `ui-prototype-agent` |
| **`deepseek-v3`** | DeepSeek / Open | 86 | 92 | 80 | 88 | 85 | 90 | `0.5x` | **`dev-agent`**, `analyst-agent`, `client-liaison`, `gap-questioner` |
| **`deepseek-r1`** | DeepSeek / Open | 94 | 90 | 74 | 96 | 72 | 76 | `1.5x` | **`architect-agent`**, `gap-questioner` (heavy math/GRASP/GoF) |
| **`gemini-2.5-flash-lite`** (`gemini-flash-lite`) | Google | 68 | 74 | 74 | 70 | 90 | 97 | `0.15x` | **`task-dispatcher`**, **`note-taker`**, **`qa-audit-agent`** |
| **`gemini-2.5-flash`** (`gemini-flash`) | Google | 83 | 85 | 88 | 82 | 90 | 86 | `1.0x` | **`ui-prototype-agent`**, `client-liaison`, `analyst-agent`, `dev-agent` |
| **`gemini-2.5-pro`** (`gemini-pro`) | Google | 95 | 92 | 92 | 94 | 82 | 55 | `6.0x` | **`architect-agent`**, `ui-prototype-agent` (complex systems) |
| **`claude-haiku-3.5`** (`claude-haiku`) | Anthropic | 74 | 80 | 78 | 74 | 90 | 88 | `0.6x` | `task-dispatcher`, `note-taker`, `client-liaison`, `qa-audit-agent` |
| **`claude-sonnet-4`** (`claude-sonnet`) | Anthropic | 92 | 95 | 94 | 90 | 86 | 58 | `5.0x` | `dev-agent`, `ui-prototype-agent`, `architect-agent` |
| **`claude-opus-4`** (`claude-opus`) | Anthropic | 98 | 96 | 93 | 95 | 80 | 20 | `15.0x` | **`architect-agent`** (Gate 3–4 flagship & hard escalations ONLY) |
| **`gpt-4o-mini`** | OpenAI | 72 | 78 | 76 | 74 | 88 | 94 | `0.25x` | `task-dispatcher`, `note-taker`, `qa-audit-agent`, `client-liaison` |
| **`gpt-4o`** | OpenAI | 86 | 87 | 86 | 84 | 86 | 62 | `4.0x` | `client-liaison`, `analyst-agent`, `ui-prototype-agent` |
| **`o3`** | OpenAI | 97 | 93 | 78 | 98 | 74 | 25 | `12.0x` | **`architect-agent`** (formal verification, math, concurrency) |
| **`mistral-large`** | Mistral | 84 | 85 | 78 | 83 | 84 | 74 | `2.0x` | `analyst-agent`, `client-liaison`, `dev-agent` |
| **`llama-3.3-70b`** (`llama-70b`) | Meta / Open | 80 | 83 | 75 | 80 | 84 | 92 | `0.4x` | `client-liaison`, `analyst-agent`, `qa-audit-agent` |
| **`ollama-qwen-coder`** (`qwen2.5-coder:7b`) | Local Ollama | 68 | 82 | 70 | 74 | 84 | 100 | `0.0x` | `task-dispatcher`, `note-taker`, `qa-audit-agent` (offline/zero-cost) |
| **`ollama-deepseek-r1`** (`deepseek-r1:14b`) | Local Ollama | 82 | 80 | 64 | 86 | 72 | 100 | `0.0x` | Local `gap-questioner`, `analyst-agent`, offline reasoning |
| **`imagen-3`** / **`gpt-image-1`** / **`flux-pro`** | Image Sidecar | — | — | **98** | — | — | 80 | `0.5x/img` | **Visual Asset Sidecar** for `ui-prototype-agent` (hero graphics, icons, mockups) |

> **Custom Models:** Any model not listed above (e.g., `kimi-k2`, `glm-4.5`, `grok-3`, fine-tuned local LoRAs) can be added to a project's `models.json` with its 6 scores and `relative_cost` — `scripts/model_router.py` reads it automatically.

---

## 2. Exact Role Requirements & Token Share in a Typical SDA Project

In a full Gate 0 → Gate 6 project, token volume is **heavily skewed toward high-frequency, low-reasoning work** (coding, testing, linting, note-taking, triage):

| Swarm Role | Typical Project Token Share | Primary Dimensions | Min Capability Bar |
| :--- | :---: | :--- | :--- |
| `task-dispatcher` | ~8% | `fast_triage_qa`, `cost_efficiency` | `fast_triage >= 75`, `cost_eff >= 75` |
| `note-taker` | ~7% | `fast_triage_qa`, `cost_efficiency` | `fast_triage >= 75`, `cost_eff >= 80` |
| `qa-audit-agent` | ~18% | `fast_triage_qa`, `coding_accuracy` | `fast_triage >= 80`, `coding >= 78`, `cost_eff >= 75` |
| `client-liaison` | ~6% | `fast_triage_qa`, `architecture_reasoning` | `fast_triage >= 78`, `arch >= 65` |
| `gap-questioner` | ~5% | `architecture_reasoning`, `math_logic` | `arch >= 80`, `math >= 78` |
| `analyst-agent` | ~10% | `architecture_reasoning`, `math_logic` | `arch >= 80`, `math >= 78`, `fast_triage >= 75` |
| `ui-prototype-agent` | ~12% | `ui_visual_design`, `coding_accuracy` | `ui_visual >= 85`, `coding >= 78` |
| `dev-agent` | ~26% | `coding_accuracy`, `math_logic` | `coding >= 88`, `math >= 78` |
| `architect-agent` | **~8%** | `architecture_reasoning`, `math_logic` | `arch >= 90`, `math >= 85`, `coding >= 82` |

**Key Insight:** Only **~8%** of total project tokens (`architect-agent` at Gates 3–4 + rare escalations) genuinely require a frontier reasoning model. The remaining **92%** run at `0.0x–1.0x` cost!

---

## 3. Concrete Cost-Saving Math (60–85% Proven Reduction)

Compare a 100-unit SDA project running **Naive Single-Flagship** vs. **Capability-Matched Polyglot Swarms**:

| Strategy | Role Assignment | Weighted Cost Index | Savings vs. All-Opus |
| :--- | :--- | :---: | :---: |
| **Naive All-Opus** (Anti-Pattern) | Every role on `claude-opus-4` (`15.0x`) | `15.00` | `0%` (baseline) |
| **Naive All-Pro** (Anti-Pattern) | Every role on `gemini-2.5-pro` (`6.0x`) | `6.00` | `60%` (still overpays on 80% of tokens!) |
| **Hybrid Cloud Swarm** *(Gemini + DeepSeek + Opus)* | `architect` → `claude-opus-4` (`15x`, 8%); `dev` → `deepseek-v3` (`0.5x`, 26%); `ui` → `gemini-flash` (`1.0x`, 12%); `analyst/gap/liaison` → `deepseek-v3` (`0.5x`, 21%); `dispatcher/notes/qa` → `gemini-flash-lite` (`0.15x`, 33%) | **`1.60`** | **`89.3%` vs. All-Opus** (`73.3%` vs. All-Pro) |
| **Open-Weights Powerhouse** *(Qwen + DeepSeek)* | `architect` → `deepseek-r1` (`1.5x`, 8%); `dev` → `deepseek-v3` (`0.5x`, 26%); `ui` → `qwen3-235b` (`0.8x`, 12%); `analyst/gap/liaison` → `deepseek-v3` (`0.5x`, 21%); `dispatcher/notes/qa` → `qwen3-8b` (`0.15x`, 33%) | **`0.50`** | **`96.7%` vs. All-Opus** (`91.7%` vs. All-Pro) |
| **Zero-Cost Local + Cloud Burst** *(Ollama + DeepSeek-R1)* | `architect` → `deepseek-r1` (`1.5x`, 8%); `dev/ui/analyst` → `deepseek-v3` / `qwen3-coder` (`0.55x`, 59%); `dispatcher/notes/qa` → `ollama-qwen-coder` (`0.0x`, 33%) | **`0.44`** | **`97.1%` vs. All-Opus** |

---

## 4. The 6 Non-Negotiable Cost-Saving Rules

1. **Right-Size First, Escalate Only on Failure:** Always start a ticket on the cheapest qualifying model. Only escalate to a higher tier if `task-dispatcher` rejects the output **twice** on the same ticket.
2. **Quarantine Frontier Models to Gates 3–4:** `claude-opus-4`, `o3`, and `gemini-2.5-pro` are reserved for `architect-agent` (Design SD, DCD, GRASP/GoF, concurrency/security invariants). Never invoke them for boilerplate CRUD, formatting, or test log parsing.
3. **Use Code Specialists for Sprint Coding (`dev-agent`):** `qwen3-coder` (`0.6x`) and `deepseek-v3` (`0.5x`) rival models costing 10–25x more on well-specified Right-to-Left coding tickets once Gate 3–4 DCDs are locked.
4. **Offload High-Volume Triage & QA to Ultra-Light / Local Models:** `task-dispatcher`, `note-taker`, and `qa-audit-agent` account for ~33% of all calls — run them on `gemini-2.5-flash-lite`, `qwen3-8b`, `gpt-4o-mini`, or local `ollama-qwen-coder`.
5. **Pair `ui-prototype-agent` with Visual Models + Image Sidecars:** Use strong visual-layout models (`gemini-2.5-flash`, `claude-sonnet-4`, `qwen3-235b`) for HTML/CSS/SVG prototypes, and delegate hero artwork/icons to an image generator (`imagen-3` / `flux-pro`) rather than burning 20,000 text tokens trying to hand-code complex raster illustrations in SVG.
6. **Combine Routing with Compact Handoffs:** Even the cheapest model slows down if fed 50,000 tokens of history. Always pair model routing with `brain/PROJECT_BRAIN.md` + `templates/HANDOFF_PROTOCOL.md` (15-line briefs).
