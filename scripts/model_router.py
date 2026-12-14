#!/usr/bin/env python3
"""
SDA Architect Swarm v2.0 — Dynamic Model Router & Capability Matcher
Zero-dependency Python 3 CLI that discovers available models (from CLI flags or
models.json), scores them across 6 capability dimensions, and assigns every
swarm role to the cheapest model meeting its capability bar — with automatic
rate-limit (429) / quota fallback chains and cost-savings analysis.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DIMENSIONS = (
    "architecture_reasoning",
    "coding_accuracy",
    "ui_visual_design",
    "math_logic",
    "fast_triage_qa",
    "cost_efficiency",
)

# Built-in vendor-agnostic catalog matching references/MODEL_CAPABILITY_MATRIX.md
DEFAULT_CATALOG: dict[str, dict[str, Any]] = {
    "qwen3-8b": {
        "vendor": "Alibaba / Qwen",
        "kind": "llm",
        "relative_cost": 0.15,
        "aliases": ["qwen-8b", "qwen3-mini"],
        "scores": {
            "architecture_reasoning": 72,
            "coding_accuracy": 76,
            "ui_visual_design": 70,
            "math_logic": 74,
            "fast_triage_qa": 86,
            "cost_efficiency": 96,
        },
    },
    "qwen3-235b": {
        "vendor": "Alibaba / Qwen",
        "kind": "llm",
        "relative_cost": 0.80,
        "aliases": ["qwen3", "qwen-3"],
        "scores": {
            "architecture_reasoning": 90,
            "coding_accuracy": 91,
            "ui_visual_design": 84,
            "math_logic": 90,
            "fast_triage_qa": 84,
            "cost_efficiency": 82,
        },
    },
    "qwen3-coder": {
        "vendor": "Alibaba / Qwen",
        "kind": "llm",
        "relative_cost": 0.60,
        "aliases": ["qwen-coder", "qwen2.5-coder", "qwen2.5-coder-32b"],
        "scores": {
            "architecture_reasoning": 82,
            "coding_accuracy": 94,
            "ui_visual_design": 82,
            "math_logic": 86,
            "fast_triage_qa": 82,
            "cost_efficiency": 88,
        },
    },
    "deepseek-v3": {
        "vendor": "DeepSeek",
        "kind": "llm",
        "relative_cost": 0.50,
        "aliases": ["deepseek-chat", "deepseek"],
        "scores": {
            "architecture_reasoning": 86,
            "coding_accuracy": 92,
            "ui_visual_design": 80,
            "math_logic": 88,
            "fast_triage_qa": 85,
            "cost_efficiency": 90,
        },
    },
    "deepseek-r1": {
        "vendor": "DeepSeek",
        "kind": "llm",
        "relative_cost": 1.50,
        "aliases": ["deepseek-reasoner", "r1"],
        "scores": {
            "architecture_reasoning": 94,
            "coding_accuracy": 90,
            "ui_visual_design": 74,
            "math_logic": 96,
            "fast_triage_qa": 72,
            "cost_efficiency": 76,
        },
    },
    "gemini-2.5-flash-lite": {
        "vendor": "Google Gemini",
        "kind": "llm",
        "relative_cost": 0.15,
        "aliases": ["gemini-flash-lite", "flash-lite"],
        "scores": {
            "architecture_reasoning": 68,
            "coding_accuracy": 74,
            "ui_visual_design": 74,
            "math_logic": 70,
            "fast_triage_qa": 90,
            "cost_efficiency": 97,
        },
    },
    "gemini-2.5-flash": {
        "vendor": "Google Gemini",
        "kind": "llm",
        "relative_cost": 1.00,
        "aliases": ["gemini-flash", "flash"],
        "scores": {
            "architecture_reasoning": 83,
            "coding_accuracy": 85,
            "ui_visual_design": 88,
            "math_logic": 82,
            "fast_triage_qa": 90,
            "cost_efficiency": 86,
        },
    },
    "gemini-2.5-pro": {
        "vendor": "Google Gemini",
        "kind": "llm",
        "relative_cost": 6.00,
        "aliases": ["gemini-pro", "pro"],
        "scores": {
            "architecture_reasoning": 95,
            "coding_accuracy": 92,
            "ui_visual_design": 92,
            "math_logic": 94,
            "fast_triage_qa": 82,
            "cost_efficiency": 55,
        },
    },
    "claude-haiku-3.5": {
        "vendor": "Anthropic",
        "kind": "llm",
        "relative_cost": 0.60,
        "aliases": ["claude-haiku", "haiku"],
        "scores": {
            "architecture_reasoning": 74,
            "coding_accuracy": 80,
            "ui_visual_design": 78,
            "math_logic": 74,
            "fast_triage_qa": 90,
            "cost_efficiency": 88,
        },
    },
    "claude-sonnet-4": {
        "vendor": "Anthropic",
        "kind": "llm",
        "relative_cost": 5.00,
        "aliases": ["claude-sonnet", "sonnet"],
        "scores": {
            "architecture_reasoning": 92,
            "coding_accuracy": 95,
            "ui_visual_design": 94,
            "math_logic": 90,
            "fast_triage_qa": 86,
            "cost_efficiency": 58,
        },
    },
    "claude-opus-4": {
        "vendor": "Anthropic",
        "kind": "llm",
        "relative_cost": 15.00,
        "aliases": ["claude-opus", "opus"],
        "scores": {
            "architecture_reasoning": 98,
            "coding_accuracy": 96,
            "ui_visual_design": 93,
            "math_logic": 95,
            "fast_triage_qa": 80,
            "cost_efficiency": 20,
        },
    },
    "gpt-4o-mini": {
        "vendor": "OpenAI",
        "kind": "llm",
        "relative_cost": 0.25,
        "aliases": ["4o-mini"],
        "scores": {
            "architecture_reasoning": 72,
            "coding_accuracy": 78,
            "ui_visual_design": 76,
            "math_logic": 74,
            "fast_triage_qa": 88,
            "cost_efficiency": 94,
        },
    },
    "gpt-4o": {
        "vendor": "OpenAI",
        "kind": "llm",
        "relative_cost": 4.00,
        "aliases": ["4o"],
        "scores": {
            "architecture_reasoning": 86,
            "coding_accuracy": 87,
            "ui_visual_design": 86,
            "math_logic": 84,
            "fast_triage_qa": 86,
            "cost_efficiency": 62,
        },
    },
    "o3": {
        "vendor": "OpenAI",
        "kind": "llm",
        "relative_cost": 12.00,
        "aliases": ["openai-o3", "o3-mini"],
        "scores": {
            "architecture_reasoning": 97,
            "coding_accuracy": 93,
            "ui_visual_design": 78,
            "math_logic": 98,
            "fast_triage_qa": 74,
            "cost_efficiency": 25,
        },
    },
    "mistral-large": {
        "vendor": "Mistral",
        "kind": "llm",
        "relative_cost": 2.00,
        "aliases": ["mistral"],
        "scores": {
            "architecture_reasoning": 84,
            "coding_accuracy": 85,
            "ui_visual_design": 78,
            "math_logic": 83,
            "fast_triage_qa": 84,
            "cost_efficiency": 74,
        },
    },
    "llama-3.3-70b": {
        "vendor": "Meta / Open",
        "kind": "llm",
        "relative_cost": 0.40,
        "aliases": ["llama-70b", "llama3", "llama"],
        "scores": {
            "architecture_reasoning": 80,
            "coding_accuracy": 83,
            "ui_visual_design": 75,
            "math_logic": 80,
            "fast_triage_qa": 84,
            "cost_efficiency": 92,
        },
    },
    "ollama-qwen-coder": {
        "vendor": "Local Ollama",
        "kind": "llm",
        "relative_cost": 0.00,
        "aliases": ["qwen2.5-coder:7b", "ollama-qwen", "local-coder"],
        "scores": {
            "architecture_reasoning": 68,
            "coding_accuracy": 82,
            "ui_visual_design": 70,
            "math_logic": 74,
            "fast_triage_qa": 84,
            "cost_efficiency": 100,
        },
    },
    "ollama-deepseek-r1": {
        "vendor": "Local Ollama",
        "kind": "llm",
        "relative_cost": 0.00,
        "aliases": ["deepseek-r1:14b", "ollama-r1", "local-r1"],
        "scores": {
            "architecture_reasoning": 82,
            "coding_accuracy": 80,
            "ui_visual_design": 64,
            "math_logic": 86,
            "fast_triage_qa": 72,
            "cost_efficiency": 100,
        },
    },
    "imagen-3": {
        "vendor": "Google Image",
        "kind": "image",
        "relative_cost": 0.50,
        "aliases": ["imagen", "gemini-image"],
        "scores": {
            "architecture_reasoning": 0,
            "coding_accuracy": 0,
            "ui_visual_design": 98,
            "math_logic": 0,
            "fast_triage_qa": 0,
            "cost_efficiency": 82,
        },
    },
    "flux-pro": {
        "vendor": "Black Forest Labs",
        "kind": "image",
        "relative_cost": 0.50,
        "aliases": ["flux", "gpt-image-1"],
        "scores": {
            "architecture_reasoning": 0,
            "coding_accuracy": 0,
            "ui_visual_design": 96,
            "math_logic": 0,
            "fast_triage_qa": 0,
            "cost_efficiency": 80,
        },
    },
}

# Swarm roles with minimum capability bars, priority weights, and token share
SWARM_ROLES: list[dict[str, Any]] = [
    {
        "role": "task-dispatcher",
        "title": "Dispatcher & Output Verifier",
        "token_share": 0.08,
        "min_scores": {"fast_triage_qa": 75, "cost_efficiency": 75},
        "weights": {"fast_triage_qa": 0.50, "cost_efficiency": 0.35, "architecture_reasoning": 0.15},
    },
    {
        "role": "client-liaison",
        "title": "Plain-English Client Liaison",
        "token_share": 0.06,
        "min_scores": {"fast_triage_qa": 78, "architecture_reasoning": 65},
        "weights": {"fast_triage_qa": 0.45, "architecture_reasoning": 0.30, "cost_efficiency": 0.25},
    },
    {
        "role": "note-taker",
        "title": "Brain.md Note Compressor",
        "token_share": 0.07,
        "min_scores": {"fast_triage_qa": 75, "cost_efficiency": 80},
        "weights": {"fast_triage_qa": 0.55, "cost_efficiency": 0.45},
    },
    {
        "role": "gap-questioner",
        "title": "Edge-Case & Gap Prober",
        "token_share": 0.05,
        "min_scores": {"architecture_reasoning": 80, "math_logic": 78},
        "weights": {"architecture_reasoning": 0.50, "math_logic": 0.35, "fast_triage_qa": 0.15},
    },
    {
        "role": "analyst-agent",
        "title": "Requirements & Domain Modeler",
        "token_share": 0.10,
        "min_scores": {"architecture_reasoning": 80, "math_logic": 78, "fast_triage_qa": 75},
        "weights": {"architecture_reasoning": 0.40, "math_logic": 0.35, "fast_triage_qa": 0.25},
    },
    {
        "role": "architect-agent",
        "title": "Principal Software Architect (Gate 3–4)",
        "token_share": 0.08,
        "min_scores": {"architecture_reasoning": 90, "math_logic": 85, "coding_accuracy": 82},
        "weights": {"architecture_reasoning": 0.50, "math_logic": 0.30, "coding_accuracy": 0.20},
    },
    {
        "role": "ui-prototype-agent",
        "title": "Interactive HTML/CSS/SVG Prototyper",
        "token_share": 0.12,
        "min_scores": {"ui_visual_design": 85, "coding_accuracy": 78},
        "weights": {"ui_visual_design": 0.60, "coding_accuracy": 0.30, "cost_efficiency": 0.10},
        "accepts_image_sidecar": True,
    },
    {
        "role": "dev-agent",
        "title": "Right-to-Left Sprint Developer",
        "token_share": 0.26,
        "min_scores": {"coding_accuracy": 88, "math_logic": 78},
        "weights": {"coding_accuracy": 0.60, "math_logic": 0.25, "architecture_reasoning": 0.15},
    },
    {
        "role": "qa-audit-agent",
        "title": "QA Tester & Antipattern Auditor",
        "token_share": 0.18,
        "min_scores": {"fast_triage_qa": 80, "coding_accuracy": 78, "cost_efficiency": 75},
        "weights": {"fast_triage_qa": 0.45, "coding_accuracy": 0.35, "cost_efficiency": 0.20},
    },
]


def build_alias_map(catalog: dict[str, dict[str, Any]]) -> dict[str, str]:
    alias_map: dict[str, str] = {}
    for model_id, meta in catalog.items():
        alias_map[model_id.lower()] = model_id
        for alias in meta.get("aliases", []):
            alias_map[alias.lower()] = model_id
    return alias_map


def load_models_file(
    path: Path, catalog: dict[str, dict[str, Any]]
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    """
    Loads models.json which may be:
      1. A JSON list of model ID strings: ["qwen3", "deepseek-v3", ...]
      2. A JSON object with {"available": [...], "custom_models": {...}}
      3. A JSON list of full custom model dicts: [{"id": "my-model", "scores": {...}, "relative_cost": 0.5}]
    """
    raw = json.loads(path.read_text(encoding="utf-8"))
    merged_catalog = {k: dict(v) for k, v in catalog.items()}
    available_ids: list[str] = []

    if isinstance(raw, dict):
        for custom_id, custom_spec in raw.get("custom_models", {}).items():
            merged_catalog[custom_id] = normalize_custom_model(custom_id, custom_spec)
        entries = raw.get("available", list(raw.get("custom_models", {}).keys()))
    elif isinstance(raw, list):
        entries = raw
    else:
        raise ValueError("models.json must be a JSON list or an object with 'available'.")

    for item in entries:
        if isinstance(item, str):
            available_ids.append(item)
        elif isinstance(item, dict) and "id" in item:
            mid = str(item["id"])
            merged_catalog[mid] = normalize_custom_model(mid, item)
            available_ids.append(mid)
        else:
            raise ValueError(f"Unsupported entry in models.json: {item!r}")

    return available_ids, merged_catalog


def normalize_custom_model(model_id: str, spec: dict[str, Any]) -> dict[str, Any]:
    scores = spec.get("scores", {})
    normalized_scores = {dim: int(scores.get(dim, 75)) for dim in DIMENSIONS}
    return {
        "vendor": spec.get("vendor", "Custom"),
        "kind": spec.get("kind", "llm"),
        "relative_cost": float(spec.get("relative_cost", 1.0)),
        "aliases": list(spec.get("aliases", [])),
        "scores": normalized_scores,
    }


def resolve_available_models(
    requested: list[str], catalog: dict[str, dict[str, Any]]
) -> tuple[list[str], list[str]]:
    alias_map = build_alias_map(catalog)
    resolved: list[str] = []
    unknown: list[str] = []
    seen: set[str] = set()
    for token in requested:
        key = token.strip().lower()
        if not key:
            continue
        canonical = alias_map.get(key)
        if canonical is None:
            unknown.append(token.strip())
        elif canonical not in seen:
            seen.add(canonical)
            resolved.append(canonical)
    return resolved, unknown


def weighted_score(model_meta: dict[str, Any], weights: dict[str, float]) -> float:
    scores = model_meta["scores"]
    return round(sum(scores[dim] * w for dim, w in weights.items()), 2)


def meets_bar(model_meta: dict[str, Any], min_scores: dict[str, int]) -> bool:
    scores = model_meta["scores"]
    return all(scores[dim] >= threshold for dim, threshold in min_scores.items())


def route_swarm(
    available_ids: list[str], catalog: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    llm_ids = [m for m in available_ids if catalog[m].get("kind", "llm") == "llm"]
    image_ids = [m for m in available_ids if catalog[m].get("kind") == "image"]

    if not llm_ids:
        raise ValueError("At least one text/LLM model must be available to route the swarm.")

    best_image_sidecar = None
    if image_ids:
        best_image_sidecar = max(
            image_ids,
            key=lambda m: (catalog[m]["scores"]["ui_visual_design"], -catalog[m]["relative_cost"]),
        )

    assignments: list[dict[str, Any]] = []
    weighted_swarm_cost = 0.0
    max_available_cost = max(catalog[m]["relative_cost"] for m in llm_ids)

    for role_spec in SWARM_ROLES:
        qualifying = [m for m in llm_ids if meets_bar(catalog[m], role_spec["min_scores"])]

        if qualifying:
            # Cheapest qualifying model first; tie-break by highest weighted role score
            qualifying.sort(
                key=lambda m: (
                    catalog[m]["relative_cost"],
                    -weighted_score(catalog[m], role_spec["weights"]),
                )
            )
            primary = qualifying[0]
            status = "OPTIMAL"
            remaining_qualifying = qualifying[1:]
            non_qualifying = [m for m in llm_ids if m not in qualifying]
            non_qualifying.sort(
                key=lambda m: (
                    -weighted_score(catalog[m], role_spec["weights"]),
                    catalog[m]["relative_cost"],
                )
            )
            fallback_chain = (remaining_qualifying + non_qualifying)[:3]
        else:
            # Graceful degradation: pick highest weighted-score model available
            ranked = sorted(
                llm_ids,
                key=lambda m: (
                    -weighted_score(catalog[m], role_spec["weights"]),
                    catalog[m]["relative_cost"],
                ),
            )
            primary = ranked[0]
            status = "DEGRADED_FALLBACK"
            fallback_chain = ranked[1:4]

        primary_meta = catalog[primary]
        role_score = weighted_score(primary_meta, role_spec["weights"])
        weighted_swarm_cost += primary_meta["relative_cost"] * role_spec["token_share"]

        assignment: dict[str, Any] = {
            "role": role_spec["role"],
            "title": role_spec["title"],
            "primary_model": primary,
            "vendor": primary_meta["vendor"],
            "relative_cost": primary_meta["relative_cost"],
            "role_fit_score": role_score,
            "status": status,
            "fallback_chain": fallback_chain,
            "token_share": role_spec["token_share"],
            "min_bar": role_spec["min_scores"],
        }
        if role_spec.get("accepts_image_sidecar") and best_image_sidecar:
            assignment["visual_sidecar"] = best_image_sidecar
        assignments.append(assignment)

    savings_pct = (
        round((1.0 - (weighted_swarm_cost / max_available_cost)) * 100.0, 1)
        if max_available_cost > 0
        else 0.0
    )

    return {
        "schema_version": "2.0",
        "available_llms": llm_ids,
        "available_image_models": image_ids,
        "assignments": assignments,
        "cost_summary": {
            "weighted_swarm_cost_index": round(weighted_swarm_cost, 3),
            "single_flagship_cost_index": round(max_available_cost, 3),
            "estimated_savings_vs_flagship_pct": savings_pct,
        },
    }


def format_markdown(result: dict[str, Any], explain: bool = False) -> str:
    lines: list[str] = []
    lines.append("# Software Design STs (/todo) — Dynamic Model Routing Table")
    lines.append("")
    lines.append(
        f"**Discovered LLMs ({len(result['available_llms'])}):** "
        + ", ".join(f"`{m}`" for m in result["available_llms"])
    )
    if result["available_image_models"]:
        lines.append(
            f"**Visual Sidecars ({len(result['available_image_models'])}):** "
            + ", ".join(f"`{m}`" for m in result["available_image_models"])
        )
    lines.append("")
    lines.append(
        "| Swarm Role | Primary Model | Vendor | Rel. Cost | Fit Score | Fallback Chain (429 / Quota) | Status |"
    )
    lines.append("| :--- | :--- | :--- | :---: | :---: | :--- | :---: |")

    for item in result["assignments"]:
        primary_label = f"`{item['primary_model']}`"
        if item.get("visual_sidecar"):
            primary_label += f" + `{item['visual_sidecar']}`"
        fallbacks = (
            " -> ".join(f"`{m}`" for m in item["fallback_chain"])
            if item["fallback_chain"]
            else "_none_"
        )
        status_badge = "OK" if item["status"] == "OPTIMAL" else "WARN (Degraded)"
        lines.append(
            f"| `{item['role']}` | {primary_label} | {item['vendor']} | "
            f"`{item['relative_cost']:.2f}x` | `{item['role_fit_score']:.1f}` | "
            f"{fallbacks} | {status_badge} |"
        )

    cs = result["cost_summary"]
    lines.append("")
    lines.append(
        f"**Estimated Cost Savings:** `{cs['estimated_savings_vs_flagship_pct']}%` "
        f"(Weighted Swarm Index `{cs['weighted_swarm_cost_index']}x` vs. "
        f"All-Flagship `{cs['single_flagship_cost_index']}x`)"
    )

    if explain:
        lines.append("")
        lines.append("## Routing Rationale")
        for item in result["assignments"]:
            bar_str = ", ".join(f"{k}>={v}" for k, v in item["min_bar"].items())
            lines.append(
                f"- **`{item['role']}`** ({item['title']}, {int(item['token_share']*100)}% tokens): "
                f"Selected `{item['primary_model']}` (`{item['relative_cost']:.2f}x`, fit `{item['role_fit_score']:.1f}`) "
                f"against bar [{bar_str}] -> `{item['status']}`."
            )

    return "\n".join(lines)


def format_catalog(catalog: dict[str, dict[str, Any]]) -> str:
    lines = [
        "Built-in Model Capability Catalog:",
        f"{'Model ID':<24} {'Kind':<6} {'Cost':<7} {'Arch':>4} {'Code':>4} {'UI':>4} {'Math':>4} {'Fast':>4} {'Eff':>4}  Aliases",
        "-" * 100,
    ]
    for mid, meta in catalog.items():
        s = meta["scores"]
        aliases = ", ".join(meta.get("aliases", []))
        lines.append(
            f"{mid:<24} {meta['kind']:<6} {meta['relative_cost']:<6.2f}x "
            f"{s['architecture_reasoning']:>4} {s['coding_accuracy']:>4} "
            f"{s['ui_visual_design']:>4} {s['math_logic']:>4} "
            f"{s['fast_triage_qa']:>4} {s['cost_efficiency']:>4}  {aliases}"
        )
    return "\n".join(lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Dynamic vendor-agnostic model router for SDA Architect Swarm v2.0."
    )
    parser.add_argument(
        "--available",
        type=str,
        default="",
        help='Comma-separated available models, e.g. "qwen3,deepseek-v3,gemini-flash,claude-opus"',
    )
    parser.add_argument(
        "--models-file",
        type=Path,
        default=None,
        help="Path to models.json listing available models (or custom model specs).",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Optional output path to save routing JSON (e.g. brain/MODEL_ROUTING.json).",
    )
    parser.add_argument(
        "--explain",
        action="store_true",
        help="Include per-role selection rationale and capability bars.",
    )
    parser.add_argument(
        "--list-catalog",
        action="store_true",
        help="List all built-in models, capability scores, and aliases, then exit.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    catalog = {k: dict(v) for k, v in DEFAULT_CATALOG.items()}

    if args.list_catalog:
        print(format_catalog(catalog))
        return 0

    requested: list[str] = []
    if args.models_file is not None:
        if not args.models_file.exists():
            print(f"Error: models file not found: {args.models_file}", file=sys.stderr)
            return 2
        file_ids, catalog = load_models_file(args.models_file, catalog)
        requested.extend(file_ids)

    if args.available:
        requested.extend(args.available.split(","))

    if not requested:
        # Default demonstration pool spanning multiple vendors + image sidecar
        requested = list(catalog.keys())

    available_ids, unknown = resolve_available_models(requested, catalog)
    if unknown:
        print(
            f"Warning: Ignoring unrecognized model(s): {', '.join(unknown)}. "
            f"Use --list-catalog or pass custom specs via --models-file.",
            file=sys.stderr,
        )

    if not available_ids:
        print("Error: No valid models resolved.", file=sys.stderr)
        return 2

    result = route_swarm(available_ids, catalog)

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(format_markdown(result, explain=args.explain))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
