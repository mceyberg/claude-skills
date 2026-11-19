#!/usr/bin/env python3
"""Set GitHub Projects v2 fields by NAME instead of hunting node IDs.

The whole reason this exists: every project field, select option, and iteration
is addressed by an opaque ID (PVTSSF_..., 79628723, d2c335bc). Doing that by hand
means a GraphQL round-trip per lookup, and a wrong ID fails silently.

  ./ghp.py projects                      # projects linked to this repo
  ./ghp.py link 3                        # make project 3 the repo's default
  ./ghp.py fields                        # dump every field + its options/iterations
  ./ghp.py list                          # board as a table (correct key handling)
  ./ghp.py set 12 Status="In progress" Priority=P0 "Start date=2026-07-13"
  ./ghp.py set 12 --milestone 1.2 --title "New title" --parent 2
  ./ghp.py new "Title" --body-file b.md --label story --parent 2 Status=Todo Team=web
  ./ghp.py new "Title" --type Bug ...    # native Issue Type (also on `set`, and "type" in batch specs)
  ./ghp.py deps 26                       # blockers + dependents, and stale prose

Owner/repo come from `gh repo view` (the checked-out repo). The project is the
one linked to that repo — auto-detected when the repo has exactly one. With zero
or several, ghp.py stops and asks: pass `--project N` or set `$GH_PROJECT`.
Requires: gh >= 2.97 (native --parent), authed with the `project` scope.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys


def sh(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"! {' '.join(args[:4])}...\n{(r.stderr or r.stdout).strip()}")
    return r.stdout


def gql(q):
    d = json.loads(sh("gh", "api", "graphql", "-f", f"query={q}"))
    if "errors" in d:
        sys.exit("! graphql: " + json.dumps(d["errors"]))
    return d["data"]


_repo = []


def repo():
    if not _repo:
        d = json.loads(sh("gh", "repo", "view", "--json", "owner,name"))
        _repo.append((d["owner"]["login"], d["name"]))
    return _repo[0]


def resolve_project(explicit):
    """The project to operate on. No silent default: explicit flag/env, else the
    repo's single linked project, else stop and list the choices."""
    if explicit is not None:
        return explicit
    if os.environ.get("GH_PROJECT"):
        return int(os.environ["GH_PROJECT"])
    owner, name = repo()
    linked = linked_projects()
    if len(linked) == 1:
        return linked[0]["number"]
    if not linked:
        sys.exit(f"! no project linked to {owner}/{name}. Confirm with the user "
                 f"whether to track work here; if so create/link a board, then "
                 f"`ghp.py link <n>`. Or pass --project <n> for a one-off.")
    opts = "\n".join(f"    {p['number']}  {p['title']}" for p in linked)
    sys.exit(f"! {owner}/{name} has {len(linked)} linked projects — ask the user "
             f"which, then `ghp.py link <n>` to make it the default:\n{opts}")


_cache = {}


def current_iteration(iters):
    """Title of the iteration containing today, else None."""
    today = datetime.date.today()
    for i in iters:
        start = datetime.date.fromisoformat(i["startDate"])
        if start <= today < start + datetime.timedelta(days=i["duration"]):
            return i["title"]
    return None


def already_set(iid, names):
    """Lowercased names of the date/iteration fields this item already has a value for."""
    q = f"""{{ node(id:"{iid}"){{ ... on ProjectV2Item{{ fieldValues(first:50){{ nodes{{
        ... on ProjectV2ItemFieldDateValue{{ field{{ ... on ProjectV2Field{{ name }} }} }}
        ... on ProjectV2ItemFieldIterationValue{{ field{{ ... on ProjectV2IterationField{{ name }} }} }}
      }} }} }} }} }}"""
    nodes = gql(q)["node"]["fieldValues"]["nodes"]
    return {n["field"]["name"].lower() for n in nodes if n.get("field")} & names


def project(num):
    """Project id + {field name: {id, type, options|iterations}}.

    Iterations MUST merge completedIterations — backfilling historical work is the
    main use, and past iterations live only in that second list.
    """
    if num in _cache:
        return _cache[num]
    owner, _ = repo()
    body = f"""projectV2(number:{num}){{ id title
      fields(first:50){{ nodes{{
        ... on ProjectV2Field{{ id name dataType }}
        ... on ProjectV2SingleSelectField{{ id name options{{ id name }} }}
        ... on ProjectV2IterationField{{ id name configuration{{
            iterations{{ id title startDate duration }} completedIterations{{ id title }} }} }}
      }} }} }}"""
    data = None
    for root in ("user", "organization"):
        try:
            d = gql(f'{{ {root}(login:"{owner}"){{ {body} }} }}')
            if d.get(root) and d[root].get("projectV2"):
                data = d[root]["projectV2"]
                break
        except SystemExit:
            continue
    if not data:
        sys.exit(f"! project {num} not found for {owner}")
    fields = {}
    for f in data["fields"]["nodes"]:
        if not f:
            continue
        e = {"id": f["id"], "type": f.get("dataType", "")}
        if "options" in f:
            e["type"] = "SINGLE_SELECT"
            e["choices"] = {o["name"]: o["id"] for o in f["options"]}
        if "configuration" in f:
            e["type"] = "ITERATION"
            c = f["configuration"]
            e["choices"] = {
                i["title"]: i["id"]
                for i in c["completedIterations"] + c["iterations"]
            }
            e["current"] = current_iteration(c["iterations"])
        fields[f["name"]] = e
    _cache[num] = (data["id"], fields)
    return _cache[num]


def item_id(issue, num, add=True):
    owner, name = repo()
    pid, _ = project(num)
    q = f"""{{ repository(owner:"{owner}",name:"{name}"){{ issue(number:{issue}){{
        projectItems(first:20){{ nodes{{ id project{{ id }} }} }} }} }} }}"""
    for n in gql(q)["repository"]["issue"]["projectItems"]["nodes"]:
        if n["project"]["id"] == pid:
            return n["id"]
    if not add:
        return None
    url = f"https://github.com/{owner}/{name}/issues/{issue}"
    out = sh("gh", "project", "item-add", str(num), "--owner", owner,
             "--url", url, "--format", "json")
    return json.loads(out)["id"]


def autostart(pairs, fields, lookup, iid):
    """Moving to 'In progress' also stamps Start date and the current Iteration.

    Only fills what exists on the board, what the caller didn't set explicitly, and
    what the item doesn't already have — re-setting the status must not move the start.
    """
    st = [v.strip().lower() for k, v in (p.split("=", 1) for p in pairs if "=" in p)
          if k.strip().lower() == "status"]
    if "in progress" not in st:
        return []
    given = {p.split("=", 1)[0].strip().lower() for p in pairs}
    want = {}
    if "start date" in lookup and fields[lookup["start date"]]["type"] == "DATE":
        want["start date"] = datetime.date.today().isoformat()
    if "iteration" in lookup and fields[lookup["iteration"]].get("current"):
        want["iteration"] = fields[lookup["iteration"]]["current"]
    want = {k: v for k, v in want.items() if k not in given}
    skip = already_set(iid, set(want)) if want else set()
    return [f"{lookup[k]}={v}" for k, v in want.items() if k not in skip]


def set_fields(issue, pairs, num, quiet=False):
    """pairs: ['Status=Done', 'Priority=P0']. Field names are case-insensitive."""
    if not pairs:
        return
    pid, fields = project(num)
    iid = item_id(issue, num)
    lookup = {k.lower(): k for k in fields}
    pairs = list(pairs) + autostart(pairs, fields, lookup, iid)
    for pair in pairs:
        if "=" not in pair:
            sys.exit(f"! expected Field=Value, got {pair!r}")
        raw, val = pair.split("=", 1)
        key = lookup.get(raw.strip().lower())
        if not key:
            sys.exit(f"! no field {raw!r}. Have: {', '.join(sorted(fields))}")
        f = fields[key]
        cmd = ["gh", "project", "item-edit", "--id", iid,
               "--project-id", pid, "--field-id", f["id"]]
        if f["type"] in ("SINGLE_SELECT", "ITERATION"):
            opt = f["choices"].get(val)
            if not opt:
                sys.exit(f"! {key}: no option {val!r}. "
                         f"Have: {', '.join(f['choices'])}")
            flag = ("--single-select-option-id" if f["type"] == "SINGLE_SELECT"
                    else "--iteration-id")
            cmd += [flag, opt]
        elif f["type"] == "DATE":
            cmd += ["--date", val]
        elif f["type"] == "NUMBER":
            cmd += ["--number", val]
        else:
            cmd += ["--text", val]
        sh(*cmd)
        if not quiet:
            print(f"  #{issue} {key} = {val}")


def cmd_fields(a):
    _, fields = project(a.project)
    for name, f in fields.items():
        line = f"{name:<22} {f['type']}"
        if "choices" in f:
            line += "  [" + ", ".join(f["choices"]) + "]"
        print(line)


def cmd_list(a):
    owner, _ = repo()
    items = json.loads(sh("gh", "project", "item-list", str(a.project),
                          "--owner", owner, "--limit", "200",
                          "--format", "json"))["items"]
    # NOTE: keys are the field's DISPLAY NAME lowercased, spaces intact
    # ("start date", not startDate). A wrong key reads as an unset field.
    cols = [c.strip() for c in a.columns.split(",")]
    rows = []
    for i in items:
        c = i.get("content", {})
        if not c.get("number"):
            continue
        # item-level 'title' is a stale cache; content.title is live
        row = [str(c["number"]), c.get("title", "")[:48]]
        for col in cols:
            v = i.get(col.lower(), "-")
            row.append(v.get("title", "-") if isinstance(v, dict) else (v or "-"))
        rows.append(row)
    rows.sort(key=lambda r: int(r[0]))
    hdr = ["#", "title"] + cols
    w = [max(len(r[i]) for r in [hdr] + rows) for i in range(len(hdr))]
    for r in [hdr] + rows:
        print("  ".join(x.ljust(w[i]) for i, x in enumerate(r)))


def cmd_set(a):
    edit = []
    if a.title:
        edit += ["--title", a.title]
    if a.milestone:
        edit += ["--milestone", a.milestone]
    if a.parent:
        edit += ["--parent", str(a.parent)]
    for l in a.label or []:
        edit += ["--add-label", l]
    if a.type:
        edit += ["--type", a.type]
    if edit:
        sh("gh", "issue", "edit", str(a.issue), *edit)
        print(f"  #{a.issue} issue fields updated")
    set_fields(a.issue, a.pairs, a.project)


def ensure_milestone(title, description=None):
    """Idempotent. Creates if missing, updates the description if given."""
    owner, name = repo()
    existing = {m["title"]: m["number"]
                for m in json.loads(sh("gh", "api",
                                       f"repos/{owner}/{name}/milestones",
                                       "--paginate"))}
    if title not in existing:
        out = sh("gh", "api", f"repos/{owner}/{name}/milestones",
                 "-f", f"title={title}",
                 *(["-f", f"description={description}"] if description else []))
        return json.loads(out)["number"]
    if description:
        sh("gh", "api", "-X", "PATCH",
           f"repos/{owner}/{name}/milestones/{existing[title]}",
           "-f", f"description={description}")
    return existing[title]


def create_issue(spec, num):
    """spec: {title, body|body_file, labels[], milestone, parent, close, fields{}}"""
    cmd = ["gh", "issue", "create", "--title", spec["title"]]
    cmd += (["--body-file", spec["body_file"]] if spec.get("body_file")
            else ["--body", spec.get("body", "")])
    for l in spec.get("labels", []):
        cmd += ["--label", l]
    if spec.get("type"):  # native Issue Type: Bug | Task | Feature | Epic (org/repo-defined)
        cmd += ["--type", spec["type"]]
    if spec.get("milestone"):
        ensure_milestone(spec["milestone"])
        cmd += ["--milestone", spec["milestone"]]
    url = sh(*cmd).strip().split("\n")[-1]
    n = int(url.rstrip("/").split("/")[-1])
    print(f"  #{n:<4} {spec['title'][:56]}")
    if spec.get("parent"):
        sh("gh", "issue", "edit", str(n), "--parent", str(spec["parent"]))
    fields = spec.get("fields", {})
    set_fields(n, [f"{k}={v}" for k, v in fields.items()], num, quiet=True)
    if spec.get("close"):
        sh("gh", "issue", "close", str(n), "--reason", "completed")
    return n


def cmd_new(a):
    create_issue({
        "title": a.title, "body": a.body, "body_file": a.body_file,
        "labels": a.label or [], "type": a.type, "milestone": a.milestone, "parent": a.parent,
        "close": a.close,
        "fields": dict(p.split("=", 1) for p in a.pairs),
    }, a.project)


def resolve_parent(spec, made):
    """"parent_ref": i points at the i-th spec of the same batch (must come earlier)."""
    if "parent_ref" in spec:
        i = spec["parent_ref"]
        if not (isinstance(i, int) and 0 <= i < len(made)):
            sys.exit(f"! {spec['title']!r}: parent_ref {i!r} must be the index of an earlier spec")
        spec = {**spec, "parent": made[i]}
    return spec


def cmd_batch(a):
    """JSON array of create_issue specs. Milestones auto-created."""
    specs = json.load(open(a.file))
    made = []
    for s in specs:
        made.append(create_issue(resolve_parent(s, made), a.project))
    print(f"  {len(specs)} created")


def linked_projects():
    owner, name = repo()
    q = (f'{{repository(owner:"{owner}",name:"{name}")'
         f'{{projectsV2(first:20){{nodes{{number title}}}}}}}}')
    return gql(q)["repository"]["projectsV2"]["nodes"]


def cmd_projects(a):
    """What ghp.py autodetects from. One row => that's the project it uses."""
    rows = linked_projects()
    if not rows:
        print("  (no project linked to this repo)")
    for p in rows:
        print(f"  {p['number']}  {p['title']}")


def cmd_link(a):
    """Link a project to this repo so future runs autodetect it.

    This is the durable answer to "which project" — the link lives on GitHub,
    not in local config, so every later session and machine sees the same
    single linked project and stops asking.
    """
    owner, name = repo()
    sh("gh", "project", "link", str(a.number), "--owner", owner,
       "--repo", f"{owner}/{name}")
    print(f"  linked project {a.number} to {owner}/{name}")


def cmd_milestone(a):
    n = ensure_milestone(a.title, a.description)
    print(f"  milestone {a.title} -> #{n}")


def node_id(issue):
    owner, name = repo()
    return gql(f'{{repository(owner:"{owner}",name:"{name}")'
               f'{{issue(number:{issue}){{id}}}}}}')["repository"]["issue"]["id"]


def cmd_block(a):
    """Native GitHub issue dependencies — distinct from sub-issues.

    Sub-issue = composition (a phase belongs to an epic).
    blockedBy  = sequencing (this can't start until that lands).
    Do not conflate them; a blocker is usually in a *different* epic.
    """
    for by in a.by:
        gql(f'mutation{{addBlockedBy(input:{{issueId:"{node_id(a.issue)}",'
            f'blockingIssueId:"{node_id(by)}"}}){{issue{{number}}}}}}')
        print(f"  #{a.issue} blocked by #{by}")


# Prose that claims a blocking relationship. Kept deliberately narrow: these
# three shapes are what actually went stale in practice. Broader patterns flag
# every issue and the output stops being read.
_STALE = re.compile(r"^\s*#{1,6}\s+.*\bblock", re.I)
_STALE_REF = re.compile(r"\bblocked\s+by\b|#\s*expect\s*:", re.I)


def deps_of(issue, direction):
    """[(number, state, title)] via the REST dependencies endpoints.

    These are invisible to `gh issue list`, `gh issue view --json`, and
    `project item-list` — none of which error or hint that the dimension
    exists. That silence is why this command exists.
    """
    owner, name = repo()
    raw = sh("gh", "api",
             f"repos/{owner}/{name}/issues/{issue}/dependencies/{direction}")
    return [(i["number"], i["state"], i["title"]) for i in json.loads(raw)]


def cmd_deps(a):
    """Both directions, plus stale-prose candidates on open dependents.

    Closing an issue does NOT clear the relationship — the link persists with
    the blocker now `closed`. So report state, never mere presence: anything
    counting entries would call a freed issue blocked forever.

    What GitHub will not do is update *prose*. A dependent whose body opens
    with "## Blocked" and carries a `# expect: 0` check keeps saying so after
    its blocker lands. `stale?` lines are candidates for a human to judge —
    the check is not run here, and issue-body strings are never executed.
    """
    for direction in ("blocked_by", "blocking"):
        rows = deps_of(a.issue, direction)
        print(f"  {direction.replace('_', ' ')}:")
        if not rows:
            print("    (none)")
            continue
        for num, state, title in rows:
            print(f"    #{num} {state:<6} {title}")
            if direction == "blocking" and state == "open":
                for lineno, text in stale_lines(num):
                    print(f"      stale?  {lineno}: {text}")


def stale_lines(issue):
    body = json.loads(sh("gh", "issue", "view", str(issue), "--json", "body"))
    out = []
    for i, line in enumerate(body["body"].splitlines(), 1):
        if _STALE.search(line) or _STALE_REF.search(line):
            out.append((i, line.strip()[:90]))
    return out


def cmd_selftest(a):
    """The stale-prose patterns, checked against text that must and must not match.

    A detector that flags everything and one that flags nothing both look like
    "it ran". This names the input that makes it fail.
    """
    hit = lambda ls: [l for l in ls if _STALE.search(l) or _STALE_REF.search(l)]
    must = ["## Blocked", "Blocked by #36 until the API lands.", "x  # expect: 0"]
    must_not = ["## Unblocked", "Some normal prose about chains.", "## Shape"]
    assert hit(must) == must, f"missed: {set(must) - set(hit(must))}"
    assert hit(must_not) == [], f"false positive: {hit(must_not)}"
    t = datetime.date.today()
    it = lambda d: {"title": f"w{d}", "duration": 7, "startDate": (t + datetime.timedelta(days=d)).isoformat()}
    assert current_iteration([it(-14), it(-3), it(4)]) == "w-3", "current iteration"
    assert current_iteration([it(1)]) is None, "no iteration today"
    f = {"Start date": {"type": "DATE"}, "Iteration": {"type": "ITERATION", "current": "w-3"}}
    lk = {k.lower(): k for k in f}
    assert resolve_parent({"title": "x", "parent_ref": 0}, [7])["parent"] == 7, "parent_ref"
    try:
        resolve_parent({"title": "x", "parent_ref": 1}, [7])
        raise AssertionError("forward ref accepted")
    except SystemExit:
        pass
    assert autostart(["Status=Todo"], f, lk, None) == [], "only In progress triggers"
    assert autostart(["Status=In progress", "start date=2020-01-01", "Iteration=x"], f, lk, None) == [], "explicit wins"
    print("  stale-prose patterns ok")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", type=int, default=None,
                   help="project number; default is the repo's linked project")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("fields").set_defaults(fn=cmd_fields)

    l = sub.add_parser("list")
    l.add_argument("--columns", default="Status,Milestone,Iteration,Priority,Team")
    l.set_defaults(fn=cmd_list)

    s = sub.add_parser("set")
    s.add_argument("issue", type=int)
    s.add_argument("pairs", nargs="*")
    s.add_argument("--title")
    s.add_argument("--milestone")
    s.add_argument("--parent", type=int)
    s.add_argument("--label", action="append")
    s.add_argument("--type", help="Issue Type by name (Bug, Task, Feature, Epic)")
    s.set_defaults(fn=cmd_set)

    n = sub.add_parser("new")
    n.add_argument("title")
    n.add_argument("pairs", nargs="*")
    n.add_argument("--body")
    n.add_argument("--body-file")
    n.add_argument("--label", action="append")
    n.add_argument("--type", help="Issue Type by name (Bug, Task, Feature, Epic)")
    n.add_argument("--milestone")
    n.add_argument("--parent", type=int)
    n.add_argument("--close", action="store_true")
    n.set_defaults(fn=cmd_new)

    b = sub.add_parser("batch")
    b.add_argument("file", help="JSON array of issue specs")
    b.set_defaults(fn=cmd_batch)

    sub.add_parser("projects").set_defaults(fn=cmd_projects)

    lk = sub.add_parser("link")
    lk.add_argument("number", type=int)
    lk.set_defaults(fn=cmd_link)

    bl = sub.add_parser("block")
    bl.add_argument("issue", type=int)
    bl.add_argument("--by", type=int, action="append", required=True)
    bl.set_defaults(fn=cmd_block)

    d = sub.add_parser("deps")
    d.add_argument("issue", type=int)
    d.set_defaults(fn=cmd_deps)

    sub.add_parser("selftest").set_defaults(fn=cmd_selftest)

    m = sub.add_parser("milestone")
    m.add_argument("title")
    m.add_argument("--description")
    m.set_defaults(fn=cmd_milestone)

    a = p.parse_args()
    # deps/block/milestone/selftest touch issues or REST only — no board lookup.
    if a.cmd in ("fields", "list", "set", "new", "batch"):
        a.project = resolve_project(a.project)
    a.fn(a)


if __name__ == "__main__":
    main()
