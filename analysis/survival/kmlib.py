# -*- coding: utf-8 -*-
"""Exact Kaplan-Meier recovery from vector PDF figures.

The method is the one used for CLL10 and it is deliberately not pixel
digitisation. Where a publisher stores a survival panel as vector art the step
function IS a list of line segments, so the curve can be recovered to the
precision the typesetter wrote it with. The only judgement calls are which
stroking colour belongs to which arm and where the axes sit, and both are
checked against the panel's own printed labels before any number is used.

Two artifacts have to be removed, and the order matters.

The first is the legend swatch. Several journals draw the legend's coloured line
sample INSIDE the plot box, in the arm colour, so it is indistinguishable from
curve by colour and position alone. On CLL10 the swatch sat near 48 months and
merely inflated the area; on ELEVATE-RR it sits near 2 months, where a naive
monotonicity filter latches onto it and discards the entire real curve after it.
A swatch is isolated: a step function's treads are joined to their neighbours by
vertical risers, and a swatch is joined to nothing. So treads are kept only if
they belong to the largest connected component of the arm's own line work, which
removes swatches without any appeal to segment width.

The second is residual non-monotonicity, since a survival curve cannot rise.
That filter runs second, on the curve that survives the connectivity test.
"""
import pdfplumber, collections
import numpy as np

# Where the trial reports live. They are under publisher copyright and are not
# distributed with this code, so the directory is configurable: set
# CLL_TRIAL_PDFS to the folder holding your own copies. The filenames expected
# are listed in trials.py, and README.md says which article each one is.
import os as _os
BASE = _os.environ.get("CLL_TRIAL_PDFS",
                       _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "trials"))
if not BASE.endswith(_os.sep): BASE += _os.sep
TOL = 1.6          # points; endpoint coincidence for the connectivity test


# --------------------------------------------------------------------------- #
# calibration
# --------------------------------------------------------------------------- #
def _numeric(t):
    t = t.replace("·", ".").replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


def calib_from_labels(page, box, xband=26.0, yband=34.0, want_x=None, want_y=None):
    """Affine maps for the panel bounded by `box` = (x0, x1, ylo, yhi).

    Coordinates are bottom-origin, matching page.lines. The axis labels are a
    better anchor than tick marks because several publishers set the axis as a
    filled rectangle, leaving no tick objects at all, and because the labels are
    the numbers a reader of the published figure would use. Fitting position
    against printed value by least squares also yields a residual, and a residual
    near zero is positive evidence both that the right words were picked up and
    that the axis is linear.
    """
    x0, x1, ylo, yhi = box
    H = page.height
    xs, ys = [], []
    for w in page.extract_words():
        v = _numeric(w["text"])
        if v is None:
            continue
        cx = (w["x0"] + w["x1"]) / 2.0
        cy = H - (w["top"] + w["bottom"]) / 2.0
        if ylo - xband < cy < ylo - 1.0 and x0 - 14 < cx < x1 + 14:
            if want_x is None or v in want_x:
                xs.append((v, cx))
        elif x0 - yband < w["x1"] < x0 - 0.5 and ylo - 4 < cy < yhi + 6:
            if want_y is None or v in want_y:
                ys.append((v, cy))

    def fit(pairs, axis):
        if len(pairs) < 3:
            raise ValueError("%s axis: only %d labels found" % (axis, len(pairs)))
        pairs = sorted(set(pairs))
        v = np.array([p[0] for p in pairs]); u = np.array([p[1] for p in pairs])
        a, b = np.polyfit(u, v, 1)
        res = float(np.max(np.abs(a * u + b - v)))
        return (lambda q: a * q + b), dict(n=len(pairs), residual=res,
                                           span=(float(v.min()), float(v.max())))

    t_of, xr = fit(xs, "x")
    s_of, yr = fit(ys, "y")
    return t_of, s_of, dict(x=xr, y=yr)


# --------------------------------------------------------------------------- #
# assembly
# --------------------------------------------------------------------------- #
def _components(segs):
    """Connected components of a set of segments, by endpoint coincidence."""
    n = len(segs)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i

    def union(i, j):
        a, b = find(i), find(j)
        if a != b:
            parent[b] = a

    ends = [((s["x0"], s["y0"]), (s["x1"], s["y1"])) for s in segs]
    for i in range(n):
        for j in range(i + 1, n):
            if any(abs(p[0] - q[0]) <= TOL and abs(p[1] - q[1]) <= TOL
                   for p in ends[i] for q in ends[j]):
                union(i, j)
    groups = collections.defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    return list(groups.values())


def _chain(treads, gap=2.0, eps=0.35, maxdrop=25.0):
    """The run of treads that covers the most time without rising.

    WHY NOT CONNECTED COMPONENTS. The previous version took the largest
    connected component of the arm's line work, on the reasoning that a legend
    swatch is joined to nothing while a step function's treads are joined by
    risers. That is sound for a curve drawn as one path and wrong for these
    figures: Lancet and JCO both emit a survival curve as many separate path
    objects whose endpoints do not meet within any sane tolerance, so the
    largest component is an arbitrary piece of the curve rather than the curve.
    It is what reduced CLL8's FCR arm to the stretch from 24 to 52 months.

    What distinguishes curve from swatch is neither connectivity nor width but
    the fact that a survival curve is a FUNCTION OF TIME: its treads tile the
    axis end to end and never rise. A swatch sits on top of that tiling at a
    time already covered, so it cannot join the chain without rising.

    The score is NEW time contributed, not the tread's own width. These figures
    draw treads that overlap their neighbours by a tenth of a month or so, at
    joins and under thick strokes, and scoring raw width pays twice for the
    overlap, which biases the chain toward whichever reading double-counts
    most. Forbidding overlap instead is worse: it cost GLOW's ibrutinib-
    venetoclax arm three quarters of its treads and left the tail five points
    adrift at 30 months. Scoring new time admits the overlapping tread and
    prices it correctly.
    """
    if not treads:
        return []
    T = sorted(treads)
    n = len(T)
    best = [0.0] * n
    prev = [-1] * n
    for i in range(n):
        ta, tb, s_i = T[i]
        best[i] = max(tb - ta, 0.0)
        for j in range(i):
            ta_j, tb_j, s_j = T[j]
            if tb_j > tb + 1e-9:
                continue
            if tb_j < ta - gap:
                continue
            if s_i > s_j + eps:
                continue
            # A cohort cannot lose a quarter of itself at one instant. Without
            # this the chain can step straight down onto the x-axis rule, which
            # in CLL14 is drawn in the same black at the same width as one of
            # the arms and spans the whole panel, so it scores better on time
            # covered than the curve does. The largest genuine single drop
            # anywhere in these seven figures is 11.5 points.
            if s_j - s_i > maxdrop:
                continue
            gain = max(tb - max(ta, tb_j), 0.0)
            cand = best[j] + gain
            if cand > best[i] + 1e-12:
                best[i] = cand
                prev[i] = j

    def startsat(i):
        k = i
        while prev[k] != -1:
            k = prev[k]
        return T[k]

    cands = sorted(range(n), key=lambda i: (startsat(i)[0] <= ORIGIN_T and
                                            startsat(i)[2] >= ORIGIN_S,
                                            best[i]), reverse=True)
    k = cands[0]
    chain = []
    while k != -1:
        chain.append(T[k]); k = prev[k]
    return list(reversed(chain))


def _sweep(chain):
    """Turn a chain of treads into a step function with a single time cursor.

    The cursor is what guarantees the result is a function: each tread is
    clipped to start no earlier than the previous one ended, and a tread that
    adds no new time is dropped. Without it a pair of treads that overlap by a
    tenth of a month emits points that run backwards, and every later
    calculation inherits the disorder silently, the area under the curve most
    of all, because an interval traversed backwards subtracts.
    """
    seq, lo, cursor = [], 1e9, -1e9
    for a, b, v in sorted(chain):
        a = max(a, cursor, 0.0); b = max(b, 0.0)
        if b <= a:
            continue
        lo = min(lo, v)
        seq.append((a, lo)); seq.append((b, lo))
        cursor = b
    return seq


def _curve(segs, t_of, s_of):
    """The arm's step function, as (t, percent), with swatches removed."""
    if not segs:
        return [], dict(kept=0, total=0, chain=0)
    treads = [L for L in segs if abs(L["y0"] - L["y1"]) < 0.6]
    trip = [(t_of(L["x0"]), t_of(L["x1"]), s_of(L["y0"])) for L in treads]
    trip = [(min(a, b), max(a, b), v) for a, b, v in trip]
    chain = _chain(trip)
    seq, lo = [], 1e9
    for a, b, v in chain:
        lo = min(lo, v)
        seq.append((a, lo)); seq.append((b, lo))
    return seq, dict(kept=len(chain), total=len(trip), chain=len(chain),
                     dropped=len(trip) - len(chain))


def panel(pdf_file, page_no, arms, box, seg_min=0.4, max_resid=0.6,
          want_x=None, want_y=None, calib=None):
    """Recover every arm of one panel.

    `arms` maps an arm label to its stroking colour tuple. Returns the step
    functions and a report that the caller is expected to check: the calibration
    residual on both axes, and for each arm how many treads were kept, how many
    connected components were found, and how many were discarded as detached
    (legend swatches).
    """
    path = pdf_file if pdf_file.startswith("/") else BASE + pdf_file
    pdf = pdfplumber.open(path)
    p = pdf.pages[page_no]
    x0, x1, ylo, yhi = box
    if calib is None:
        t_of, s_of, rep = calib_from_labels(p, box, want_x=want_x, want_y=want_y)
        for ax in ("x", "y"):
            if rep[ax]["residual"] > max_resid:
                raise ValueError("%s axis fit residual %.3f exceeds %.3f; the axis "
                                 "labels are probably misidentified"
                                 % (ax, rep[ax]["residual"], max_resid))
    else:
        t_of, s_of = calib; rep = dict(x=dict(n=0, residual=0.0, span=None),
                                       y=dict(n=0, residual=0.0, span=None))
    want = {tuple(v): k for k, v in arms.items()}
    raw = collections.defaultdict(list)
    for L in p.lines:
        c = L.get("stroking_color")
        if c is None:
            continue
        k = tuple(c) if isinstance(c, (list, tuple)) else (c,)
        if k not in want:
            continue
        if not (x0 - 3 < L["x0"] and L["x1"] < x1 + 3):
            continue
        if not (ylo - 3 < L["y0"] and L["y1"] < yhi + 3):
            continue
        if max(L["x1"] - L["x0"], L["y1"] - L["y0"]) < seg_min:
            continue
        raw[want[k]].append(L)
    out, detail = {}, {}
    for arm, segs in raw.items():
        out[arm], detail[arm] = _curve(segs, t_of, s_of)
    pdf.close()
    rep["arms"] = detail
    return out, rep


# --------------------------------------------------------------------------- #
# summaries
# --------------------------------------------------------------------------- #
def at(seq, T):
    v = 100.0
    for t, u in seq:
        if t <= T:
            v = u
    return v


def median(seq):
    for t, v in seq:
        if v <= 50.0:
            return t
    return None


ORIGIN_T = 1.5      # months; a curve must begin this close to time zero
ORIGIN_S = 97.0     # percent; and this close to full survival


def rmst(seq, horizon, require_origin=True):
    """Area under the step function out to `horizon`, in the x-axis unit.

    This is the restricted mean survival time: the average time free of the
    event over a fixed window. It is defined whether or not a median is
    reached, which is why it can put trials with and without a reached median
    on one scale.

    THE GUARD IS THE POINT. An earlier version integrated from the first
    recovered point rather than from zero. On a curve that was recovered whole
    that is harmless, because the first point IS zero. On a curve where the
    extraction had picked up only a tail fragment it silently returned the area
    of the fragment, which looks like a small but plausible number rather than
    like a failure: CLL8's FCR arm read 21.6 months when its own recovered
    median forces the true value above 38. Prepending (0, 100) would have been
    worse still, since it would have made the fragment integrate to something
    entirely credible. So the fragment has to be refused, not patched, and the
    refusal belongs here where the number is manufactured rather than in the
    caller that happens to print it.
    """
    if not seq:
        raise ValueError("no curve")
    if require_origin and (seq[0][0] > ORIGIN_T or seq[0][1] < ORIGIN_S):
        raise ValueError(
            "curve starts at t=%.2f with S=%.2f%%, not at the origin; this is a "
            "fragment, not a curve, and its area is not an RMST"
            % (seq[0][0], seq[0][1]))
    pts = [(max(t, 0.0), v) for t, v in seq if t <= horizon]
    if not pts:
        raise ValueError("no curve inside the horizon")
    if pts[0][0] > 0:
        pts = [(0.0, 100.0)] + pts
    a = 0.0
    for (t0, v0), (t1, _) in zip(pts, pts[1:]):
        a += v0 / 100.0 * (t1 - t0)
    a += pts[-1][1] / 100.0 * (horizon - pts[-1][0])
    return a


def audit(seq, horizon, expect, detail=None):
    """Every structural and published-value check one arm has to pass.

    Returns a list of failures, empty if the arm is fit to use. A median
    cross-check alone is not enough: CLL8's FC arm recovered a median of 32.4
    months against 32.8 published, which looks like a success, while the curve
    it came from began at 28.8 months and was missing everything before that.
    A median is reached once and says nothing about coverage. So coverage,
    monotonicity and the origin are checked separately.
    """
    f = []
    if not seq:
        return ["no curve recovered"]
    t0, s0 = seq[0]
    if t0 > ORIGIN_T:
        f.append("starts at t=%.2f mo, not at the origin (fragment)" % t0)
    if s0 < ORIGIN_S:
        f.append("starts at S=%.2f%%, not at full survival" % s0)
    tmax = max(t for t, _ in seq)
    if tmax < 0.85 * horizon:
        f.append("covers only %.1f of %.0f mo (%.0f%% of the horizon)"
                 % (tmax, horizon, 100.0 * tmax / horizon))
    vs = [v for _, v in seq]
    if any(b > a + 1e-9 for a, b in zip(vs, vs[1:])):
        f.append("not monotone in survival")
    tsq = [t for t, _ in seq]
    if any(b < a - 1e-9 for a, b in zip(tsq, tsq[1:])):
        f.append("not monotone in time")
    if min(vs) < -0.5 or max(vs) > 100.5:
        f.append("values outside 0-100%% (%.2f to %.2f)" % (min(vs), max(vs)))

    # The median is checked INSIDE the horizon, not over the whole extracted
    # curve. Several of these figures draw an x axis that runs well past the
    # follow-up the paper analysed: ALPINE's panel extends to 45 months against
    # a median follow-up of 29.6, and its ibrutinib curve does cross 50% out in
    # that thin tail. Comparing that crossing against the paper's "not reached"
    # would be comparing it against a claim the paper never made for that range.
    m = median([(t, v) for t, v in seq if t <= horizon])
    pm = expect.get("median")
    if pm is None and m is not None:
        f.append("median reached at %.1f mo but published as not reached" % m)
    elif pm is not None and m is None:
        f.append("median not reached but published as %.1f mo" % pm)
    elif pm is not None and abs(m - pm) > 2.5:
        f.append("median %.1f mo against %.1f published (delta %+.1f)"
                 % (m, pm, m - pm))

    if expect.get("at"):
        T, v = expect["at"]
        got = at(seq, T)
        if abs(got - v) > 4.0:
            f.append("S(%d mo) = %.1f%% against %.1f%% published (delta %+.1f)"
                     % (T, got, v, got - v))

    # the median forces a floor on the area: a curve above 50% until its median
    # contributes at least that much time on its own.
    if not f and m is not None:
        try:
            r = rmst(seq, horizon)
        except ValueError as e:
            f.append(str(e))
        else:
            if r < 0.5 * min(m, horizon) - 1e-6:
                f.append("RMST %.2f below the median-implied floor %.2f"
                         % (r, 0.5 * min(m, horizon)))
    if detail and detail.get("dropped", 0) > 6 * max(detail.get("chain", 1), 1):
        f.append("%d treads discarded against %d kept; the colour match is probably "
                 "picking up more than the curve" % (detail["dropped"], detail["chain"]))
    return f


# --------------------------------------------------------------------------- #
# polyline extraction: the method that actually fits these figures
# --------------------------------------------------------------------------- #
def panel_curves(pdf_file, page_no, arms, data_box, calib_box=None,
                 want_x=None, want_y=None, max_resid=0.6, min_pts=20):
    """Recover every arm of one panel from its polyline path.

    THIS SUPERSEDES `panel`. That function read `page.lines`, which holds only
    two-point paths, on the assumption that a step function is stored as a run
    of separate treads and risers. CLL10 happens to be stored that way. JCO and
    NEJM Evid are not: they emit each survival curve as ONE polyline path, which
    pdfplumber reports under `page.curves` with every vertex in `pts`, and what
    lands in `page.lines` is the censoring marks. That is why the earlier run
    returned 61 equal-width 0.838-month "treads" for ELEVATE-RR's acalabrutinib
    arm: those were the horizontal strokes of 61 censoring crosses, and the one
    wider stroke among them was the legend swatch. Reading the polyline instead
    gives the vertices the typesetter wrote, which is both exact and immune to
    the swatch, because the swatch is a different path object.

    `pts` are in top-origin coordinates and run from the end of follow-up back
    to time zero, so both are normalised here.
    """
    path = pdf_file if pdf_file.startswith("/") else BASE + pdf_file
    pdf = pdfplumber.open(path)
    p = pdf.pages[page_no]
    H = p.height
    x0, x1, ylo, yhi = data_box
    t_of, s_of, rep = calib_from_labels(p, calib_box or data_box,
                                        want_x=want_x, want_y=want_y)
    for ax in ("x", "y"):
        if rep[ax]["residual"] > max_resid:
            raise ValueError("%s axis fit residual %.3f exceeds %.3f"
                             % (ax, rep[ax]["residual"], max_resid))
    want = {tuple(v): k for k, v in arms.items()}
    out, detail = {}, {}
    for c in p.curves:
        col = c.get("stroking_color")
        if col is None:
            continue
        k = tuple(col) if isinstance(col, (list, tuple)) else (col,)
        if k not in want:
            continue
        pts = c.get("pts") or []
        if len(pts) < min_pts:
            continue
        if not (x0 - 3 <= c["x0"] and c["x1"] <= x1 + 3):
            continue
        if not (ylo - 3 <= c["y0"] and c["y1"] <= yhi + 3):
            continue
        arm = want[k]
        if arm in out and len(pts) <= detail[arm]["pts"]:
            continue
        ts = [(t_of(px), s_of(H - py)) for px, py in pts]
        ts.sort(key=lambda q: q[0])
        rises = sum(1 for (_, a), (_, b) in zip(ts, ts[1:]) if b > a + 0.35)
        seq, lo = [], 1e9
        for t, v in ts:
            lo = min(lo, v)
            seq.append((max(t, 0.0), lo))
        out[arm] = seq
        detail[arm] = dict(pts=len(pts), rises=rises, objects=1)
    pdf.close()
    rep["arms"] = detail
    return out, rep


def _spec(v):
    """Normalise an arm's appearance spec.

    A bare tuple means a stroking colour, which is how the first four trials
    identify their arms. Two of the seven do not work that way: CLL14 draws
    both arms black and separates them by tint and line width, and ALPINE draws
    every curve as a thin FILLED polygon with no stroke at all, so its arms are
    told apart by fill colour. Carrying a per-arm spec rather than a colour is
    what lets one reader serve all three conventions, and it is also what
    showed ALPINE to be recoverable: it had been recorded as a raster panel,
    which it is not.
    """
    if isinstance(v, dict):
        d = dict(v)
    else:
        d = dict(colour=tuple(v))
    d.setdefault("key", "stroking_color")
    d.setdefault("lw", None)
    d["colour"] = tuple(d["colour"])
    return d


def _matches(L, sp):
    c = L.get(sp["key"])
    if c is None:
        return False
    k = tuple(c) if isinstance(c, (list, tuple)) else (c,)
    if k != sp["colour"]:
        return False
    if sp["lw"] is not None:
        lw = L.get("linewidth")
        if lw is None or abs(lw - sp["lw"]) > 0.08:
            return False
    return True


def _treads_from_lines(p, sp, box, seg_min=0.4):
    x0, x1, ylo, yhi = box
    out = []
    for L in p.lines:
        if not _matches(L, sp):
            continue
        if not (x0 - 3 <= L["x0"] and L["x1"] <= x1 + 3):
            continue
        if not (ylo - 3 <= L["y0"] and L["y1"] <= yhi + 3):
            continue
        if abs(L["y0"] - L["y1"]) >= 0.6:
            continue
        if L["x1"] - L["x0"] < seg_min:
            continue
        out.append((L["x0"], L["x1"], L["y0"]))
    return out


def _treads_from_curves(p, sp, box, min_pts=4):
    """Horizontal runs between consecutive vertices of every matching path."""
    x0, x1, ylo, yhi = box
    H = p.height
    out = []
    for c in p.curves:
        if not _matches(c, sp):
            continue
        pts = c.get("pts") or []
        if len(pts) < min_pts:
            continue
        if not (x0 - 3 <= c["x0"] and c["x1"] <= x1 + 3):
            continue
        if not (ylo - 3 <= c["y0"] and c["y1"] <= yhi + 3):
            continue
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            if abs(ay - by) < 0.6 and abs(bx - ax) >= 0.2:
                out.append((min(ax, bx), max(ax, bx), H - ay))
    return out


def panel_any(pdf_file, page_no, arms, data_box, calib_box=None,
              want_x=None, want_y=None, max_resid=0.6, gap=2.0,
              xband=26.0, yband=34.0):
    """Recover every arm of one panel, whichever way the figure stores it.

    The three journals in the calibration set store a survival curve three
    different ways: CLL10 as separate treads and risers in `page.lines`,
    ELEVATE-RR as one polyline per arm in `page.curves` with the censoring
    crosses in `page.lines`, and CLL8's main panel as a few dozen polyline
    fragments. Writing a reader per journal invites exactly the kind of
    per-trial error this whole exercise is meant to remove, so both stores are
    pooled into one tread list and the curve is then chosen as the chain that
    tiles the time axis. Pooling is safe only because of that chain: a legend
    swatch pooled in with the curve is a tread at a time the chain has already
    covered, so it cannot join without rising or breaking contiguity.
    """
    path = pdf_file if pdf_file.startswith("/") else BASE + pdf_file
    pdf = pdfplumber.open(path)
    p = pdf.pages[page_no]
    t_of, s_of, rep = calib_from_labels(p, calib_box or data_box,
                                        xband=xband, yband=yband,
                                        want_x=want_x, want_y=want_y)
    for ax in ("x", "y"):
        if rep[ax]["residual"] > max_resid:
            raise ValueError("%s axis fit residual %.3f exceeds %.3f; the label "
                             "band is probably catching the numbers-at-risk rows"
                             % (ax, rep[ax]["residual"], max_resid))
    out, detail = {}, {}
    for arm, colour in arms.items():
        sp = _spec(colour)
        a = _treads_from_lines(p, sp, data_box)
        b = _treads_from_curves(p, sp, data_box)
        trip = [(t_of(u), t_of(v), s_of(w)) for u, v, w in a + b]
        trip = [(min(x, y), max(x, y), s) for x, y, s in trip]
        chain = _chain(trip, gap=gap)
        seq = _sweep(chain)
        out[arm] = seq
        detail[arm] = dict(lines=len(a), curves=len(b), total=len(trip),
                           chain=len(chain), dropped=len(trip) - len(chain))
    pdf.close()
    rep["arms"] = detail
    return out, rep
