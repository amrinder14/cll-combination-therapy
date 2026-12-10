#!/usr/bin/env python3
"""Turn captured frames plus script.json into the video, its caption track and
the player's three renditions.

The previous build was done by hand at the shell and left nothing behind, so
regenerating it meant reconstructing the ffmpeg invocations from the artefacts.
This script is the build, and it is the thing to run after capture.js.

    node capture.js && python3 build.py
"""
import glob, json, os, re, subprocess, sys

VID = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(VID, "out")
FRAMES = os.path.join(VID, "frames")
TITLE_HOLD, END_HOLD = 4.0, 5.0

script = json.load(open(os.path.join(VID, "script.json")))
man = json.load(open(os.path.join(VID, "frames.json")))
if len(man) != sum(len(c["steps"]) for c in script["chapters"]):
    sys.exit("frames.json and script.json disagree; re-run capture.js")


# ---- title and end cards ---------------------------------------------------
# Generated here rather than left as two loose PNGs nobody could rebuild. They
# are light because every body frame is a screenshot of the app in its light
# theme: the previous cards were near-black, so the video opened on a dark card,
# flashed to white four seconds in, and flashed back at the end.
#
# The mark is the app's own icon at half opacity, read from ICON_SVG in
# index.html so it cannot drift from the icon the app actually uses.
CARD_BG, CARD_INK, CARD_MUTED, CARD_ACCENT = "#f6f7f9", "#1f2933", "#5b6673", "#2f63b0"


def app_icon_svg(design="cell", mode="light"):
    import json
    src = open(os.path.join(os.path.dirname(VID), "ghpkg", "index.html"), encoding="utf8").read()
    i = src.index("const ICON_SVG = ") + len("const ICON_SVG = ")
    d, k = 0, i
    while k < len(src):
        if src[k] == "{": d += 1
        elif src[k] == "}":
            d -= 1
            if d == 0: break
        k += 1
    return json.loads(src[i:k + 1])[design][mode]


def card_html(icon_svg, lines, icon_px=360):
    rows = "".join(
        '<div style="font-size:%dpx;font-weight:%d;color:%s;letter-spacing:%s;'
        'margin-top:%dpx">%s</div>' % (sz, w, col, ls, top, txt)
        for txt, sz, w, col, ls, top in lines)
    return ("""<!doctype html><meta charset="utf-8">
<style>
 html,body{margin:0;height:100%%;background:%s}
 body{display:flex;flex-direction:column;align-items:center;justify-content:center;
      font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
      text-align:center}
 .mark{width:%dpx;height:%dpx;opacity:.5;margin-bottom:46px}
 .mark svg{width:100%%;height:100%%;display:block}
</style>
<div class="mark">%s</div>%s""" % (CARD_BG, icon_px, icon_px, icon_svg, rows))


async def _shoot(html, out, w, h):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        p = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        await p.set_content(html)
        await p.wait_for_timeout(350)
        await p.screenshot(path=out)
        await b.close()


def build_cards():
    import asyncio
    icon = app_icon_svg()
    W, H = script["width"], script["height"]
    title = card_html(icon, [
        (script["title"], 52, 700, CARD_INK, "-.4px", 0),
        (script["claim"], 34, 600, CARD_ACCENT, "0", 26),
        (script["gloss"], 27, 400, CARD_MUTED, "0", 12),
        (script["subtitle"], 21, 400, CARD_MUTED, ".2px", 30),
    ])
    end = card_html(icon, [
        ("The model, the agent parameters and this page", 33, 400, CARD_INK, "0", 0),
        ("are archived with a DOI.", 33, 400, CARD_INK, "0", 6),
        ("Rai AS and Byrn SR", 23, 600, CARD_MUTED, "0", 34),
        ("Department of Industrial and Molecular Pharmaceutics", 19, 400, CARD_MUTED, "0", 8),
        ("Purdue University", 19, 400, CARD_MUTED, "0", 4),
    ], icon_px=230)
    asyncio.run(_shoot(title, os.path.join(FRAMES, "title.png"), W, H))
    asyncio.run(_shoot(end, os.path.join(FRAMES, "end.png"), W, H))
    print("  cards          title.png, end.png (light, app mark at 50%)")


build_cards()

# ---- timeline -------------------------------------------------------------
concat, t = [], 0.0
concat.append((os.path.join(FRAMES, "title.png"), TITLE_HOLD))
t += TITLE_HOLD
i = 0
for ch in script["chapters"]:
    for st in ch["steps"]:
        rec = man[i]; i += 1
        hold = float(st["hold"])
        concat.append((rec["file"], hold))
        t += hold
concat.append((os.path.join(FRAMES, "end.png"), END_HOLD))
total = t + END_HOLD

with open(os.path.join(VID, "concat.txt"), "w") as f:
    for path, d in concat:
        f.write("file '%s'\nduration %.3f\n" % (path, d))
    f.write("file '%s'\n" % concat[-1][0])     # last frame repeated, as ffmpeg wants


def ts(s, comma=False):
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return "%02d:%02d:%06.3f" % (h, m, sec) if not comma else \
           "%02d:%02d:%06.3f" % (h, m, sec).replace(".", ",")


# Captions are built by subtitles.py, which owns the splitting and wrapping
# rules for all nineteen languages. Keeping a second, simpler splitter here
# meant the English track could be wrapped by different rules from every other
# track, so that copy has been removed rather than kept in step by hand.
subprocess.run([sys.executable, os.path.join(VID, "subtitles.py"), "--en"]
               + sorted(glob.glob(os.path.join(VID, "tr", "*.json"))), check=True)

# ---- render ---------------------------------------------------------------
os.makedirs(os.path.join(OUT, "media"), exist_ok=True)
os.makedirs(os.path.join(OUT, "downloads"), exist_ok=True)
for w, h, crf, name in ((1920, 1080, 25, "video-1080.mp4"),
                        (1280, 720, 26, "video-720.mp4"),
                        (854, 480, 28, "video-480.mp4")):
    dst = os.path.join(OUT, "media", name)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
           "-i", os.path.join(VID, "concat.txt"),
           "-vf", "scale=%d:%d:flags=lanczos,fps=%d" % (w, h, script["fps"]),
           "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]
    subprocess.run(cmd, check=True)
    print("  %-14s %6.1f MB" % (name, os.path.getsize(dst) / 1e6))

# the downloadable copy carries the English captions as a soft track, so a file
# saved out of the player is not a silent video with no way to read it
dl = os.path.join(OUT, "downloads", "CLL-Combination-Therapy_Video_Guide.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error",
                "-i", os.path.join(OUT, "media", "video-1080.mp4"),
                "-i", os.path.join(OUT, "subtitles", "en.srt"),
                "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
                dl], check=True)
print("  %-14s %6.1f MB" % ("download", os.path.getsize(dl) / 1e6))
print("\ntotal %d:%05.2f, %d frames" % (total // 60, total % 60, len(man)))

# ---- player ---------------------------------------------------------------
# Generated here rather than hand-edited, so the chapter marks cannot drift
# from the script and the language list cannot drift from the files on disk.
LANGS = [
    ("en", "English", False), ("ar", "\u0627\u0644\u0639\u0631\u0628\u064a\u0629", True),
    ("de", "Deutsch", True), ("es", "Espa\u00f1ol (Latinoam\u00e9rica)", True),
    ("es-ES", "Espa\u00f1ol (Espa\u00f1a)", True),
    ("fa", "\u0641\u0627\u0631\u0633\u06cc", True), ("fr", "Fran\u00e7ais", True),
    ("he", "\u05e2\u05d1\u05e8\u05d9\u05ea", True),
    ("hi", "\u0939\u093f\u0928\u094d\u0926\u0940", True), ("it", "Italiano", True),
    ("ja", "\u65e5\u672c\u8a9e", True), ("ko", "\ud55c\uad6d\uc5b4", True),
    ("nl", "Nederlands", True), ("pl", "Polski", True),
    ("pt-BR", "Portugu\u00eas (Brasil)", True), ("pt-PT", "Portugu\u00eas (Portugal)", True),
    ("ru", "\u0420\u0443\u0441\u0441\u043a\u0438\u0439", True),
    ("zh-Hans", "\u4e2d\u6587\uff08\u7b80\u4f53\uff09", True),
    ("zh-Hant", "\u4e2d\u6587\uff08\u7e41\u9ad4\uff09", True),
]

def mmss(x):
    return "%d:%02d" % (int(x // 60), int(x % 60))

chap_rows, t = [], TITLE_HOLD
for ch in script["chapters"]:
    chap_rows.append((t, ch["title"]))
    t += sum(float(st["hold"]) for st in ch["steps"])

tracks, missing = [], []
for code, label, mt in LANGS:
    if not os.path.exists(os.path.join(OUT, "subtitles", code + ".vtt")):
        missing.append(code); continue
    tracks.append('  <track kind="subtitles" src="subtitles/%s.vtt" srclang="%s" label="%s"%s>'
                  % (code, code, label + (" (machine)" if mt else ""),
                     " default" if code == "en" else ""))
if missing:
    print("  WARNING: no subtitle file for %s; the player will not offer %s"
          % (", ".join(missing), "them" if len(missing) > 1 else "it"))

size_mb = os.path.getsize(dl) / 1e6
html = open(os.path.join(VID, "player.tpl"), encoding="utf8").read()
html = (html.replace("{{TRACKS}}", "\n".join(tracks))
            .replace("{{CHAPTERS}}", "\n".join(
                '    <button data-t="%.1f"><b>%s</b> %s</button>' % (a, mmss(a), ttl)
                for a, ttl in chap_rows))
            .replace("{{SIZE}}", "%.0f MB" % size_mb)
            .replace("{{RUNTIME}}", "%d:%02d" % (total // 60, total % 60))
            .replace("{{NLANG}}", str(len(tracks))))
open(os.path.join(OUT, "Video_Guide.html"), "w", encoding="utf8").write(html)
print("  player         %d chapters, %d subtitle tracks" % (len(chap_rows), len(tracks)))
