"""
stop_hook.py - Ralph Wiggum Stop Hook
======================================
Intercepts Claude's exit. If an active task is incomplete, re-injects
the prompt so Claude keeps working until the task moves to /Done.

How it works:
  - Claude finishes responding → tries to exit → this hook runs
  - Hook checks: is there an active_task.json?
  - If YES and task NOT in /Done → print continuation prompt, exit 2 (re-inject)
  - If YES and task IN /Done   → clear state, exit 0 (allow stop)
  - If NO active task          → exit 0 (allow stop)

Exit codes:
  0 = allow Claude to stop
  2 = block stop, inject stdout as new user message (loop continues)
"""

import sys
import json
from pathlib import Path
from datetime import datetime

VAULT = Path(__file__).parent.parent.parent  # AI_Employee_Vault/
ACTIVE_TASK_FILE = VAULT / ".claude" / "active_task.json"
DONE_FOLDER = VAULT / "Done"
LOGS = VAULT / "Logs"

MAX_ITERATIONS = 10


def log(message: str):
    """Write to daily log."""
    try:
        LOGS.mkdir(parents=True, exist_ok=True)
        log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.json"
        existing = []
        if log_file.exists():
            try:
                existing = json.loads(log_file.read_text(encoding="utf-8"))
                if not isinstance(existing, list):
                    existing = [existing]
            except Exception:
                existing = []
        existing.append({
            "timestamp": datetime.now().isoformat(),
            "action_type": "ralph_wiggum_hook",
            "message": message
        })
        log_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    except Exception:
        pass


def main():
    # Read hook input from stdin
    try:
        hook_input = json.loads(sys.stdin.read())
    except Exception:
        hook_input = {}

    # No active task — let Claude stop
    if not ACTIVE_TASK_FILE.exists():
        sys.exit(0)

    # Load active task state
    try:
        state = json.loads(ACTIVE_TASK_FILE.read_text(encoding="utf-8"))
    except Exception:
        ACTIVE_TASK_FILE.unlink(missing_ok=True)
        sys.exit(0)

    task_name = state.get("task_name", "unknown")
    task_file = state.get("task_file", "")
    prompt = state.get("prompt", "")
    iteration = state.get("iteration", 0)
    max_iter = state.get("max_iterations", MAX_ITERATIONS)

    # Check max iterations
    if iteration >= max_iter:
        log(f"Ralph Wiggum: MAX ITERATIONS ({max_iter}) reached for task '{task_name}'. Stopping.")
        print(f"⚠️ Ralph Wiggum loop reached maximum iterations ({max_iter}). Task '{task_name}' may need manual review. Check Needs_Action/ folder.")
        ACTIVE_TASK_FILE.unlink(missing_ok=True)
        sys.exit(0)

    # Check if task file is in Done/
    if task_file:
        task_path = Path(task_file)
        task_filename = task_path.name
        # Check if task moved to Done (with any prefix like DONE_*)
        done_matches = list(DONE_FOLDER.glob(f"*{task_filename}"))
        if not done_matches:
            # Also check for original filename
            done_matches = list(DONE_FOLDER.glob(f"{task_filename}"))

        if done_matches:
            log(f"Ralph Wiggum: Task '{task_name}' found in Done/. Loop complete after {iteration} iterations.")
            ACTIVE_TASK_FILE.unlink(missing_ok=True)
            sys.exit(0)

    # Task not complete — increment iteration and re-inject prompt
    iteration += 1
    state["iteration"] = iteration
    ACTIVE_TASK_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

    log(f"Ralph Wiggum: Iteration {iteration}/{max_iter} for task '{task_name}'. Re-injecting prompt.")

    # Output continuation prompt — this gets sent back to Claude as a new message
    continuation = f"""[Ralph Wiggum Loop - Iteration {iteration}/{max_iter}]

Task: {task_name}
Status: NOT COMPLETE YET (task file not found in Done/ folder)

Continue working on the task. Remember:
{prompt}

When the task is complete, make sure the task file is moved to Done/.
If you cannot complete the task, explain why and I will help.
"""
    print(continuation)
    sys.exit(2)  # Exit code 2 = block stop + re-inject


if __name__ == "__main__":
    main()
