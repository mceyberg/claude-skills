# Changelog

Versions are the plugin's `version` in `plugin.json`.

## 0.5.0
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
