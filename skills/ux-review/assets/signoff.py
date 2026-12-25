#!/usr/bin/env python3
"""Turn a sign-off manifest into asset uploads and one ArtifactData batch.

  signoff.py uploads <manifest.json>
      Print one local image path per line (every state spec/b375/b1280 that is
      a local path). Upload each to the artifact's asset store.
  signoff.py batch <manifest.json> <urls.json> [<versions.json>]
      Print the JSON `writes` array for ArtifactData action "batch".
      urls.json:     {"<local path>": "<url from the upload result>"}
      versions.json: {"<collection>/<doc_id>": <int version>}, e.g.
                     {"states/menu": 3, "meta/page": 2}. A doc listed there gets
                     op "update" with if_version; a doc not listed gets op "set".
  signoff.py title <manifest.json>
      Print the artifact/page name: "YYYY-MM-DD (#<ticket>): <feature> UX Sign-off".
  signoff.py page <manifest.json> <out.html>
      Write a copy of signoff.html whose <title> is that name. Publish the copy.
  signoff.py selftest

Manifest: {"meta": {feature, ticket, date?, spec, canvas, board?, pr?, preview?},
           "states": [{"id", "order"?, "name"?, "check"?, "asks"?, "spec"?,
                       "board"?, "b375"?, "b1280"?, "match"?, "diff"?}]}
match (true or false) is the reviewer's verdict on the build against its board; false needs diff, one line.
Re-pushing a side for docs that already exist needs versions.json: a `set` on
an existing doc is refused. Only fields present are written, so spec side and built side never overwrite
each other. A state value starting with /_blob/, http:// or https:// is passed through.
Owner-side fields (ok, note, at) are rejected. meta.spec is a text path.
meta.title is derived from feature, ticket and date (default: today) whenever feature is present.
"""
import datetime, json, os, re, subprocess, sys, tempfile

STATE_FIELDS = ["order", "name", "check", "asks", "spec", "board", "b375", "b1280", "match", "diff"]
IMAGES = ["spec", "b375", "b1280"]
OWNER = ["ok", "note", "at"]


def die(msg):
    sys.exit("signoff: " + msg)


def signoff_title(meta):
    """"2026-11-17 (#123): Guest Login UX Sign-off". Needs feature and a numeric ticket."""
    feature = str(meta.get("feature", "")).strip()
    ticket = str(meta.get("ticket", "")).lstrip("#").strip()
    if not feature or not ticket.isdigit():
        die("meta needs `feature` and a numeric `ticket` to name the sign-off")
    date = str(meta.get("date") or datetime.date.today().isoformat())
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        die("meta.date must be YYYY-MM-DD, got %r" % date)
    return "%s (#%s): %s UX Sign-off" % (date, ticket, feature)


def page_html(manifest, template):
    name = signoff_title(manifest.get("meta", {}))
    esc = name.replace("&", "&amp;").replace("<", "&lt;")
    out, n = re.subn(r"<title>.*?</title>", lambda m: "<title>%s</title>" % esc, template, count=1)
    if n != 1:
        die("signoff.html has no <title>")
    return out


def is_local(v):
    return isinstance(v, str) and v != "" and not v.startswith(("http://", "https://", "/_blob/"))


def uploads(manifest):
    out = []
    for s in manifest.get("states", []):
        for f in IMAGES:
            v = s.get(f)
            if is_local(v) and v not in out:
                out.append(v)
    return out


def build_writes(manifest, urls, versions):
    docs = []
    meta = manifest.get("meta")
    if meta:
        meta = dict(meta)
        if "feature" in meta:
            meta["title"] = signoff_title(meta)
        docs.append(("meta", "page", meta))
    for s in manifest.get("states", []):
        if "id" not in s:
            die("state without id: %r" % (s,))
        for f in OWNER:
            if f in s:
                die("state %s sets owner-side field %r" % (s["id"], f))
        if "match" in s and not isinstance(s["match"], bool):
            die("state %s: match must be true or false" % s["id"])
        if s.get("match") is False and not s.get("diff"):
            die("state %s: match false needs diff, one line saying what differs" % s["id"])
        data = {}
        for f in STATE_FIELDS:
            if f in s:
                v = s[f]
                if f in IMAGES and is_local(v):
                    if not (isinstance(urls.get(v), str) and urls[v]):
                        die("no uploaded URL for %s" % v)
                    v = urls[v]
                data[f] = v
        docs.append(("states", s["id"], data))
    writes = []
    for coll, doc_id, data in docs:
        key = "%s/%s" % (coll, doc_id)
        w = {"op": "update" if key in versions else "set", "collection": coll,
             "doc_id": doc_id, "data": data}
        if key in versions:
            w["if_version"] = versions[key]
        writes.append(w)
    return writes


def load(p):
    with open(p) as f:
        return json.load(f)


def main(argv):
    if argv[:1] == ["selftest"]:
        return selftest()
    if argv[:1] == ["uploads"] and len(argv) == 2:
        print("\n".join(uploads(load(argv[1]))))
    elif argv[:1] == ["batch"] and len(argv) in (3, 4):
        v = load(argv[3]) if len(argv) == 4 else {}
        print(json.dumps(build_writes(load(argv[1]), load(argv[2]), v), indent=2))
    elif argv[:1] == ["title"] and len(argv) == 2:
        print(signoff_title(load(argv[1]).get("meta", {})))
    elif argv[:1] == ["page"] and len(argv) == 3:
        tpl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "signoff.html")
        with open(tpl) as f, open(argv[2], "w") as o:
            o.write(page_html(load(argv[1]), f.read()))
    else:
        sys.exit(__doc__)


def selftest():
    spec = {"meta": {"feature": "Guest Login", "date": "2026-11-17", "ticket": 1, "spec": "docs/s.md", "canvas": "https://c"},
            "states": [{"id": "menu", "order": 1, "name": "Menu", "check": "c", "asks": "a",
                        "spec": "shots/menu.png"},
                       {"id": "board", "order": 2, "name": "B", "board": "A1", "spec": "http://x/y.png"}]}
    urls = {"shots/menu.png": "/_blob/abc"}
    w = build_writes(spec, urls, {})
    assert all(x["op"] == "set" for x in w), w
    by = {(x["collection"], x["doc_id"]): x for x in w}
    assert by[("states", "menu")]["data"]["spec"] == "/_blob/abc"
    assert by[("states", "board")]["data"]["spec"] == "http://x/y.png"  # pass-through
    assert by[("meta", "page")]["data"]["spec"] == "docs/s.md"  # meta spec is text
    assert uploads(spec) == ["shots/menu.png"]
    assert by[("meta", "page")]["data"]["title"] == "2026-11-17 (#1): Guest Login UX Sign-off"
    assert signoff_title({"feature": "X", "ticket": "#42", "date": "2026-01-02"}) == "2026-01-02 (#42): X UX Sign-off"
    html = page_html(spec, "<title>Design Sign-off</title><main>")
    assert html == "<title>2026-11-17 (#1): Guest Login UX Sign-off</title><main>", html
    for bad in ({"ticket": 1}, {"feature": "X"}, {"feature": "X", "ticket": "abc"},
                {"feature": "X", "ticket": 1, "date": "11/17/2026"}):
        try:
            signoff_title(bad)
            raise AssertionError("accepted %r" % bad)
        except SystemExit:
            pass

    built = {"states": [{"id": "menu", "b375": "a.png", "b1280": "/_blob/z"}]}
    u2 = {"a.png": "/_blob/a"}
    w = build_writes(built, u2, {"states/menu": 4})
    assert w == [{"op": "update", "collection": "states", "doc_id": "menu",
                  "data": {"b375": "/_blob/a", "b1280": "/_blob/z"}, "if_version": 4}], w
    w = build_writes(built, u2, {})
    assert w == [{"op": "set", "collection": "states", "doc_id": "menu",
                  "data": {"b375": "/_blob/a", "b1280": "/_blob/z"}}], w

    me = os.path.abspath(__file__)
    with tempfile.TemporaryDirectory() as d:
        def run(manifest, urls):
            m, u = os.path.join(d, "m.json"), os.path.join(d, "u.json")
            json.dump(manifest, open(m, "w")); json.dump(urls, open(u, "w"))
            return subprocess.run([sys.executable, me, "batch", m, u], capture_output=True, text=True)
        r = run({"states": [{"id": "x", "ok": True}]}, {})
        assert r.returncode == 1 and "signoff: state x sets owner-side field 'ok'" in r.stderr, r
        r = run({"states": [{"id": "x", "match": "yes"}]}, {})
        assert r.returncode == 1 and "match must be true or false" in r.stderr, r
        r = run({"states": [{"id": "x", "match": False}]}, {})
        assert r.returncode == 1 and "needs diff" in r.stderr, r
        r = run({"states": [{"id": "x", "match": False, "diff": "Button is grey."}]}, {})
        assert r.returncode == 0 and "Button is grey." in r.stdout, r
        r = run({"states": [{"id": "x", "spec": "missing.png"}]}, {})
        assert r.returncode == 1 and "missing.png" in r.stderr, r
        r = run({"states": [{"id": "x", "spec": "a.png"}]}, {"a.png": "https://cdn.example/a"})
        assert r.returncode == 0 and "https://cdn.example/a" in r.stdout, r
        r = run({"states": [{"id": "x", "spec": "a.png"}]}, {"a.png": ""})
        assert r.returncode == 1 and "a.png" in r.stderr, r
    print("selftest ok")


if __name__ == "__main__":
    main(sys.argv[1:])
