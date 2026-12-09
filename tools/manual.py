#!/usr/bin/env python3
"""Build Instruction_Manual.pdf from the app as it stands.

The previous manual, version 11.9, was a PDF with no source in the package, so
nothing in it could be corrected without re-authoring the whole document. By the
time it was checked it described four files that no longer existed, promised a
narrated video that was never made, and documented 7 of the app's 13 tabs. This
script exists so that does not happen twice: the text lives in manual_content.py,
every screenshot is taken from the running app, and the PDF is a build product.

    python3 -m http.server 8790        # from the package root, in another shell
    python3 tools/manual.py            # capture, render, print

    python3 tools/manual.py --no-shots  # reuse the last captures, text only
"""
import asyncio, os, subprocess, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "tools", "manual_shots")
OUT = os.path.join(ROOT, "Instruction_Manual.pdf")
URL = os.environ.get("APP_URL", "http://localhost:8790/")

sys.path.insert(0, os.path.join(ROOT, "tools"))
from manual_content import VERSION, CONTENT, SHOT_PLAN            # noqa: E402


# --------------------------------------------------------------- captures
async def capture():
    from playwright.async_api import async_playwright
    os.makedirs(SHOTS, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for job in SHOT_PLAN:
            vp = job.get("viewport", {"width": 1440, "height": 1000})
            p = await b.new_page(viewport=vp, device_scale_factor=job.get("scale", 2),
                                 color_scheme=job.get("scheme", "light"),
                                 is_mobile=job.get("mobile", False), has_touch=True)
            # The one-off pinch hint covers the middle of the figure on a touch
            # screen, which is exactly the part the device figures are there to
            # show. Setting the flag the application itself uses suppresses it.
            await p.add_init_script("try{localStorage.setItem('cll-tip','1')}catch(e){}")
            await p.goto(URL, wait_until="networkidle")
            await p.wait_for_timeout(2600)
            for step in job.get("steps", []):
                kind = step[0]
                if kind == "tab":
                    await p.click('[data-tab="%s"]' % step[1])
                elif kind == "theme":
                    await p.evaluate(
                        "t => {const x=[...document.querySelectorAll('[data-theme-opt]')]"
                        ".find(e=>e.dataset.themeOpt===t); x && x.click();}", step[1])
                elif kind == "js":
                    await p.evaluate(step[1])
                elif kind == "wait":
                    await p.wait_for_timeout(step[1])
                await p.wait_for_timeout(900)
            await p.evaluate("() => window.scrollTo(0, 0)")
            await p.wait_for_timeout(300)
            kw = {"path": os.path.join(SHOTS, job["name"] + ".png")}
            if job.get("clip"):
                kw["clip"] = job["clip"]
            else:
                kw["full_page"] = job.get("full", False)
            await p.screenshot(**kw)
            await p.close()
            print("  %s" % job["name"])
        await b.close()


# ------------------------------------------------------------------ render
CSS = """
@page { size: A4; margin: 17mm 16mm 18mm 16mm; }
* { box-sizing: border-box; }
body { margin:0; font:10.5pt/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,
       Helvetica,Arial,sans-serif; color:#1f2933; }
h1 { font-size:21pt; line-height:1.2; margin:0 0 6pt; }
h2 { font-size:14pt; margin:0 0 7pt; padding-top:2pt; break-after:avoid; }
h3 { font-size:11.5pt; margin:14pt 0 5pt; break-after:avoid; }
p  { margin:0 0 8pt; }
ol, ul { margin:0 0 9pt; padding-left:17pt; }
li { margin:0 0 4pt; }
.part { break-before:page; border-top:2.5pt solid #2f63b0; padding-top:8pt; margin-bottom:12pt; }
.part .kicker { font-size:8.5pt; letter-spacing:.09em; text-transform:uppercase;
                color:#2f63b0; font-weight:700; margin-bottom:3pt; }
.sec { break-inside:avoid-page; margin-bottom:15pt; }
figure { margin:9pt 0 11pt; break-inside:avoid; }
figure img { width:100%; border:0.6pt solid #d7dce2; border-radius:3pt; display:block; }
figcaption { font-size:8.5pt; color:#5b6673; margin-top:4pt; }
table { width:100%; border-collapse:collapse; font-size:9.5pt; margin:0 0 10pt;
        break-inside:avoid; }
th { text-align:left; border-bottom:1pt solid #9aa6b2; padding:4pt 7pt 4pt 0;
     font-weight:600; vertical-align:bottom; }
td { border-bottom:0.5pt solid #e3e6ea; padding:4pt 7pt 4pt 0; vertical-align:top; }
code { font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace; font-size:9pt;
       background:#f1f3f6; padding:0.5pt 3pt; border-radius:2.5pt; }
.note { border-left:2.5pt solid #2f63b0; background:#f4f7fb; padding:7pt 10pt;
        margin:0 0 10pt; font-size:9.5pt; break-inside:avoid; }
.warn { border-left-color:#a5620f; background:#fdf7ef; }
figure.tall img { max-height:190mm; width:auto; margin:0 auto; display:block; }
.lede { font-size:11.5pt; color:#3d4854; margin-bottom:12pt; }
.cover { height:247mm; display:flex; flex-direction:column; justify-content:center;
         text-align:center; }
.cover .mark { width:112pt; margin:0 auto 20pt; opacity:.5; }
.cover h1 { font-size:26pt; }
.cover .sub { font-size:13pt; color:#3d4854; margin-top:8pt; }
.cover .ver { font-size:10pt; color:#5b6673; margin-top:26pt; }
.cover { break-after:page; }
.toc { break-after:page; }
.toc ol { list-style:none; padding:0; column-count:2; column-gap:20pt; font-size:9.5pt; }
.toc li { margin-bottom:2.5pt; }
.toc .pt { font-weight:700; color:#2f63b0; margin-top:7pt; break-after:avoid; }
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline(s):
    """Tiny markup: **bold**, `code`, and a bare |cell| split handled by tables."""
    import re
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


# A full-page capture at device scale 2 is around 2880 px wide and sometimes
# several thousand tall. The print column is 178 mm, so anything past about
# 1500 px is detail the page cannot show: embedding the raw files gave a 21 MB,
# 50-page PDF whose extra weight was invisible. Each figure is therefore
# downscaled, and a very tall one is cropped to the top of the tab, which is
# what the surrounding text is pointing at.
MAX_W, MAX_RATIO = 1500, 1.30

# The device captures are the evidence for the claim around them, which is that
# the whole figure stays on the screen in either orientation. Cropping one would
# cut away the very thing the text asserts, so these are scaled to fit the page
# whole instead, and the stylesheet caps their height rather than their width.
NOCROP = {"phone_portrait", "phone_landscape", "tablet_portrait", "tablet_landscape"}


def img_tag(name):
    src = os.path.join(SHOTS, name + ".png")
    if not os.path.exists(src):
        print("  WARNING: no screenshot %s; the figure will be missing" % name)
        return None
    from PIL import Image
    import base64, io
    im = Image.open(src).convert("RGB")
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    cropped = False
    if name not in NOCROP and im.height > im.width * MAX_RATIO:
        im = im.crop((0, 0, im.width, int(im.width * MAX_RATIO))); cropped = True
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
    b = base64.b64encode(buf.getvalue()).decode()
    return ('<img src="data:image/jpeg;base64,%s">' % b, cropped)


def build_html():
    icon = ""
    src = open(os.path.join(ROOT, "index.html"), encoding="utf8").read()
    import json
    i = src.index("const ICON_SVG = ") + len("const ICON_SVG = ")
    d, k = 0, i
    while k < len(src):
        if src[k] == "{": d += 1
        elif src[k] == "}":
            d -= 1
            if d == 0: break
        k += 1
    icon = json.loads(src[i:k + 1])["cell"]["light"]

    body, toc = [], []
    body.append('<div class="cover"><div class="mark">%s</div>'
                '<h1>Apoptotic Priming in Chronic Lymphocytic Leukemia</h1>'
                '<div class="sub">Instruction Manual</div>'
                '<div class="sub" style="font-size:11pt">Quercetin and fludarabine phosphate, '
                'and the interactive kinetic model</div>'
                '<div class="ver">Version %s</div></div>' % (icon, VERSION))

    n_part = 0
    for item in CONTENT:
        kind = item[0]
        if kind == "part":
            n_part += 1
            toc.append(('pt', item[1]))
            body.append('<div class="part"><div class="kicker">Part %d</div><h1>%s</h1>'
                        '<p class="lede">%s</p></div>' % (n_part, esc(item[1]), inline(item[2])))
        elif kind == "sec":
            toc.append(('sec', item[1]))
            body.append('<div class="sec"><h2>%s</h2>' % esc(item[1]))
            for blk in item[2]:
                body.append(render_block(blk))
            body.append('</div>')
    tochtml = ['<div class="toc"><h1>Contents</h1><ol>']
    for kind, label in toc:
        cls = ' class="pt"' if kind == 'pt' else ''
        tochtml.append('<li%s>%s</li>' % (cls, esc(label)))
    tochtml.append('</ol></div>')

    # The cover is the first page and the contents the second: the body list
    # already opens with the cover, so the table of contents is spliced in
    # after it rather than prepended, which put it ahead of the title.
    return ("<!doctype html><meta charset='utf-8'><title>Instruction Manual</title>"
            "<style>%s</style>%s%s%s"
            % (CSS, body[0], "".join(tochtml), "".join(body[1:])))


def render_block(b):
    t = b[0]
    if t == "p":
        return "<p>%s</p>" % inline(b[1])
    if t == "h":
        return "<h3>%s</h3>" % esc(b[1])
    if t == "ol" or t == "ul":
        tag = "ol" if t == "ol" else "ul"
        return "<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(x) for x in b[1]), tag)
    if t == "note":
        cls = "note warn" if len(b) > 2 and b[2] == "warn" else "note"
        return '<div class="%s">%s</div>' % (cls, inline(b[1]))
    if t == "table":
        head, rows = b[1], b[2]
        h = "".join("<th>%s</th>" % inline(x) for x in head)
        r = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in row)
                    for row in rows)
        return "<table><tr>%s</tr>%s</table>" % (h, r)
    if t == "chaptable":
        import manual_content as _mc
        rows = _mc._video_chapters()
        if not rows:
            return ""
        return render_block(["table", ["Time", "Chapter"], rows])
    if t == "fig":
        got = img_tag(b[1])
        if not got:
            return ""
        tag, cropped = got
        cls = ' class="tall"' if b[1] in NOCROP else ''
        cap = inline(b[2])
        if cropped:
            cap += " <em>Top of the tab; scroll in the application for the rest.</em>"
        return "<figure%s>%s<figcaption>%s</figcaption></figure>" % (cls, tag, cap)
    raise SystemExit("unknown block kind %r" % t)


async def to_pdf(html):
    from playwright.async_api import async_playwright
    tmp = os.path.join(ROOT, "tools", "_manual.html")
    open(tmp, "w", encoding="utf8").write(html)
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        p = await b.new_page()
        await p.goto("file://" + tmp, wait_until="networkidle")
        await p.wait_for_timeout(900)
        await p.pdf(path=OUT, format="A4", print_background=True,
                    display_header_footer=True,
                    header_template="<div></div>",
                    footer_template=(
                        "<div style='width:100%;font:7.5pt -apple-system,Helvetica,Arial,"
                        "sans-serif;color:#8a949f;padding:0 16mm;display:flex;"
                        "justify-content:space-between'>"
                        "<span>Apoptotic Priming in CLL &middot; Instruction Manual</span>"
                        "<span class='pageNumber'></span></div>"),
                    margin={"top": "17mm", "bottom": "18mm", "left": "16mm", "right": "16mm"})
        await b.close()
    os.remove(tmp)


def main():
    if "--no-shots" not in sys.argv:
        print("capturing screenshots from %s" % URL)
        asyncio.run(capture())
    elif not os.path.isdir(SHOTS):
        sys.exit("--no-shots given but %s does not exist" % SHOTS)
    html = build_html()
    asyncio.run(to_pdf(html))
    from pypdf import PdfReader
    n = len(PdfReader(OUT).pages)
    print("\n%s  %d pages, %.1f MB" % (os.path.relpath(OUT, ROOT), n,
                                       os.path.getsize(OUT) / 1e6))


if __name__ == "__main__":
    main()
