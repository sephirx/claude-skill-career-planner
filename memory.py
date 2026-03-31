#!/usr/bin/env python3
"""
Standalone CLI for career-planner memory persistence.
Called by the /career-planner skill after each run.

Usage:
  python memory.py save --workspace /tmp/career-planner-{ts} --query "question"
  python memory.py history [--n 5]
  python memory.py last
"""

import json
import sys
import uuid
from datetime import datetime
from pathlib import Path

MEMORY_PATH = Path("~/.career-planner/history.json").expanduser()


def load() -> dict:
    if not MEMORY_PATH.exists():
        return {"runs": []}
    return json.loads(MEMORY_PATH.read_text(encoding="utf-8"))


def save_memory(data: dict):
    MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_save(workspace: str, query: str):
    ws = Path(workspace)
    final_plan_path = ws / "final_plan.md"
    if not final_plan_path.exists():
        print(f"Error: {final_plan_path} not found", file=sys.stderr)
        sys.exit(1)

    final_plan = final_plan_path.read_text(encoding="utf-8")

    # Extract executive summary (first paragraph after "## 执行摘要")
    summary = ""
    lines = final_plan.splitlines()
    in_summary = False
    for line in lines:
        if "执行摘要" in line:
            in_summary = True
            continue
        if in_summary:
            if line.startswith("---") or (line.startswith("## ") and "执行摘要" not in line):
                break
            if line.strip():
                summary += line.strip() + " "
    summary = summary.strip()[:500]  # cap at 500 chars

    # Extract tracks from tracks.md
    tracks = []
    tracks_path = ws / "tracks.md"
    if tracks_path.exists():
        try:
            tracks = json.loads(tracks_path.read_text(encoding="utf-8"))
        except Exception:
            tracks = []

    data = load()
    run_id = str(uuid.uuid4())[:8]
    record = {
        "id": run_id,
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "tracks": tracks,
        "executive_summary": summary,
        "workspace": str(ws),
        "report_preview": final_plan[:2000],
    }
    data["runs"].append(record)
    save_memory(data)
    print(f"Saved run {run_id} to {MEMORY_PATH}")


def cmd_history(n: int = 5):
    data = load()
    runs = data.get("runs", [])[-n:]
    if not runs:
        print("No history found.")
        return
    for r in runs:
        ts = r.get("timestamp", "")[:16]
        query = r.get("query", "")
        run_id = r.get("id", "")
        tracks = ", ".join(r.get("tracks", []))
        print(f"[{ts}] #{run_id}  Q: {query}")
        if tracks:
            print(f"         Tracks: {tracks}")
        summary = r.get("executive_summary", "")
        if summary:
            print(f"         {summary[:120]}...")
        print()


def cmd_last():
    data = load()
    runs = data.get("runs", [])
    if not runs:
        print("No history found.")
        return
    r = runs[-1]
    print(json.dumps(r, ensure_ascii=False, indent=2))


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(0)

    cmd = args[0]

    if cmd == "save":
        workspace = ""
        query = ""
        i = 1
        while i < len(args):
            if args[i] == "--workspace" and i + 1 < len(args):
                workspace = args[i + 1]
                i += 2
            elif args[i] == "--query" and i + 1 < len(args):
                query = args[i + 1]
                i += 2
            else:
                i += 1
        if not workspace:
            print("Error: --workspace required", file=sys.stderr)
            sys.exit(1)
        cmd_save(workspace, query)

    elif cmd == "history":
        n = 5
        if "--n" in args:
            idx = args.index("--n")
            if idx + 1 < len(args):
                n = int(args[idx + 1])
        cmd_history(n)

    elif cmd == "last":
        cmd_last()

    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
