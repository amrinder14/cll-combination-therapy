# -*- coding: utf-8 -*-
"""Write the video's chapter marks into the MP4 files themselves.

The player reads chapters.json and shows a clickable list, but that list
exists only inside the player page. Anyone who downloads the file, or opens
it in VLC, QuickTime or IINA, or uploads it to a platform that reads chapter
atoms, sees none of it. This copies the marks into the container.

Nothing is re-encoded. The video and audio streams are copied through
untouched with -c copy, so this neither changes the picture nor costs the
time of a render; only the metadata atom is rewritten.

Usage:  python3 tools/embed_chapters.py            all media and the download
        python3 tools/embed_chapters.py --check    report what is embedded now
"""
import json, os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
VIDEO = os.path.join(PKG, "video")
TARGETS = ["media/video-1080.mp4", "media/video-720.mp4", "media/video-480.mp4",
           "downloads/CLL-Combination-Therapy_Video_Guide.mp4"]


def chapters():
    with open(os.path.join(VIDEO, "chapters.json"), encoding="utf8") as f:
        return json.load(f)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


# Global tags. ffmpeg's -map_metadata replaces the container's metadata
# wholesale, so these have to be written in the same pass as the chapters or
# the file comes back with no title at all. The title is what a media player
# shows in its window and its playlist, and what a video platform offers as the
# default when the file is uploaded.
TAGS = {
    "title": "CLL Combination Therapy: Video Guide",
    "artist": "Amrinder Singh Rai; Stephen Byrn",
    # The work's full title is kept here rather than lost: the title tag is
    # short so that a player's playlist and a platform's upload field read
    # cleanly, and this carries what the video is actually about.
    "album": "Apoptotic Priming in Chronic Lymphocytic Leukemia: quercetin and "
             "fludarabine phosphate",
    "comment": "Companion to https://amrinder14.github.io/cll-combination-therapy/ . "
               "Captions in nineteen languages; only the English track is "
               "author-written, the rest are unreviewed machine translation.",
}


def metadata_file(marks, total, path):
    """ffmetadata: global tags, then each chapter running to the next one's start."""
    def esc(v):
        return (v.replace("\\", "\\\\").replace("=", r"\=")
                 .replace(";", r"\;").replace("#", r"\#").replace("\n", " "))
    lines = [";FFMETADATA1"] + ["%s=%s" % (k, esc(v)) for k, v in TAGS.items()]
    for i, m in enumerate(marks):
        start = int(round(m["t"] * 1000))
        end = int(round((marks[i + 1]["t"] if i + 1 < len(marks) else total) * 1000))
        if end <= start:
            continue
        title = m["title"]
        if m["level"]:
            title = "   " + title        # keeps the hierarchy visible in flat lists
        title = title.replace("=", r"\=").replace(";", r"\;") \
                     .replace("#", r"\#").replace("\\", "\\\\").replace("\n", " ")
        lines += ["[CHAPTER]", "TIMEBASE=1/1000",
                  "START=%d" % start, "END=%d" % end, "title=%s" % title]
    with open(path, "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")


def embedded(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_chapters",
                          "-of", "json", path], capture_output=True, text=True).stdout
    try:
        return len(json.loads(out).get("chapters", []))
    except Exception:
        return 0


def main():
    check = "--check" in sys.argv
    marks = chapters()
    print("%d marks in chapters.json" % len(marks))
    for rel in TARGETS:
        path = os.path.join(VIDEO, rel)
        if not os.path.exists(path):
            print("  MISSING  %s" % rel)
            continue
        if check:
            print("  %-44s %d chapters embedded" % (rel, embedded(path)))
            continue
        total = duration(path)
        with tempfile.TemporaryDirectory() as td:
            meta = os.path.join(td, "chapters.txt")
            metadata_file(marks, total, meta)
            tmp = os.path.join(td, "out.mp4")
            r = subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", path, "-i", meta,
                 "-map_metadata", "1", "-map_chapters", "1",
                 "-c", "copy", "-movflags", "+faststart", tmp],
                capture_output=True, text=True)
            if r.returncode != 0 or not os.path.exists(tmp):
                print("  FAILED   %s: %s" % (rel, r.stderr.strip()[:140]))
                continue
            before, after = os.path.getsize(path), os.path.getsize(tmp)
            shutil.move(tmp, path)
        print("  %-44s %2d chapters, %.1f MB -> %.1f MB"
              % (rel, embedded(path), before / 1e6, after / 1e6))


if __name__ == "__main__":
    main()
