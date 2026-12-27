#!/usr/bin/env python3
"""
Unit tests for TODO SE routing, failover, and dynamic branching behavior.
NOTE: These tests use mocked responses and zero API keys. They verify code
behavior only and do NOT measure or prove real-world API billing savings.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import dispatch_agent  # noqa: E402
import graph_orchestrator  # noqa: E402
import model_router  # noqa: E402


class TestModelRouter(unittest.TestCase):
    def test_route_swarm_respects_available_pool_and_baseline(self) -> None:
        pool = ["gemini-2.5-flash-lite", "qwen3-coder", "gemini-2.5-pro"]
        result = model_router.route_swarm(pool, model_router.DEFAULT_CATALOG)
        self.assertIn("assignments", result)
        self.assertEqual(
            result["cost_summary"]["single_flagship_cost_index"],
            6.0,
        )
        for info in result["assignments"]:
            self.assertIn(info["primary_model"], pool, f"{info['role']} assigned model outside pool")

    def test_route_swarm_savings_formula_matches_catalog(self) -> None:
        pool = ["gemini-2.5-flash-lite", "qwen3-coder", "gemini-2.5-pro"]
        result = model_router.route_swarm(pool, model_router.DEFAULT_CATALOG)
        cs = result["cost_summary"]
        expected = round(
            (1.0 - cs["weighted_swarm_cost_index"] / cs["single_flagship_cost_index"]) * 100.0,
            1,
        )
        self.assertAlmostEqual(cs["estimated_savings_vs_flagship_pct"], expected, places=1)


class TestDispatchFailover(unittest.TestCase):
    def test_failover_switches_to_backup_when_primary_errors(self) -> None:
        calls: list[str] = []

        def fake_call_provider(model_id: str, prompt: str, system: str, timeout: int = 45):
            calls.append(model_id)
            if len(calls) == 1:
                raise RuntimeError("HTTP 429 simulated rate limit")
            return {
                "text": "OK",
                "prompt_tokens": 12,
                "completion_tokens": 4,
            }

        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "DISPATCH_LOG.jsonl"
            with mock.patch.object(dispatch_agent, "call_provider", side_effect=fake_call_provider):
                rec = dispatch_agent.dispatch(
                    task="Say OK in one word",
                    role=None,
                    available_ids=["gemini-2.5-flash-lite", "qwen3-8b"],
                    log_path=log_path,
                    dry_run=False,
                    simulate_429_primary=False,
                )
            self.assertEqual(rec["status"], "FAILOVER_OK")
            self.assertEqual(len(calls), 2)
            self.assertEqual(rec["selected_model"], calls[1])
            self.assertEqual(rec["prompt_tokens"], 12)
            self.assertEqual(rec["completion_tokens"], 4)
            self.assertTrue(log_path.exists())


class TestGraphOrchestrator(unittest.TestCase):
    def test_heuristic_plan_simple_task_uses_one_branch(self) -> None:
        branches = graph_orchestrator.heuristic_plan(
            "Design a simple product card UI in HTML and CSS",
            max_branches=5,
        )
        self.assertEqual(len(branches), 1)
        self.assertEqual(branches[0]["role"], "ui-prototype-agent")

    def test_heuristic_plan_respects_max_branches(self) -> None:
        branches = graph_orchestrator.heuristic_plan(
            "Build a full stack REST API with database schema, auth, UI dashboard, and tests",
            max_branches=3,
        )
        self.assertGreaterEqual(len(branches), 2)
        self.assertLessEqual(len(branches), 3)

    def test_extract_json_obj_handles_fenced_output(self) -> None:
        raw = 'Here is the plan:\n```json\n{"score": 88, "verdict": "PASS"}\n```'
        parsed = graph_orchestrator.extract_json_obj(raw)
        self.assertEqual(parsed, {"score": 88, "verdict": "PASS"})


if __name__ == "__main__":
    unittest.main()
