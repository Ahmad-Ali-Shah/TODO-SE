#!/usr/bin/env python3
"""
TODO-SE Dynamic N-Branch Graph Orchestrator (Zero-Dependency Python 3)
1. Planner AI dynamically splits a task into 1..N branches based on project size.
2. Selects the optimal quality-to-cost model per branch from available models.
3. Executes every branch via dispatch_agent.py (with real 429 failover).
4. A separate Critic / Verifier AI scores each branch (0-100).
5. Branches scoring < min_score automatically escalate to a stronger model and re-check.
6. Merges all verified branches and records the complete DAG trace to brain/GRAPH_TRACE.jsonl.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import dispatch_agent as da  # noqa: E402
import model_router as mr  # noqa: E402

PLANNER_SYSTEM = (
    "You are a software engineering planner. Return STRICT JSON only: "
    '{"branches": [{"id": "b1", "role": "<role>", "subtask": "<concise subtask>"}]}. '
    "Allowed roles: analyst-agent, architect-agent, ui-prototype-agent, dev-agent, qa-audit-agent, note-taker, client-liaison. "
    "Use only as many branches as the task genuinely needs (up to the requested max)."
)

CRITIC_SYSTEM = (
    "You are a strict technical Critic/Verifier AI. Evaluate the candidate output for correctness, completeness, "
    'and clarity. Return STRICT JSON only: {"score": <0-100 int>, "verdict": "PASS"|"ESCALATE", "feedback": "<1 sentence>"}.'
)


def heuristic_plan(task: str, max_branches: int) -> list[dict[str, str]]:
    """Deterministic dynamic branch decomposition used in --dry-run or if planner JSON fails."""
    low = task.lower()
    candidates: list[tuple[str, str]] = []
    if any(w in low for w in ("require", "spec", "plan", "system", "platform", "app", "full")):
        candidates.append(("analyst-agent", f"Define scope and edge cases for: {task}"))
    if any(w in low for w in ("architect", "schema", "database", "system", "backend", "api", "scale")):
        candidates.append(("architect-agent", f"Design architecture and data model for: {task}"))
    if any(w in low for w in ("ui", "frontend", "html", "css", "page", "dashboard", "app", "web")):
        candidates.append(("ui-prototype-agent", f"Design clean UI flow and states for: {task}"))
    if any(w in low for w in ("build", "implement", "code", "api", "app", "fix", "feature", "create")):
        candidates.append(("dev-agent", f"Implement core logic cleanly for: {task}"))
    if any(w in low for w in ("test", "verify", "audit", "security", "system", "app", "production")):
        candidates.append(("qa-audit-agent", f"Write verification checks and edge-case tests for: {task}"))
    if not candidates:
        candidates.append((da.classify_task(task), task))

    picked = candidates[: max(1, max_branches)]
    return [
        {"id": f"b{i+1}", "role": role, "subtask": sub}
        for i, (role, sub) in enumerate(picked)
    ]


def quality_cost_score(model_id: str, role_spec: dict[str, Any]) -> float:
    """Balances quality fit against relative cost (optimal rather than blindly cheapest)."""
    meta = mr.DEFAULT_CATALOG[model_id]
    fit = mr.weighted_score(meta, role_spec["weights"])
    cost = max(0.05, meta["relative_cost"])
    # Mild log-style cost penalty so strong mid-tier models beat both weak-cheap and ultra-expensive
    return round(fit - (cost * 0.65), 2)


def rank_models_for_role(role: str, available_ids: list[str]) -> list[str]:
    role_spec = next(r for r in mr.SWARM_ROLES if r["role"] == role)
    return sorted(available_ids, key=lambda m: quality_cost_score(m, role_spec), reverse=True)


def extract_json_obj(text: str) -> dict[str, Any] | None:
    s = text.find("{")
    e = text.rfind("}")
    if s == -1 or e <= s:
        return None
    try:
        return json.loads(text[s : e + 1])
    except json.JSONDecodeError:
        return None


def pick_critic_model(available_ids: list[str], exclude: str | None = None) -> str:
    """Prefer a different model from the branch author when possible for independent review."""
    ranked = rank_models_for_role("qa-audit-agent", available_ids)
    for m in ranked:
        if m != exclude:
            return m
    return ranked[0]


def run_graph(
    task: str,
    available_ids: list[str],
    max_branches: int,
    min_score: int,
    max_escalations: int,
    trace_path: Path,
    dry_run: bool = False,
    simulate_low_score_branch: str | None = None,
) -> dict[str, Any]:
    t_start = time.perf_counter()

    # 1. Dynamic Planner Node
    planner_model = rank_models_for_role("analyst-agent", available_ids)[0]
    branches: list[dict[str, str]]
    if dry_run:
        branches = heuristic_plan(task, max_branches)
    else:
        plan_res = da.dispatch(
            task=f"Max branches: {max_branches}. Task: {task}\n\n{PLANNER_SYSTEM}",
            role="analyst-agent",
            available_ids=[planner_model],
            log_path=trace_path.parent / "DISPATCH_LOG.jsonl",
            dry_run=False,
        )
        parsed = extract_json_obj(plan_res.get("output", ""))
        raw_branches = parsed.get("branches") if parsed else None
        if isinstance(raw_branches, list) and raw_branches:
            valid_roles = {r["role"] for r in mr.SWARM_ROLES}
            branches = []
            for i, b in enumerate(raw_branches[:max_branches]):
                role = b.get("role", "dev-agent")
                if role not in valid_roles:
                    role = "dev-agent"
                branches.append({"id": b.get("id", f"b{i+1}"), "role": role, "subtask": str(b.get("subtask", task))})
        else:
            branches = heuristic_plan(task, max_branches)

    # 2. Execute Each Branch + Critic Verification + Escalation Loop
    branch_results: list[dict[str, Any]] = []
    for br in branches:
        ranked_models = rank_models_for_role(br["role"], available_ids)
        # Escalation ladder: strongest cost-adjusted first, then higher-capability models
        flagship_sorted = sorted(
            [m for m in available_ids if m not in ranked_models[:1]],
            key=lambda m: mr.DEFAULT_CATALOG[m]["scores"]["architecture_reasoning"],
            reverse=True,
        )
        escalation_order = [ranked_models[0]] + flagship_sorted

        history: list[dict[str, Any]] = []
        final_output = ""
        final_score = 0
        final_model = escalation_order[0]
        final_status = "PASS"

        for attempt_idx in range(min(len(escalation_order), max_escalations + 1)):
            chosen_model = escalation_order[attempt_idx]
            exec_res = da.dispatch(
                task=br["subtask"],
                role=br["role"],
                available_ids=[chosen_model],
                log_path=trace_path.parent / "DISPATCH_LOG.jsonl",
                dry_run=dry_run,
            )
            candidate_out = exec_res["output"]

            if not dry_run and "OK" not in exec_res["status"]:
                history.append({
                    "attempt": attempt_idx + 1,
                    "model": chosen_model,
                    "critic_model": None,
                    "critic_score": None,
                    "verdict": "PROVIDER_ERROR",
                    "feedback": f"Provider call failed ({exec_res['attempts'][-1]['status'] if exec_res['attempts'] else exec_res['status']}).",
                })
                final_model = chosen_model
                final_score = 0
                final_status = "PROVIDER_ERROR"
                continue

            critic_model = pick_critic_model(available_ids, exclude=chosen_model)
            if dry_run:
                is_sim_fail = (simulate_low_score_branch == br["id"] and attempt_idx == 0)
                score = 62 if is_sim_fail else (91 if attempt_idx > 0 else 87)
                verdict = "ESCALATE" if score < min_score else "PASS"
                feedback = (
                    "Missing edge-case validation; escalate to stronger model."
                    if is_sim_fail
                    else "Complete, accurate, and aligned with task scope."
                )
            else:
                critic_res = da.dispatch(
                    task=(
                        f"{CRITIC_SYSTEM}\n\nBranch subtask: {br['subtask']}\n\n"
                        f"Candidate output:\n{candidate_out}"
                    ),
                    role="qa-audit-agent",
                    available_ids=[critic_model],
                    log_path=trace_path.parent / "DISPATCH_LOG.jsonl",
                    dry_run=False,
                )
                cj = extract_json_obj(critic_res.get("output", "")) or {}
                score = int(cj.get("score", 75))
                verdict = "PASS" if score >= min_score else "ESCALATE"
                feedback = str(cj.get("feedback", "Evaluated by critic agent."))

            history.append({
                "attempt": attempt_idx + 1,
                "model": chosen_model,
                "critic_model": critic_model,
                "critic_score": score,
                "verdict": verdict,
                "feedback": feedback,
            })

            final_output = candidate_out
            final_score = score
            final_model = chosen_model
            final_status = "PASS" if score >= min_score else "ESCALATED_MAX_REACHED"
            if score >= min_score:
                break

        branch_results.append({
            "id": br["id"],
            "role": br["role"],
            "subtask": br["subtask"],
            "final_model": final_model,
            "final_critic_score": final_score,
            "status": final_status,
            "escalated": len(history) > 1,
            "history": history,
            "output": final_output,
        })

    # 3. Record Full DAG Execution Trace
    total_ms = int((time.perf_counter() - t_start) * 1000)
    trace_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task": task,
        "planner_model": planner_model,
        "max_branches_allowed": max_branches,
        "branches_created": len(branches),
        "min_critic_score": min_score,
        "dry_run": dry_run,
        "total_latency_ms": total_ms,
        "branches": [
            {k: v for k, v in br.items() if k != "output"}
            for br in branch_results
        ],
    }
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    with trace_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(trace_record) + "\n")

    return {**trace_record, "merged_summary": "\n".join(f"[{b['id']}:{b['role']} via {b['final_model']} ({b['final_critic_score']}/100)] {b['output']}" for b in branch_results)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Dynamic N-branch graph orchestrator with Critic verification and escalation.")
    ap.add_argument("--task", required=True, help="Project task prompt.")
    ap.add_argument("--max-branches", type=int, default=4, help="Maximum dynamic branches (1..N).")
    ap.add_argument("--min-score", type=int, default=80, help="Minimum Critic score (0-100) before escalating.")
    ap.add_argument("--max-escalations", type=int, default=2, help="Max escalation retries per branch.")
    ap.add_argument("--available", default="", help="Comma-separated available models override.")
    ap.add_argument("--trace", type=Path, default=Path("brain/GRAPH_TRACE.jsonl"), help="DAG trace JSONL path.")
    ap.add_argument("--dry-run", action="store_true", help="Simulate graph execution without live API keys.")
    ap.add_argument("--simulate-low-score", default=None, help="With --dry-run, force a branch ID (e.g. b2) to fail critic on attempt 1.")
    args = ap.parse_args(argv)

    if args.available:
        resolved, _unknown = mr.resolve_available_models(args.available.split(","), mr.DEFAULT_CATALOG)
        available_ids = [m for m in resolved if m in da.PROVIDER_MAP]
    else:
        available_ids = da.discover_live_models()

    if not available_ids:
        print(
            "Error: No live provider API keys found. Grab free keys from Google AI Studio (GEMINI_API_KEY), "
            "OpenRouter (OPENROUTER_API_KEY), or run local Ollama (TODO_USE_OLLAMA=1), or pass --dry-run --available ...",
            file=sys.stderr,
        )
        return 2

    res = run_graph(
        task=args.task,
        available_ids=available_ids,
        max_branches=args.max_branches,
        min_score=args.min_score,
        max_escalations=args.max_escalations,
        trace_path=args.trace,
        dry_run=args.dry_run,
        simulate_low_score_branch=args.simulate_low_score,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
