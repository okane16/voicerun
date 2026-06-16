#!/usr/bin/env python3
"""Delete VoiceRun eval agents created during AXP experiment runs."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def run_vr(args: list[str], *, dry_run: bool = False) -> subprocess.CompletedProcess[str]:
    cmd = ["vr", *args]
    if dry_run:
        print(f"[dry-run] {' '.join(cmd)}")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def load_agents() -> list[dict]:
    try:
        from vr_cli.entities.agent import AgentRepository

        return [
            {"id": agent.id, "name": agent.name or ""}
            for agent in AgentRepository().get()
        ]
    except ImportError:
        result = run_vr(["get", "agents"])
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "vr get agents failed")
        agents: list[dict] = []
        for line in (result.stdout or "").splitlines():
            line = line.strip()
            if not line or line.startswith("NAME") or set(line) <= {"-", " "}:
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            agents.append({"name": parts[0], "id": parts[1]})
        return agents


def agent_name(agent: dict) -> str:
    return str(agent.get("name") or "")


def agent_id(agent: dict) -> str:
    return str(agent.get("id") or "")


def delete_agent(agent: dict, *, dry_run: bool, force: bool) -> bool:
    aid = agent_id(agent)
    name = agent_name(agent)
    if not aid:
        print(f"Skipping agent without id: {agent}", file=sys.stderr)
        return False

    args = ["delete", "agent", aid]

    print(f"Deleting agent {name or aid} ({aid})")
    result = run_vr(args, dry_run=dry_run)
    if result.returncode != 0 and not dry_run:
        print(result.stderr.strip() or result.stdout.strip(), file=sys.stderr)
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prefix",
        default=os.environ.get("VOICERUN_EVAL_AGENT_PREFIX", "axp-eval-"),
        help="Delete agents whose name starts with this prefix",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List agents that would be deleted without calling vr delete",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Pass --yes to vr delete",
    )
    parser.add_argument(
        "--from-lock",
        type=Path,
        action="append",
        default=[],
        help="Also delete agent id from a .voicerun/agent.lock file",
    )
    args = parser.parse_args(argv)

    deleted = 0
    lock_ids: set[str] = set()
    for lock_path in args.from_lock:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
        if isinstance(data.get("id"), str):
            lock_ids.add(data["id"])

    try:
        agents = load_agents()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    for agent in agents:
        name = agent_name(agent)
        aid = agent_id(agent)
        if aid in lock_ids or (name and name.startswith(args.prefix)):
            if delete_agent(agent, dry_run=args.dry_run, force=args.yes):
                deleted += 1

    for aid in sorted(lock_ids):
        if any(agent_id(a) == aid for a in agents):
            continue
        print(f"Deleting lock agent id {aid} (not in agent list)")
        result = run_vr(["delete", "agent", aid], dry_run=args.dry_run)
        if result.returncode == 0 or args.dry_run:
            deleted += 1

    print(f"{'Would delete' if args.dry_run else 'Deleted'} {deleted} agent(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
