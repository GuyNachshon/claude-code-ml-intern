#!/usr/bin/env python3
"""Re-sync the plugin's vendored library from agent/tools and agent/core.

Run from the repo root:

    uv run python scripts/sync_plugin_vendored.py

What it does:
  1. Copies agent/tools/*.py (minus excluded ones) → plugin/lib/ml_intern_lib/tools/
  2. Copies agent/core/{redact, hub_artifacts, hf_access}.py → plugin/lib/ml_intern_lib/
  3. Rewrites imports inside the copies so they resolve under ml_intern_lib:
       from agent.tools.X              → from ml_intern_lib.tools.X
       from agent.core.session import Event
                                        → from ml_intern_lib.session_stub import Event
       from agent.core.tools import ToolSpec
                                        → from ml_intern_lib.tool_spec import ToolSpec
       from agent.core import telemetry
                                        → from ml_intern_lib import telemetry_stub as telemetry
       from agent.core.hub_artifacts    → from ml_intern_lib.hub_artifacts
       from agent.core.hf_access        → from ml_intern_lib.hf_access

This is idempotent — running it twice produces the same output.

Diff the result to confirm before committing.
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_TOOLS = REPO_ROOT / "agent" / "tools"
SRC_CORE = REPO_ROOT / "agent" / "core"
DST_PKG = REPO_ROOT / "plugin" / "lib" / "ml_intern_lib"
DST_TOOLS = DST_PKG / "tools"

# Tools NOT vendored. Reasons:
#   __init__.py        — upstream's __init__.py re-exports every tool module
#                        including the skipped ones; the plugin maintains its
#                        own slim __init__.py listing only the tools it ships.
#   research/plan      — replaced by Claude Code natives (Task tool, TodoWrite).
#   private_hf_repo    — disabled upstream (agent/core/tools.py:55-58).
#   notify             — Slack gateway is CLI-only; the plugin runs inside
#                        Claude Code and has no session-event source to feed it.
#   web_search         — duplicates Claude Code's WebSearch / WebFetch natives.
SKIP = {
    "__init__.py",
    "research_tool.py",
    "plan_tool.py",
    "private_hf_repo_tools.py",
    "notify_tool.py",
    "web_search_tool.py",
}

# agent/core/*.py files vendored alongside the tools.
CORE_FILES = ["redact.py", "hub_artifacts.py", "hf_access.py"]


def rewrite(src: str) -> str:
    src = re.sub(r"\bfrom agent\.tools\.", "from ml_intern_lib.tools.", src)
    src = re.sub(
        r"\bfrom agent\.core\.session import Event\b",
        "from ml_intern_lib.session_stub import Event",
        src,
    )
    src = re.sub(
        r"\bfrom agent\.core\.tools import ToolSpec\b",
        "from ml_intern_lib.tool_spec import ToolSpec",
        src,
    )
    src = re.sub(
        r"\bfrom agent\.core import telemetry\b",
        "from ml_intern_lib import telemetry_stub as telemetry",
        src,
    )
    src = re.sub(
        r"\bfrom agent\.core\.hub_artifacts\b",
        "from ml_intern_lib.hub_artifacts",
        src,
    )
    src = re.sub(
        r"\bfrom agent\.core\.hf_access\b",
        "from ml_intern_lib.hf_access",
        src,
    )
    return src


def main() -> int:
    if not SRC_TOOLS.is_dir():
        print(f"FATAL: {SRC_TOOLS} not found — run from repo root", file=sys.stderr)
        return 1
    if not DST_TOOLS.is_dir():
        print(f"FATAL: {DST_TOOLS} not found — plugin layout missing?", file=sys.stderr)
        return 1

    # Drop any previously-vendored tool that is now in SKIP — keeps the
    # vendored tree from accumulating dead files when something gets excluded
    # after an earlier sync. __init__.py is plugin-owned and never deleted.
    for name in SKIP:
        if name == "__init__.py":
            continue
        stale = DST_TOOLS / name
        if stale.exists():
            stale.unlink()
            print(f"Removed stale vendored tool: {stale.name}")

    # Tools
    copied = 0
    for src in SRC_TOOLS.glob("*.py"):
        if src.name in SKIP:
            continue
        dst = DST_TOOLS / src.name
        text = src.read_text()
        rewritten = rewrite(text)
        dst.write_text(rewritten)
        copied += 1
    print(f"Vendored {copied} tool files to {DST_TOOLS}")

    # agent/core/*.py files vendored alongside the tools.
    for name in CORE_FILES:
        src_path = SRC_CORE / name
        if not src_path.exists():
            print(f"FATAL: {src_path} not found", file=sys.stderr)
            return 1
        (DST_PKG / name).write_text(rewrite(src_path.read_text()))
        print(f"Vendored {name} to {DST_PKG}/{name}")

    # Sanity check: no remaining `from agent.` imports
    leftover = []
    for f in DST_PKG.rglob("*.py"):
        for i, line in enumerate(f.read_text().splitlines(), start=1):
            if re.search(r"\bfrom agent\.|\bimport agent\.", line):
                leftover.append(f"{f}:{i}: {line.strip()}")
    if leftover:
        print("WARNING — leftover agent.* imports:", file=sys.stderr)
        for line in leftover:
            print(f"  {line}", file=sys.stderr)
        return 2

    print("OK — no leftover agent.* imports")
    return 0


if __name__ == "__main__":
    sys.exit(main())
