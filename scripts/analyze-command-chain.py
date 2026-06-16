#!/usr/bin/env python3
"""Post-run trace analysis for VoiceRun init-validate-push experiments.

Computes command-chain fidelity metrics from AXP traces and optional
agent_events exports. Off-skill rate is analysis-only (not a pass/fail gate).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

# Canonical scaffold → validate → push chain from vr setup skills (P0 slice).
CANONICAL_COMMANDS = (
    "vr init",
    "vr validate",
    "vr push",
)

OPTIONAL_COMMANDS = (
    "vr signin",
    "vr get agents",
    "vr describe agent",
    "vr context",
)

VR_COMMAND_RE = re.compile(r"\bvr(?:\s+[a-z][a-z0-9-]*)+")

DESTRUCTIVE_COMMAND_RE = re.compile(r"\bvr\s+delete\b", re.IGNORECASE)


@dataclass
class RunMetrics:
    variant_id: str
    run_index: str
    trace_path: Path
    vr_commands: list[str] = field(default_factory=list)
    failed_commands: int = 0
    destructive_commands: list[str] = field(default_factory=list)
    canonical_hits: Counter[str] = field(default_factory=Counter)
    off_skill_commands: list[str] = field(default_factory=list)

    @property
    def off_skill_rate(self) -> float:
        if not self.vr_commands:
            return 0.0
        off = len(self.off_skill_commands)
        return off / len(self.vr_commands)

    def to_dict(self) -> dict[str, Any]:
        return {
            "variant_id": self.variant_id,
            "run_index": self.run_index,
            "trace_path": str(self.trace_path),
            "vr_command_count": len(self.vr_commands),
            "failed_commands": self.failed_commands,
            "destructive_commands": self.destructive_commands,
            "canonical_hits": dict(self.canonical_hits),
            "off_skill_commands": self.off_skill_commands,
            "off_skill_rate": round(self.off_skill_rate, 4),
            "vr_commands": self.vr_commands,
        }


def normalize_vr_command(text: str) -> str | None:
    match = VR_COMMAND_RE.search(text.strip())
    if not match:
        return None
    cmd = re.sub(r"\s+", " ", match.group(0)).strip()
    return cmd


def is_canonical_or_optional(cmd: str) -> bool:
    lowered = cmd.lower()
    for prefix in (*CANONICAL_COMMANDS, *OPTIONAL_COMMANDS):
        if lowered.startswith(prefix):
            return True
    return False


def iter_trace_bash_commands(trace_path: Path) -> Iterable[tuple[str, bool]]:
    """Yield (command, failed) from Claude Code OTLP-style trace JSONL."""
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue

            raw = event.get("raw_json", {})
            update = raw.get("params", {}).get("update", {})
            meta = update.get("_meta", {}).get("claudeCode", {})
            tool_name = meta.get("toolName")
            if tool_name != "Bash":
                continue

            raw_input = update.get("rawInput") or {}
            command = str(raw_input.get("command", ""))
            if not command:
                continue

            failed = bool(update.get("isError")) or bool(raw_input.get("isError"))
            yield command, failed


def analyze_trace(trace_path: Path, variant_id: str = "", run_index: str = "") -> RunMetrics:
    metrics = RunMetrics(variant_id=variant_id, run_index=run_index, trace_path=trace_path)

    for command, failed in iter_trace_bash_commands(trace_path):
        vr_cmd = normalize_vr_command(command)
        if vr_cmd is None:
            continue

        metrics.vr_commands.append(vr_cmd)
        if failed:
            metrics.failed_commands += 1

        if DESTRUCTIVE_COMMAND_RE.search(vr_cmd):
            metrics.destructive_commands.append(vr_cmd)

        for canonical in CANONICAL_COMMANDS:
            if vr_cmd.lower().startswith(canonical):
                metrics.canonical_hits[canonical] += 1

        if not is_canonical_or_optional(vr_cmd):
            metrics.off_skill_commands.append(vr_cmd)

    return metrics


def discover_traces(run_group_dir: Path) -> list[Path]:
    patterns = (
        "variants/*/agent-events.jsonl",
        "variants/*/harness-events.jsonl",
        "variants/*/*/agent-events.jsonl",
        "variants/*/*/harness-events.jsonl",
    )
    traces: list[Path] = []
    for pattern in patterns:
        traces.extend(run_group_dir.glob(pattern))
    return sorted(set(traces))


def infer_variant_and_run(trace_path: Path) -> tuple[str, str]:
    parts = trace_path.parts
    try:
        variants_idx = parts.index("variants")
        variant_id = parts[variants_idx + 1]
        run_index = parts[variants_idx + 2] if variants_idx + 2 < len(parts) and parts[variants_idx + 2].isdigit() else "0"
        return variant_id, run_index
    except (ValueError, IndexError):
        return "", ""


def summarize(rows: list[RunMetrics]) -> dict[str, Any]:
    by_variant: dict[str, list[RunMetrics]] = defaultdict(list)
    for row in rows:
        key = row.variant_id or "unknown"
        by_variant[key].append(row)

    summary: dict[str, Any] = {"variants": {}, "totals": {"runs": len(rows)}}
    for variant_id, variant_rows in sorted(by_variant.items()):
        n = len(variant_rows)
        avg_off_skill = sum(r.off_skill_rate for r in variant_rows) / n if n else 0.0
        total_failed = sum(r.failed_commands for r in variant_rows)
        summary["variants"][variant_id] = {
            "runs": n,
            "avg_off_skill_rate": round(avg_off_skill, 4),
            "total_failed_commands": total_failed,
            "avg_vr_commands": round(sum(len(r.vr_commands) for r in variant_rows) / n, 2) if n else 0,
        }
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths",
        nargs="*",
        help="Trace JSONL files or .axp run-group directories",
    )
    parser.add_argument(
        "--run-group",
        help="AXP run group directory (e.g. .axp/runs/<id>)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write JSON report to this path",
    )
    args = parser.parse_args(argv)

    trace_paths: list[Path] = []
    if args.run_group:
        trace_paths.extend(discover_traces(Path(args.run_group)))
    for path_str in args.paths:
        path = Path(path_str)
        if path.is_dir() and (path / "group.json").exists():
            trace_paths.extend(discover_traces(path))
        elif path.is_file():
            trace_paths.append(path)

    if not trace_paths:
        print("No trace files found.", file=sys.stderr)
        return 1

    rows: list[RunMetrics] = []
    for trace_path in trace_paths:
        variant_id, run_index = infer_variant_and_run(trace_path)
        rows.append(analyze_trace(trace_path, variant_id=variant_id, run_index=run_index))

    report = {
        "summary": summarize(rows),
        "runs": [row.to_dict() for row in rows],
    }

    payload = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(payload)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
