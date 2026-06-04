"""
ralph_wiggum.py - Task State Manager
=====================================
Creates and manages active_task.json for the Ralph Wiggum Stop hook.

Usage:
    python ralph_wiggum.py start "task_name" "task_file.md" "prompt text" [--max-iter 10]
    python ralph_wiggum.py status
    python ralph_wiggum.py clear
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

VAULT = Path(__file__).parent.parent / "AI_Employee_Vault"
ACTIVE_TASK_FILE = VAULT / ".claude" / "active_task.json"
DONE_FOLDER = VAULT / "Done"


def cmd_start(args):
    """Create active_task.json to begin a Ralph Wiggum loop."""
    task_name = args.task_name
    task_file = args.task_file
    prompt = args.prompt
    max_iter = args.max_iter

    # Resolve task_file relative to vault if not absolute
    task_path = Path(task_file)
    if not task_path.is_absolute():
        task_path = VAULT / task_file

    state = {
        "task_name": task_name,
        "task_file": str(task_path),
        "prompt": prompt,
        "iteration": 0,
        "max_iterations": max_iter,
        "started_at": datetime.now().isoformat(),
    }

    ACTIVE_TASK_FILE.parent.mkdir(parents=True, exist_ok=True)
    ACTIVE_TASK_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

    print(f"[Ralph Wiggum] Loop started for task: '{task_name}'")
    print(f"  Task file: {task_path}")
    print(f"  Max iterations: {max_iter}")
    print(f"  Move task file to Done/ when complete to stop the loop.")


def cmd_status(args):
    """Show current active task status."""
    if not ACTIVE_TASK_FILE.exists():
        print("[Ralph Wiggum] No active task.")
        return

    state = json.loads(ACTIVE_TASK_FILE.read_text(encoding="utf-8"))
    task_name = state.get("task_name", "unknown")
    task_file = state.get("task_file", "")
    iteration = state.get("iteration", 0)
    max_iter = state.get("max_iterations", 10)
    started_at = state.get("started_at", "unknown")

    print(f"[Ralph Wiggum] Active task: '{task_name}'")
    print(f"  File: {task_file}")
    print(f"  Iterations: {iteration}/{max_iter}")
    print(f"  Started: {started_at}")

    # Check if in Done/
    if task_file:
        task_filename = Path(task_file).name
        done_matches = list(DONE_FOLDER.glob(f"*{task_filename}"))
        if done_matches:
            print(f"  Status: COMPLETE (found in Done/)")
        else:
            print(f"  Status: IN PROGRESS (not in Done/ yet)")


def cmd_clear(args):
    """Clear the active task (abort the loop)."""
    if not ACTIVE_TASK_FILE.exists():
        print("[Ralph Wiggum] No active task to clear.")
        return

    state = json.loads(ACTIVE_TASK_FILE.read_text(encoding="utf-8"))
    task_name = state.get("task_name", "unknown")
    ACTIVE_TASK_FILE.unlink()
    print(f"[Ralph Wiggum] Cleared active task: '{task_name}'")


def main():
    parser = argparse.ArgumentParser(
        description="Ralph Wiggum Task State Manager"
    )
    subparsers = parser.add_subparsers(dest="command")

    # start
    start_parser = subparsers.add_parser("start", help="Start a Ralph Wiggum loop")
    start_parser.add_argument("task_name", help="Human-readable task name")
    start_parser.add_argument("task_file", help="Path to task file (relative to vault or absolute)")
    start_parser.add_argument("prompt", help="Continuation prompt for Claude")
    start_parser.add_argument("--max-iter", type=int, default=10, help="Max iterations (default: 10)")

    # status
    subparsers.add_parser("status", help="Show current active task status")

    # clear
    subparsers.add_parser("clear", help="Clear active task (abort loop)")

    args = parser.parse_args()

    if args.command == "start":
        cmd_start(args)
    elif args.command == "status":
        cmd_status(args)
    elif args.command == "clear":
        cmd_clear(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
