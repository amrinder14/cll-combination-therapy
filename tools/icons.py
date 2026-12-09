#!/usr/bin/env python3
"""Generate the app's icon set.

There are two marks per design, not one, and that is the point of this file.

  DETAIL   the full artwork, used at 180 px and above, where there is room for
           a nucleus, a mitochondrion, a badge or a line of type. It lives in
           index.html as ICON_SVG and is read from there, so this script cannot
           quietly redraw it.

  COMPACT  a simplified mark for the favicon and the 32 px fallback. At the
           16 px a browser tab actually uses, the detailed cell reduced to a
           beige blob with unreadable specks and the mono design lost both its
           "Q+FP" and its "CLL". Being vector does not help: the problem is that
           the artwork has more parts than the tile has pixels. The compact mark
           keeps each design's silhouette and palette and drops everything that
           cannot survive, which is the ordinary way an icon set is built.

Usage:
    python3 tools/icons.py                 compact SVGs, 16/32/48 PNGs, favicon.ico
    python3 tools/icons.py --all           also re-render the 180/192/512 PNGs
                                           from the detail artwork in index.html
    python3 tools/icons.py --emit-js       print the ICON_SVG_SMALL literal for
                                           index.html
"""
import asyncio, base64, io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "index.html")
ICONS = os.path.join(ROOT, "icons")

# ---------------------------------------------------------------- palettes
# Taken from the detail artwork so the two marks are recognisably the same
# design. Where a colour had to move it is because the original could not hold
# its own at 16 px: pale fills on pale grounds disappear, and hairlines vanish.
P = {
 "cell":  {"light": dict(bg="#f7f1df", face="#fbf8ee", ring="#ab8a4c", nuc="#54789f", nucr="#2f4a68"),
           "dark":  dict(bg="#141b22", face="#22303b", ring="#d0b57a", nuc="#7fa8d4", nucr="#c9ddf2")},
 "lymph": {"light": dict(bg="#eef4ff", body="#6b4f96", badge="#a5620f", edge="#ffffff", ink="#ffffff"),
           "dark":  dict(bg="#121826", body="#9578c9", badge="#e8a33f", edge="#121826", ink="#2a1a05")},
 "mono":  {"light": dict(bg="#ffffff", ring="#2f63b0", q="#a5620f", f="#8a1f2e"),
           "dark":  dict(bg="#0f1620", ring="#86b4ff", q="#e8a33f", f="#e2707f")},
 "wheel": {"light": dict(bg="#fff7ed", spoke="#a12d3b", node="#e05a2b", hub="#fde68a", hubr="#8a1f2e"),
           "dark":  dict(bg="#190f0b", spoke="#e0606e", node="#f07a4a", hub="#fde68a", hubr="#7a1d0e")},
}

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
        '<rect width="1000" height="1000" rx="200" fill="%s"/>')
FONT = 'font-family="Inter,Helvetica,Arial,sans-serif"'


def compact(design, mode):
    c = P[design][mode]
    s = HEAD % c["bg"]
    if design == "cell":
        # membrane and nucleus only; the stroke is thickened from 56 to 92 so
        # the ring still reads as a ring at 16 px
        s += ('<ellipse cx="500" cy="500" rx="372" ry="306" fill="%(face)s" '
              'stroke="%(ring)s" stroke-width="92"/>'
              '<circle cx="548" cy="546" r="176" fill="%(nuc)s" stroke="%(nucr)s" '
              'stroke-width="26"/>') % c
    elif design == "lymph":
        s += ('<circle cx="438" cy="548" r="338" fill="%(body)s"/>'
              '<circle cx="744" cy="252" r="186" fill="%(badge)s" stroke="%(edge)s" '
              'stroke-width="44"/>'
              '<text x="744" y="318" text-anchor="middle" %(font)s font-weight="800" '
              'font-size="208" fill="%(ink)s">Q</text>') % dict(c, font=FONT)
    elif design == "mono":
        # "Q+FP" over "CLL" is six glyphs; at 16 px that is under three pixels
        # each. The monogram keeps the two that carry the name.
        s += ('<circle cx="500" cy="500" r="414" fill="none" stroke="%(ring)s" '
              'stroke-width="62"/>'
              '<text x="500" y="648" text-anchor="middle" %(font)s font-weight="800" '
              'font-size="470" letter-spacing="-14">'
              '<tspan fill="%(q)s">Q</tspan><tspan fill="%(f)s">F</tspan></text>') % dict(c, font=FONT)
    elif design == "wheel":
        # the heptameric apoptosome: seven spokes and caspase-9 at the hub. The
        # "C9" lettering and the dashed ring are dropped, both illegible at 16 px.
        import math
        s += '<g stroke="%(spoke)s" stroke-width="96" stroke-linecap="round">' % c
        pts = []
        for i in range(7):
            a = -math.pi / 2 + i * 2 * math.pi / 7
            x1, y1 = 500 + 150 * math.cos(a), 500 + 150 * math.sin(a)
            x2, y2 = 500 + 322 * math.cos(a), 500 + 322 * math.sin(a)
            pts.append((500 + 338 * math.cos(a), 500 + 338 * math.sin(a)))
            s += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x1, y1, x2, y2)
        s += '</g><g fill="%(node)s">' % c
        for x, y in pts:
            s += '<circle cx="%.1f" cy="%.1f" r="92"/>' % (x, y)
        s += ('</g><circle cx="500" cy="500" r="138" fill="%(hub)s" stroke="%(hubr)s" '
              'stroke-width="30"/>') % c
    return s + "</svg>"


# ------------------------------------------------------------ detail source
def detail_marks():
    """The full artwork, read from index.html rather than redrawn here."""
    s = open(APP, encoding="utf8").read()
    i = s.index("const ICON_SVG = ") + len("const ICON_SVG = ")
    d, k = 0, i
    while k < len(s):
        if s[k] == "{": d += 1
        elif s[k] == "}":
            d -= 1
            if d == 0: break
        k += 1
    return json.loads(s[i:k + 1])


# --------------------------------------------------------------- rendering
async def render(jobs):
    """jobs: list of (svg_text, size, out_path). One browser for all of them."""
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for svg, size, out in jobs:
            p = await b.new_page(viewport={"width": size, "height": size},
                                 device_scale_factor=1)
            await p.set_content(
                "<style>html,body{margin:0;padding:0;background:transparent}"
                "img{width:%dpx;height:%dpx;display:block}</style>"
                '<img src="data:image/svg+xml,%s">' % (size, size, _q(svg)))
            await p.wait_for_timeout(140)
            await p.screenshot(path=out, omit_background=True)
            await p.close()
        await b.close()


def _q(s):
    from urllib.parse import quote
    return quote(s, safe="")


def main():
    os.makedirs(ICONS, exist_ok=True)
    designs, modes = list(P), ("light", "dark")
    jobs = []

    # compact marks: the SVG itself, plus the small raster fallbacks
    for d in designs:
        for m in modes:
            svg = compact(d, m)
            open(os.path.join(ICONS, "%s-%s-compact.svg" % (d, m)), "w").write(svg)
            for size in (16, 32, 48):
                jobs.append((svg, size, os.path.join(ICONS, "%s-%s-%d.png" % (d, m, size))))

    if "--all" in sys.argv:
        det = detail_marks()
        for d in designs:
            for m in modes:
                svg = det[d][m]
                for size in (180, 192, 512):
                    jobs.append((svg, size, os.path.join(ICONS, "%s-%s-%d.png" % (d, m, size))))

    asyncio.run(render(jobs))
    print("rendered %d png files" % len(jobs))

    # favicon.ico, multi-resolution. Written by hand rather than through
    # Pillow's ICO writer, which resizes from one source image: asked for three
    # sizes it produced a file holding only the 16 px entry. An .ico is a short
    # header followed by whole PNG files, so the three purpose-rendered PNGs are
    # packed as they are and each size stays crisp.
    # An .ico cannot follow the colour scheme; it uses the light mark and is only
    # reached by clients that ignore the <link> elements entirely.
    import struct
    pngs = [(sz, open(os.path.join(ICONS, "cell-light-%d.png" % sz), "rb").read())
            for sz in (16, 32, 48)]
    out = struct.pack("<HHH", 0, 1, len(pngs))
    offset = 6 + 16 * len(pngs)
    for sz, data in pngs:
        out += struct.pack("<BBBBHHII", sz, sz, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    for _, data in pngs:
        out += data
    open(os.path.join(ROOT, "favicon.ico"), "wb").write(out)
    print("wrote favicon.ico (%s)" % ", ".join(str(s) for s, _ in pngs))

    if "--emit-js" in sys.argv:
        blob = {d: {m: compact(d, m) for m in modes} for d in designs}
        print("\nconst ICON_SVG_SMALL = " + json.dumps(blob, separators=(",", ":")) + ";")


if __name__ == "__main__":
    main()
