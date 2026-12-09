# Regenerating the video guide

The video is 48 screenshots of the live application, not a recording, so it is
rebuilt by driving the app rather than by re-editing a file. Serve the package
first, then:

```sh
python3 -m http.server 8790 &      # from the package root
node tools/capture.js              # drive the app, one frame per script step
python3 tools/build.py             # video, 19 caption tracks, player page
python3 tools/video_fingerprint.py --write
```

`capture.js` asserts every number a caption quotes against the number the app is
displaying at the moment that frame is taken, and exits non-zero if any of them
disagree. A caption that drifts from its own screenshot is the failure this
guards against, so do not pass over that exit code.

## The files

| file | what it is |
| --- | --- |
| `script.json` | the script: 11 chapters, 48 steps, each with an action, a hold and a caption |
| `capture.js` | drives the app and writes `frames/` plus `frames.json` |
| `build.py` | timeline, captions, three renditions, the download, and the player |
| `subtitles.py` | splits and wraps captions into `.vtt` and `.srt` for every language |
| `player.tpl` | the player page; chapters and the language list are filled in by `build.py` |
| `tr/*.json` | one file per language, 48 translated captions in script order |
| `video_fingerprint.py` | records what the video depends on, and reports drift |

## Changing a caption

Edit `script.json`, then recapture and rebuild. If the caption quotes a number,
`capture.js` will tell you whether the app agrees with it.

The eighteen non-English files in `tr/` are unreviewed machine translation and
are labelled as such in the player. When an English caption changes, the
corresponding entry in each `tr/*.json` is then stale; `subtitles.py` will not
notice, because it cannot read. Either update them or say plainly that they lag.

## The freshness check

`video_fingerprint.py` records the parts of the app the video actually shows:
the tabs and their labels, the heading and subtitle, the priming interval
default, the slider defaults, the controls the video demonstrates, the agent
list, and a hash of the model parameters. Colour, spacing and copy edits inside
panels the video does not quote are deliberately ignored.

It refuses to record a fingerprint when a demonstrated control cannot be found,
because a check that has already lost sight of a control cannot report it going
missing. If that refusal is correct, because the control really was removed,
pass `--force`.

`.github/workflows/video-freshness.yml` runs it on every push that touches the
app and fails the job when the video is stale, which is how the notification
reaches you. It never regenerates anything.

# Regenerating the icons

    python3 tools/icons.py            # compact marks, 16/32/48 PNGs, favicon.ico
    python3 tools/icons.py --all      # also re-render the 180/192/512 PNGs
    python3 tools/icons.py --emit-js  # print the ICON_SVG_SMALL literal

There are two marks per design and the distinction matters.

**Detail** is the full artwork: the cell with its nucleus and apoptosome, the
lymphocyte with its lettered badge, `Q+FP` over `CLL`, the apoptosome wheel with
caspase-9 at the hub. It is used at 180 px and above, lives in `index.html` as
`ICON_SVG`, and is read from there rather than redrawn, so this script cannot
quietly change it. `--all` re-renders its PNGs; the default run leaves them alone.

**Compact** is a simplified mark for the favicon and the 32 px fallback, defined
in this script and inlined into `index.html` as `ICON_SVG_SMALL`. At the 16 px a
browser tab actually uses, the detailed cell reduced to a beige blob with
unreadable specks and the mono design lost both its `Q+FP` and its `CLL`. Being
vector does not rescue it: the artwork simply has more parts than the tile has
pixels. Each compact mark keeps its design's silhouette and palette and drops
what cannot survive, which is how icon sets are ordinarily built.

After changing a mark, paste the `--emit-js` output over the `ICON_SVG_SMALL`
line in `index.html`, and add any new file to the `ASSETS` list in `sw.js` and
bump `CACHE` there so installed copies refresh.

`favicon.ico` is written by hand rather than through Pillow's ICO writer, which
resizes from a single source image and, asked for three sizes, produced a file
containing only the 16 px entry. The three purpose-rendered PNGs are packed as
they are, so each size stays crisp.
