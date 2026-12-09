#!/usr/bin/env python3
"""Fingerprint the parts of the app the video depends on, and report drift.

The video is a set of screenshots of this page. If the page changes in certain
ways the video is stale and should be regenerated; if it changes in other ways
it is still accurate. This records the first kind and ignores the second, using
the definition agreed with the author:

SIGNIFICANT, the video is stale
  a tab added, removed or renamed
  the header or subtitle text changes
  a default the captions state changes, the priming interval above all
  a control the video demonstrates moves, is renamed, or disappears
  the agent list changes, in count or in names
  a number the captions quote changes

NOT SIGNIFICANT, the video stands
  colours, theming, fonts, spacing
  copy edits inside panels the video does not quote
  bug fixes that leave the layout alone
  new references or citations

WHAT THIS CANNOT SEE, stated plainly rather than left to be assumed. It reads
the HTML without running it, so the killed fractions and burdens the captions
quote (0.276, 611, 0.261, 0.460, 2061, 545) are not directly checkable: the app
computes them in the browser. The model parameters they derive from ARE in the
page, so the fingerprint hashes those instead. That is conservative: a change to
the parameters is flagged even when the quoted numbers happen not to move. It
also cannot tell that the prose inside a panel changed meaning.

Usage:
    python3 tools/video_fingerprint.py --write    record the current state
    python3 tools/video_fingerprint.py            compare, exit 1 on drift
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "index.html")
FP = os.path.join(ROOT, "video", "fingerprint.json")

# Controls the video demonstrates. Each one is anchored on the structural
# identity the app itself dispatches on, not on the words a reader sees, and
# that is deliberate. An earlier version of this list matched the rendered
# labels ("Per Treatment-Month", "KILLED FRACTION"). Those strings are never in
# the source: the buttons are lowercase in the markup and uppercased by CSS, and
# the two readouts are emitted by a kpi() call. Four of the six controls were
# therefore recorded as absent, and a check that has already decided a control
# is missing cannot notice it going missing. Anchoring on data-basis and on the
# value expression each readout displays also means a rename is caught by the
# label changing rather than by the phrase vanishing, which matters because
# "per treatment-month" appears three more times in surrounding prose and would
# have masked the button's disappearance on a plain substring search.
#
#   present   the control is there, and that is all the video needs
#   label     the control is there and the video points at it by name, so the
#             name is recorded and a change to it is significant
DEMONSTRATED = [
    ("routes priming interval", "present", r'id="rtint"'),
    ("exposure priming interval", "present", r'id="expint"'),
    ("crude incidence button", "label",
     r'<button[^>]*data-basis="crude"[^>]*>(.*?)</button>'),
    ("per treatment-month button", "label",
     r'<button[^>]*data-basis="pm"[^>]*>(.*?)</button>'),
    ("killed fraction readout", "label", r'kpi\(\s*"([^"]+)"\s*,\s*r\.killed'),
    ("dose-limiting burden readout", "label", r'kpi\(\s*"([^"]+)"\s*,\s*b\.B\b'),
]

# Numbers the captions say out loud. Recorded so a drift report can name what
# is at risk, even though the values themselves are computed at runtime.
QUOTED = ["0.276", "611", "0.261", "0.460", "2061", "545", "5.2"]


def mspec(src):
    m = re.search(r"MSPEC\s*=\s*", src)
    if not m:
        return None, []
    i = m.end()
    depth, j = 0, i
    while j < len(src):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    blob = src[i:j + 1]
    try:
        agents = sorted(json.loads(blob).get("agents", {}).keys())
    except Exception:
        agents = []
    return hashlib.sha256(blob.encode("utf8")).hexdigest()[:16], agents


def controls(src):
    """Resolve every demonstrated control. A value of None means the control
    could not be found at all."""
    out = {}
    for name, kind, pat in DEMONSTRATED:
        m = re.search(pat, src, re.S)
        if not m:
            out[name] = None
        elif kind == "label":
            out[name] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()
        else:
            out[name] = True
    return out


def collect():
    src = open(APP, encoding="utf8").read()
    tabs = re.findall(r'data-tab="([a-z0-9]{1,8})"[^>]*>([^<]{0,40})', src)
    h1 = re.search(r"<h1>(.*?)</h1>", src, re.S)
    sub = re.search(r'<div class="sub">(.*?)</div>', src, re.S)

    def clean(m):
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else None

    interval = re.search(r"rel:\s*\d+,\s*int:\s*(\d+)", src)
    sliders = re.findall(r'id="(rtint|expint)"[^>]*value="(\d+)"', src)
    h, agents = mspec(src)
    return {
        "tabs": [{"id": a, "label": re.sub(r"\s+", " ", b).strip()} for a, b in tabs],
        "h1": clean(h1),
        "subtitle": clean(sub),
        "interval_default": interval.group(1) if interval else None,
        "slider_defaults": dict(sliders),
        "controls": controls(src),
        "agents": agents,
        "mspec_sha256_16": h,
        "quoted_in_captions": QUOTED,
    }


def diff(old, new):
    out = []
    if old.get("tabs") != new.get("tabs"):
        a = {t["id"]: t["label"] for t in old.get("tabs", [])}
        b = {t["id"]: t["label"] for t in new.get("tabs", [])}
        for k in sorted(set(a) - set(b)):
            out.append("tab removed: %s (%s)" % (k, a[k]))
        for k in sorted(set(b) - set(a)):
            out.append("tab added: %s (%s)" % (k, b[k]))
        for k in sorted(set(a) & set(b)):
            if a[k] != b[k]:
                out.append("tab renamed: %s, %r -> %r" % (k, a[k], b[k]))
    for key, label in (("h1", "page heading"), ("subtitle", "page subtitle"),
                       ("interval_default", "priming interval default")):
        if old.get(key) != new.get(key):
            out.append("%s changed:\n       was %r\n       now %r"
                       % (label, old.get(key), new.get(key)))
    if old.get("slider_defaults") != new.get("slider_defaults"):
        out.append("slider defaults changed: %r -> %r"
                   % (old.get("slider_defaults"), new.get("slider_defaults")))
    oc, nc = old.get("controls") or {}, new.get("controls") or {}
    for name in sorted(set(oc) | set(nc)):
        was, now = oc.get(name), nc.get(name)
        if was is not None and now is None:
            out.append("control the video demonstrates is gone: %s" % name)
        elif was is None and now is not None:
            out.append("control the video demonstrates has reappeared: %s; the "
                       "recorded fingerprint could not see it, so re-record it"
                       % name)
        elif was != now:
            out.append("control the video demonstrates was renamed: %s, "
                       "%r -> %r" % (name, was, now))
    if old.get("agents") != new.get("agents"):
        a, b = set(old.get("agents") or []), set(new.get("agents") or [])
        if b - a:
            out.append("agents added: %s" % ", ".join(sorted(b - a)))
        if a - b:
            out.append("agents removed: %s" % ", ".join(sorted(a - b)))
    if old.get("mspec_sha256_16") != new.get("mspec_sha256_16"):
        out.append("model parameters changed, so the numbers the captions quote "
                   "(%s) may have moved; this check cannot evaluate them, it only "
                   "sees that their inputs changed"
                   % ", ".join(old.get("quoted_in_captions", [])))
    return out


def main():
    cur = collect()
    if "--write" in sys.argv:
        blind = [k for k, v in cur["controls"].items() if v is None]
        if blind and "--force" not in sys.argv:
            print("REFUSING TO RECORD. %d of %d control(s) the video demonstrates "
                  "could not be found in the app:\n" % (len(blind), len(DEMONSTRATED)))
            for k in blind:
                print("   - %s" % k)
            print("\nA fingerprint that cannot see a control cannot report it going")
            print("missing, so recording this one would produce a check that passes")
            print("while watching nothing. Fix the pattern in DEMONSTRATED, or pass")
            print("--force if the control was genuinely removed from the app.")
            return 2
        os.makedirs(os.path.dirname(FP), exist_ok=True)
        json.dump(cur, open(FP, "w"), indent=1)
        print("recorded %s" % os.path.relpath(FP, ROOT))
        return 0
    if not os.path.exists(FP):
        print("no fingerprint recorded; run with --write after generating the video")
        return 1
    problems = diff(json.load(open(FP)), cur)
    if not problems:
        print("The app still matches the video. Nothing significant changed.")
        return 0
    print("THE VIDEO LOOKS STALE. %d significant change(s):\n" % len(problems))
    for p in problems:
        print("   - %s" % p)
    print("\nNothing has been regenerated. Regenerating the video is a deliberate")
    print("step, and this check does not take it for you.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
