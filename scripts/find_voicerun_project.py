#!/usr/bin/env python3
"""Locate the VoiceRun project directory created during an AXP run."""

from __future__ import annotations

import sys
from pathlib import Path


def find_project_root(workspace: Path = Path("/workspace")) -> Path:
    """Return the newest directory containing .voicerun/agent.yaml."""

    candidates: list[tuple[float, Path]] = []
    for agent_yaml in workspace.rglob(".voicerun/agent.yaml"):
        project_root = agent_yaml.parent.parent
        if not (project_root / "handler.py").is_file():
            continue
        candidates.append((agent_yaml.stat().st_mtime, project_root))

    if not candidates:
        print("No VoiceRun project with handler.py and .voicerun/agent.yaml found", file=sys.stderr)
        raise SystemExit(1)

    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def main() -> None:
    root = find_project_root()
    print(root)


if __name__ == "__main__":
    main()
