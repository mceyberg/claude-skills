# Changelog

Versions are the plugin's `version` in `plugin.json`.

## 0.7.0
- `ux-review`: storyboarding is three rounds: a states table in text, then pieces in chat, then whole screens on the canvas. Each round opens only its own questions. This came from an eyberg.co epic where about two thirds of the sign-off notes were labels, punctuation and button looks, and most of the rest were states no board had shown.
- `ux-review`: new setting `boards`, the project's command that draws boards from its real components. Hand-drawn controls aren't allowed where the project has the piece.
- `ux-review`: new setting `ux rules`, the one page with the project's design rules and the owner's decisions. It is read first, given to every implementer and reviewer, and is where new decisions go, instead of an agent's memory.
- `ux-review`: a fresh reviewer checks the storyboard before the owner sees it.
- `ux-review`: the sign-off page folds the rows the reviewer found matching their board into one list and shows the others first (`match` and `diff` in the manifest).
- `ux-review`: design rounds run in a session of their own. A screen with several new states or messages is a storyboard, not a built sign-off.

## 0.6.0
- `ux-review`: Design inputs gain a "Reuses" line: the existing components, messages and patterns used, and each new one with its reason. The owner picks new messages and patterns before they are built (new setting `new messages and patterns`; `agent` turns that off), and the reviewer checks the build against the line. This came from two sessions wording the same failed save differently on the same day.
- `ux-review`: `Sources:` must show the mockup to someone who wasn't in the conversation (a link or an image) and quote the owner. A paraphrase alone makes the ticket not ready, and the driver and reviewer compare the build with the linked source.

## 0.5.3
- `ux-review`: one active storyboard canvas per project; once it holds 10 storyboard pages the next storyboard starts `<Project> Storyboard Canvas 2`, and older canvases are kept and listed in `CLAUDE.md`. A single ever-growing canvas gets expensive to read.

## 0.5.2
- `ux-review`: an iOS Simulator pass for changes to text fields, focus, page height, fixed bars, or shared button and field styles (`references/ios-check.md`): what to check, and which simulator quirks aren't bugs. This came from eyberg.co, where a desktop window at 375 missed wrong keypads, hidden bars and controls running off their card.

## 0.5.1
- `ux-review`: a third size, **built sign-off**, for a new section, card or state on an existing page made from kit components: an in-chat pick, then owner sign-off on built screenshots, with no canvas. Storyboards are now only for a new page or a new multi-step flow. This came from eyberg.co's email intake, where the real gaps showed up only on the build.

## 0.5.0
- `ux-review`: SKILL.md split for progressive disclosure. The canvas conventions move to `references/storyboard-canvas.md` and the sign-off page and After Submit steps to `references/signoff-page.md`; Settings, sizes, naming, Design inputs, Build and check and Stop watching stay in SKILL.md. Added fixture-mode evals and `test-fixtures/ux-demo/`; a before/after run showed no regression.
- `ux-review`: Stop watching now says to keep the watch while waiting for the owner and stop only when the work is done.
- `ux-review`: sign-off page images expand on click (click or Esc to close).
- `ux-review`: storyboard and sign-off pages are named `YYYY-MM-DD (#<ticket>): <Feature> Storyboard|UX Sign-off`; the canvas is `<Project> Storyboard Canvas`. `signoff.py title` and `signoff.py page` produce the name and a titled copy of the page; `batch` derives `meta.title` from `meta.feature`, `meta.ticket` and `meta.date`.
- `ux-review`: sessions stop watching the sign-off page and the storyboard canvas when their work on it is done, so later comments don't wake them.
- `ux-review`: folder convention (canvas in `<Project>`, sign-offs in `<Project> / Design Sign-offs`); the agent files artifacts there when the Artifact tool supports it, and otherwise says nothing about folders.

## 0.4.0
- Move the plugin to the repo root: `skills/`, `hooks/` and `.claude-plugin/` (was `.claude/plugins/personal/`). The marketplace entry now uses `"source": "./"`.
- `plugin.json` lists every skill and adds `repository`, `license` and `keywords`.
- Add `SCOPE.md`, `SECURITY.md`, issue templates, a PR template and a `checks` CI workflow; PRs are collaborator-only.
- Plugin renamed `personal-skills` → `agent-workflows`, so skills are now `agent-workflows:<skill>` and the install ID is `agent-workflows@mceyberg`. Remove the old plugin, then reinstall.

## 0.3.0
- `github-project-tracking`: set native Issue Type (`--type`), auto-stamp Start date and
  current Iteration on `Status="In progress"`, `parent_ref` in `batch` manifests.
- Marketplace renamed `personal-skills` → `mceyberg`. Re-add the marketplace and reinstall.

## 0.2.x
- Add the `ux-review` skill.

## 0.1.0
- Initial release: `github-project-tracking` and `agent-messaging`.
