#!/usr/bin/env python3
"""Fail if plugin content changed without a correct semver bump.

Does not inspect what changed or judge whether it's a patch/minor/major — it
only checks that when any shipped plugin file differs from the base ref, the
`version` in plugin.json moved forward by exactly one canonical semver step:

    x.y.z -> x.y.(z+1)   patch
    x.y.z -> x.(y+1).0   minor
    x.y.z -> (x+1).0.0   major

Usage:  check_version_bump.py <base-ref>
        (compares <base-ref> against the current working tree / HEAD)
"""
import json
import re
import subprocess
import sys

# The plugin lives at the repo root; these paths are what users receive.
MANIFEST = ".claude-plugin/plugin.json"
SHIPPED = ("skills", "hooks", MANIFEST)
# Before 0.4.0 the plugin lived here. Read the base version from it when the new path is absent.
LEGACY_MANIFEST = ".claude/plugins/personal/.claude-plugin/plugin.json"
# Test fixtures, not shipped behaviour — churn here doesn't require a bump.
EXCLUDE = re.compile(r"/evals/")

SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def run(*args):
    return subprocess.run(args, capture_output=True, text=True).stdout


def parse(v, where):
    m = SEMVER.match(v.strip())
    if not m:
        sys.exit(f"error: {where} version {v!r} is not plain X.Y.Z semver")
    return tuple(int(x) for x in m.groups())


def version_at(ref):
    blob = run("git", "show", f"{ref}:{MANIFEST}") or run("git", "show", f"{ref}:{LEGACY_MANIFEST}")
    if not blob.strip():
        return None  # manifest didn't exist on base -> new plugin
    return parse(json.loads(blob)["version"], f"{ref}")


def current_version():
    with open(MANIFEST) as f:
        return parse(json.load(f)["version"], "working tree")


def content_changed(base):
    changed = run("git", "diff", "--name-only", f"{base}...HEAD", "--", *SHIPPED)
    return [p for p in changed.splitlines() if p and not EXCLUDE.search(p)]


def valid_step(old, new):
    x, y, z = old
    return new in {(x, y, z + 1), (x, y + 1, 0), (x + 1, 0, 0)}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = sys.argv[1]

    old = version_at(base)
    new = current_version()

    if old is None:
        print(f"ok: new plugin manifest at {new[0]}.{new[1]}.{new[2]}, nothing to compare")
        return

    files = content_changed(base)
    ov = ".".join(map(str, old))
    nv = ".".join(map(str, new))

    if not files:
        if new < old:
            sys.exit(f"error: version went backwards {ov} -> {nv} with no content change")
        print(f"ok: no shipped plugin changes since {base} (version {nv})")
        return

    if new == old:
        listing = "\n  ".join(files)
        sys.exit(
            f"error: plugin content changed but version is still {ov}. "
            f"Bump `version` in {MANIFEST}.\nChanged:\n  {listing}"
        )

    if not valid_step(old, new):
        sys.exit(
            f"error: {ov} -> {nv} is not a single semver step. Expected one of "
            f"{old[0]}.{old[1]}.{old[2] + 1}, {old[0]}.{old[1] + 1}.0, or {old[0] + 1}.0.0"
        )

    print(f"ok: {ov} -> {nv} for {len(files)} changed file(s)")


if __name__ == "__main__":
    main()
