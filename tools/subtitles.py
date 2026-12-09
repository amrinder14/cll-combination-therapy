#!/usr/bin/env python3
"""Build one .vtt and one .srt per language from whole captions.

Timings come from script.json, so every language shares the frame timeline
exactly. Splitting and line wrapping are done per language after translation,
because a caption that is one sentence in English may be two in German, and
because Japanese and Chinese carry no spaces to wrap on.

    python3 subtitles.py tr/<lang>.json ...     # each file: {"lang":..,"caps":[..]}
    python3 subtitles.py --en                   # English, straight from script.json
"""
import json, os, re, sys, unicodedata

VID = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(VID, "out", "subtitles")
TITLE_HOLD = 4.0
# Line length is measured in display units, not characters: an East Asian glyph
# occupies two. One rule then serves every language, instead of a per-language
# character budget that made Korean lines run twice as wide as Japanese ones.
WIDE = ("W", "F")
MAXLINE = 46        # display units per line
MAXLINES = 2        # lines per cue before the caption is split again
# A line must not begin with closing punctuation. Without this the Chinese
# tracks put a lone full stop on a line of its own.
NOSTART = "\u3002\uff0c\u3001\uff1b\uff1a\uff01\uff1f\uff09\u300d\u300f\u3011\uff3d.,;:!?)]}"
SENT = "\u3002\uff01\uff1f.!?:;\u061b\u061f\u06d4"


def dw(text):
    return sum(2 if unicodedata.east_asian_width(c) in WIDE else 1 for c in text)


def spaced(text):
    """Does this script separate words with spaces?"""
    return " " in text.strip()


def timings(script):
    t, out = TITLE_HOLD, []
    for ch in script["chapters"]:
        for st in ch["steps"]:
            out.append((round(t, 3), round(t + float(st["hold"]), 3)))
            t += float(st["hold"])
    return out


def _wide(ch):
    return unicodedata.east_asian_width(ch) in WIDE


def _breaks(text):
    """Indices at which a line may start.

    Latin text breaks at spaces; Chinese, Japanese and Korean break between
    characters. A caption can mix the two, as the Chinese tracks do wherever a
    drug name is written in Latin script, so both rules are applied together.
    An earlier version chose one rule per caption and left a 106-unit line in
    the Traditional Chinese track, because a run of Chinese between two spaces
    looked like a single unbreakable word.
    """
    ok = set()
    for i in range(1, len(text)):
        if text[i] in NOSTART or text[i] == " ":
            continue
        if text[i - 1] == " " or _wide(text[i - 1]) or _wide(text[i]):
            ok.add(i)
    return ok


def wrap(text, cjk=None):
    """Greedy wrap to MAXLINE display units, breaking only where allowed."""
    text = text.strip()
    if not text:
        return ""
    ok = _breaks(text)
    lines, start, last = [], 0, None
    i = start + 1
    while i <= len(text):
        seg = text[start:i]
        if dw(seg) > MAXLINE and last is not None:
            lines.append(text[start:last].strip())
            start, last = last, None
            i = start + 1
            continue
        if i in ok:
            last = i
        i += 1
    tail = text[start:].strip()
    if tail:
        lines.append(tail)
    return "\n".join(lines)


def nlines(text):
    return wrap(text).count("\n") + 1


# secondary boundaries, used when a caption holds no sentence end to cut at
CLAUSE = "\uff0c\u3001,\u061b\u2014"


def _cut(cap):
    """Split one caption in two, as near the middle as the text allows.

    Boundaries are tried in order of how natural the break reads: sentence
    ends, then clause marks, then any position the line wrapper would accept.
    The last of these is what guarantees the split always makes progress; an
    earlier version tried sentence ends and then word gaps, which left one
    Traditional Chinese caption uncuttable because its only spaces sat around
    a Latin drug name.
    """
    def best(cands):
        if not cands:
            return None
        half = dw(cap) / 2
        return min(cands, key=lambda i: abs(dw(cap[:i]) - half))

    for chars in (SENT, CLAUSE):
        cands = [i + 1 for i, c in enumerate(cap[:-1]) if c in chars]
        cands = [i for i in cands if cap[:i].strip() and cap[i:].strip()]
        i = best(cands)
        if i:
            return [cap[:i].strip(), cap[i:].strip()]
    i = best(sorted(_breaks(cap)))
    if i and cap[:i].strip() and cap[i:].strip():
        return [cap[:i].strip(), cap[i:].strip()]
    return [cap]


def split_caption(cap, cjk=None):
    """Break a caption until every cue wraps to at most MAXLINES lines."""
    chunks, guard = [cap], 0
    while guard < 6:
        guard += 1
        if all(nlines(c) <= MAXLINES for c in chunks):
            break
        out = []
        for c in chunks:
            out.extend(_cut(c) if nlines(c) > MAXLINES else [c])
        if out == chunks:
            break
        chunks = out
    return chunks


def ts(s):
    return "%02d:%02d:%06.3f" % (int(s // 3600), int(s % 3600 // 60), s % 60)


def build(lang, caps, times):
    if len(caps) != len(times):
        sys.exit("%s: %d captions for %d steps" % (lang, len(caps), len(times)))
    v, s, n = ["WEBVTT", ""], [], 0
    for (a, b), cap in zip(times, caps):
        chunks = split_caption(cap.strip())
        share = (b - a) / len(chunks)
        for k, c in enumerate(chunks):
            n += 1
            x, y = a + k * share, a + (k + 1) * share
            body = wrap(c)
            v += ["%s --> %s" % (ts(x), ts(y)), body, ""]
            s += [str(n), "%s --> %s" % (ts(x).replace(".", ","), ts(y).replace(".", ",")),
                  body, ""]
    os.makedirs(OUTDIR, exist_ok=True)
    open(os.path.join(OUTDIR, lang + ".vtt"), "w", encoding="utf8").write("\n".join(v))
    open(os.path.join(OUTDIR, lang + ".srt"), "w", encoding="utf8").write("\n".join(s))
    return n


script = json.load(open(os.path.join(VID, "script.json")))
times = timings(script)
if "--en" in sys.argv:
    caps = [st["cap"] for ch in script["chapters"] for st in ch["steps"]]
    print("en      %d captions -> %d cues" % (len(caps), build("en", caps, times)))
for path in [a for a in sys.argv[1:] if not a.startswith("--")]:
    d = json.load(open(path, encoding="utf8"))
    print("%-8s %d captions -> %d cues" % (d["lang"], len(d["caps"]),
                                           build(d["lang"], d["caps"], times)))
