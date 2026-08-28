# Workflows

End-to-end loops. Tracker moves happen *at* the trigger, not batched at the
end — each step below names the trigger, not just the command.

## 1. Feature delivery

If the project already has a design/planning workflow, these steps slot into
it rather than replacing it: **the plan's phases become the sub-issues.** Don't
invent a second decomposition — two structures for one body of work is the
problem a tracker is supposed to solve.

1. **Create the epic** once you can state its completion condition. No
   condition, no epic yet — go do the design first.
   `ghp.py new "<Outcome>" --label epic`
2. **Design/plan the work**, wherever the project keeps that. This happens
   before sub-issues exist — you can't decompose what isn't planned.
3. **Populate sub-issues from the plan's phases**, one per phase, as soon as
   the plan is written — not as you get to each phase. A `batch` manifest
   keeps this reviewable before it becomes N live issues:
   `ghp.py batch manifest.json` (each row: title, `--parent <epic>`,
   `--milestone`, body per the four-part shape in SKILL.md).
4. **Move one to In progress the moment you start it** — not when you
   remember to update the board:
   `ghp.py set <n> Status="In progress"`
5. **Build it or delegate it.** Delegating to a subagent doesn't skip step 4;
   set status before dispatch, not after it returns.
6. **Verify** using the project's existing check — its test command, its
   verification floor — not a new one invented here.
7. **Move to Done the moment verification passes** — before or alongside the
   commit, not left at "In progress" once the work is actually finished:
   `ghp.py set <n> Status="Done"`. **`Status` and open/closed are two separate
   axes** — `Status` is a Projects v2 board field you set by hand; open/closed
   is the issue's own state, which only GitHub itself flips (via merge or
   `gh issue close`). Setting `Status=Done` does not close the issue, and
   closing the issue does not move `Status` — do both, at their own triggers
   (this step for `Status`, step 9 for closing).
8. **Commit.** Reference the issue from the commit (`Fixes #N` if it closes
   it); never write the SHA into the issue. The reference survives a rebase in
   that direction and not the other.
9. **Open a PR and merge it, rather than pushing straight to the default
   branch.** `Fixes #N` closes the issue on its own once the commit reaches
   the default branch — that part needs no extra step, PR or not. What a
   direct-to-main commit skips is `Linked pull requests`, a native Projects v2
   field that only populates from an actual PR merging in. A direct commit
   closes the issue exactly as well and leaves that field empty forever, with
   nothing erroring to say so. `gh pr create`, then merge with whatever merge
   strategy the project already uses (check recent PRs rather than defaulting
   to one) — the merge is the one action that both closes the issue and links
   it.

   **Don't call `gh issue close` after this.** `Fixes #N` already fired; a
   manual close either no-ops (`already closed`) or, worse, reads as the thing
   that did the work when it didn't. Verify what actually closed it before
   trusting a self-report here — `git log -1 --format='%B' <sha>` on the
   commit that reached the default branch is the check, not a plausible story
   about board automations.

   `Fixes #N` only fires once the commit reaches GitHub. On an unpushed local
   branch, or a long-lived local branch integrated by rebase-and-fast-forward
   with no PR, it's documentation, not a close — close explicitly in that case
   (`gh issue close <n> --comment "Verified: <the command you ran>"`) rather
   than assuming the trailer did it.
10. **Post the evidence command as a comment**, so the basis stays inspectable
    even though the close itself is automatic:
    `gh issue comment <n> --body "Verified: <the command you ran>"`
    (fold this into the PR description instead if the project mirrors PR
    descriptions onto the closed issue — check once, don't assume it does).
11. **Run `ghp.py deps <n>` and fix what it flags.** Closing updates the
    relationship and nothing else. Dependents still describe themselves as
    blocked, and any check in their body written against the old state has
    just inverted. This is the doc rot a tracker was supposed to end,
    relocated into issue bodies — it needs the same one command to catch.

    Epic progress rolls up from sub-issue closure automatically — don't
    hand-close the epic until its own completion condition is met (workflow 5).

## 2. Defect triage

An unreproduced report is a question, not a ticket. Reproduce first; only a
reproduced defect gets an issue number.

1. **Reproduce.** If you can't, that's the outcome — ask the reporter for
   more, don't file speculatively.
2. **File with the repro in the body**, not "see Slack thread": exact steps,
   expected vs. actual, the command that shows it.
   `ghp.py new "<symptom>" --label bug --body-file repro.md`
3. **Keep severity and priority separate** — they answer different questions.
   Severity: how bad it is when it happens (data loss vs. cosmetic). Priority:
   whether we act now. Both combinations are real — catastrophic-but-never-
   happens, and minor-but-blocking-a-launch. If the board has only a Priority
   field, put severity in the body rather than collapsing the two.
   `ghp.py set <n> Priority=<p>`
4. **Assign or park explicitly.** Leaving `Assignee` blank *and* `Status` at
   Todo is the ambiguous state that lets a filed bug rot — either put a name
   on it or move it to a backlog/icebox status on purpose.
5. **Fix the root cause** the repro points at, not the first caller that
   happens to surface it.
6. **Verify against the original repro** — rerun the exact steps from step 1,
   not a new happy-path check.
7. **Close with that rerun as the evidence command.**

## 3. Out-of-scope discovery mid-task

The most common case, handled worst when skipped. You're implementing X,
you notice Y.

1. **Don't widen the current change.** Y is not X's problem to fix, even if
   it's three lines.
2. **File Y immediately**, while you have the context — not at end-of-session
   from memory. Enough detail that someone else (or future you) can act
   without reopening this conversation: file:line, what's wrong, why it's
   separate from X.
   `ghp.py new "<Y>" --label bug --body-file y.md`
3. **Link it if related to X's epic or issue** (`--parent`, or mention `#N`
   in the body) so it's discoverable from that side too.
4. **Keep going on X.** Don't stop to fix Y now, and don't just mention Y in
   X's commit message — a commit message isn't searchable as backlog, an
   issue is.

## 4. Blocker found

1. **File the blocking work as its own item** — same rules as any other
   issue (completion condition, evidence command).
2. **Set `blockedBy` on the blocked item:**
   `ghp.py block <blocked> --by <blocker>`
3. **State specifically what it's waiting for**, in the blocked item's body.
   "Needs auth" is not actionable. "Needs `GET /me/orgs` to embed
   the org name" is — someone can pick up the blocker without asking what
   the blocked item actually needs from it.
4. **Make the status reflect reality** the moment you discover the
   dependency, not when someone asks why it hasn't moved. Use a Blocked status
   if the board has one; otherwise leave it in Todo — the `blockedBy` link is
   the queryable fact, and inventing a status option to express it is worse
   than relying on the native relationship.

## 5. Milestone or epic close-out

1. **Walk every item's stated done-condition** — the "Done when" from its
   body, not a vibe check.
2. **Close what passes**, with evidence per item (same as workflow 1 steps 9-10),
   then `ghp.py deps <n>` each one — a milestone closes many items at once,
   which is where stale "Blocked" prose piles up fastest.
3. **Re-home what doesn't pass** — move it to a later milestone
   (`ghp.py set <n> --milestone <next>`) or unparent it — rather than
   dragging the whole milestone or epic forward to cover it.
4. **Close the epic/milestone only once its own completion condition is met**
   by what's actually closed. If it can't close, that's a signal: something
   parented under it was never required by the completion condition in the
   first place (see SKILL.md, "Epics need a completion condition") — unparent
   it instead of stretching the epic to include it.

## Two habits, threaded through all five

- **Close with evidence.** The command that proves it goes in the closing
  comment. "Done" without a check is the failure the tracker exists to
  prevent.
- **Status moves when the work moves.** Set it at the trigger (start, block,
  discover, verify) — not batched at session end. Batched-at-the-end is prose
  with extra steps; it has the same staleness problem status docs had, just
  relocated.
