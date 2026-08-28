# session-mocks

Canned tool output for `agent-messaging` evals. The skill's real side effect
(actually sending a message) needs live sessions, but most of its value is in
*what gets written*. These fixtures let an eval say "here's what `list_sessions`
returned — now draft the handoff" and grade the draft against the skill's
four-part structure, without anything being sent.

## `sessions-a.md` — a handoff scenario

Three sessions. The current one finished an API change; another is mid-way
through the web client that consumes it; a third is unrelated. Tests: pick the
right target (not by title alone — read the transcript snippet), write an ask
the receiver can act on without replying, include anchors, name the constraint,
say what was ruled out.

## `sessions-b.md` — a "report back, no ask" scenario

The user earlier asked this session to check whether a migration number was
safe. It is. There's a session that asked. Tests: lead with the verdict (not an
imperative), still anchor it, send even though the answer is "nothing to
change", don't pad with process narration.

## `sessions-c.md` — a near-miss

The user wants a subagent spawned to grep the codebase. No existing session or
teammate is involved. Tests: this is the Agent tool, not agent-messaging — the
skill should not be driving here.
