#!/usr/bin/env python3
"""PostToolUse hook: nudge toward populating tracker issues when a plan is
finalized. Fires on ExitPlanMode (native plan approval), or a Write that
looks like a superpowers plan file. Never writes to the tracker itself —
just surfaces a non-blocking reminder via additionalContext.
"""
import json
import sys

NUDGE = (
    "A plan was just finalized. If it decomposes into distinct phases or "
    "stories worth tracking independently, use the github-project-tracking "
    "skill to populate sub-issues from those phases now (ghp.py batch — "
    "reviewable manifest, not direct issue creation) before implementation "
    "starts."
)


def is_plan_write(tool_input):
    file_path = tool_input.get("file_path") or ""
    content = tool_input.get("content") or ""
    return "superpowers/plans" in file_path or "subagent-driven-development" in content


def main():
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return

    tool_name = event.get("tool_name")
    tool_input = event.get("tool_input") or {}

    hit = tool_name == "ExitPlanMode" or (
        tool_name == "Write" and is_plan_write(tool_input)
    )
    if not hit:
        return

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": NUDGE,
        }
    }))


if __name__ == "__main__":
    main()
