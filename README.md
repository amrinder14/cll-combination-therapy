# Apoptotic Priming in Chronic Lymphocytic Leukemia

An interactive kinetic model of quercetin and fludarabine phosphate in CLL,
delivered in anti-ROR1-targeted lipid nanoparticles. The page runs the model in
the browser rather than looking up stored results.

**Live:** https://amrinder14.github.io/cll-combination-therapy/

> The same address appears in `CITATION.cff`, in Appendix A of the review
> article and in the code availability section of the companion manuscript. If
> the repository is ever renamed, all four have to change together, and
> `set_app_url.py` beside the manuscript sources does that in one step.
>
> The two manuscripts still say the page will be available on publication,
> which remains true at submission and does not have to be revised now that
> the site is up.
>
## What it takes to run

**The application** is one HTML file with the model inside it. Any browser
released in the last several years opens it, from a double-click, with no
installation and no network connection. It recomputes on each change in a few
milliseconds. Installing it as an app needs iOS or iPadOS 16.4 or later, or
macOS Sonoma 14 or later for Safari; `Instruction_Manual.pdf` has the steps for
every platform.

**The analysis code** in `analysis/` needs Python 3.9 or newer with SciPy,
NumPy and pdfplumber, plus Matplotlib for the figure scripts. It was developed
on Python 3.13.18 with SciPy 1.18.1, NumPy 2.5.3, pdfplumber 0.11.10 and
Matplotlib 3.11.2. Hardware is not a constraint: the heaviest script holds under
100 MB and the whole directory runs in about twelve minutes on two cores at
2.1 GHz. No GPU, nothing parallel. `analysis/README.md` says what each script
produces and how long it takes, and explains where to put your own copies of the
trial reports, which are under publisher copyright and are not included here.

> Note that a private repository does not make a Pages site private: GitHub
> serves Pages publicly even from private repositories. `PUBLISHING.md`
> explains what follows from that.

## What this is

A companion to two manuscripts in preparation:

- Rai AS, Byrn SR. *Apoptosis resistance in chronic lymphocytic leukemia:
  signaling architecture, therapeutic landscape, and the case for
  MCL-1-directed priming combinations.*
- Rai AS, Byrn SR. *Drug sequence and combined organ toxicity in chronic
  lymphocytic leukemia: a kinetic model of apoptotic priming through MCL-1
  and BCL-2.*

The model is a two-buffer competitive sequestration system. B1 is MCL-1, B2 is
BCL-2 with BCL-XL, and S is the BH3-only activator pool. Free activator is
solved from 1:1 competitive binding against both buffers, hazard is a Hill
function of free activator, and killed fraction is 1 - exp(-∫hazard). Agents act
in exactly one of three ways: lower MCL-1, occupy BCL-2, or raise the activator.

The page agrees with the reference implementation to within 5.2e-6 of killed
fraction across 161 cases.

## A note on the word "sequential"

Earlier versions of this app and of the manuscripts described the combination as
sequential. The model does not support that as a *dosing schedule*: the optimal
administered interval is zero, and killed fraction falls monotonically as a lead
time is lengthened. This holds for executing-agent half-lives from fifteen
minutes to twenty-four hours, across a twenty-four-fold range of both pool
turnover times, over carrier release half-lives from four to seventy-two hours,
and under two different representations of how priming works.

The ordering that matters is inside the cell: the buffer must fall before the
activator rises, or the activator is absorbed. Co-administration is how that
overlap is maximised. The priming-interval control defaults to zero for this
reason; move it and watch the outcome fall.

## Layout

| path | what it is |
|---|---|
| `index.html` | the whole application, self-contained |
| `sw.js` | service worker: offline support and update behaviour |
| `settings.json` | site-wide defaults for this hosted copy (see below) |
| `manifest*.webmanifest`, `icons/` | installable-app metadata and icons |
| `favicon.ico` | 16, 32 and 48 px, for clients that ignore the icon links |
| `video/` | the video guide, its 19 caption tracks and the player page |
| `tools/` | how the video and the icons are regenerated, and the freshness check |
| `.github/workflows/` | the freshness check, run on every push |
| `js/` | the model as a standalone module, and its parameter spec |
| `model/` | the reference Python implementation |
| `Instruction_Manual.pdf` | 29-page guide to reading the figure |
| `PUBLISHING.md` | how this was put on GitHub Pages, and how to update it |
| `ZENODO_DEPOSIT.md` | how to archive it on Zenodo and get a citable DOI |

`Instruction_Manual.pdf` is version 11.9 of November 2026. It describes the
phase figures, which have not changed, but predates the expansion from two
agents to eight; the Explore tab it does not cover is self-explanatory.

## Will readers always get the latest version?

Yes for the application itself, which is where all the content lives.

- `index.html` is served **network-first** by the service worker. A returning
  visitor who is online always gets the copy currently on GitHub Pages. The
  cached copy is used only when they are offline.
- Icons and manifests are served from cache and refreshed in the background, so
  a change to those reaches a returning visitor on their *next* visit.
- Everything else, including the video and `settings.json`, is fetched from the
  network every time.

Two delays are outside the service worker's control. GitHub Pages takes under a
minute to rebuild after a push, and its CDN serves HTML with a short cache
lifetime, so allow roughly ten minutes before a change is universally visible.
A hard reload (Ctrl+F5) bypasses both.

The subtitle carries a build date. If you want readers to be able to tell
versions apart, edit it when you publish a change: search `index.html` for
`build 2026-12-05`. Nothing depends on it; it is there to be read.

If you ever need every cached asset discarded at once rather than refreshed in
the background, change the `CACHE` string at the top of `sw.js` to any new
value. This is not needed for ordinary updates.

## settings.json

The app reads this file on every visit and applies it only to first-time
visitors, so you can change the defaults everyone starts with without touching
`index.html`. The shipped file sets nothing, which means the app's built-in
defaults apply. To capture a configuration you like, set it up in the app, use
"Download App With These Settings", and copy the settings object out of the
downloaded copy into the `settings` key here.

## Reproducing the model

`model/` holds the reference implementation the browser port was built from:
`core2.py` is the two-buffer model, `core3.py` adds the alternative
transcriptional representation of priming used to test the scheduling question,
and `agents.py` holds the eight agents and their parameters with the reasoning
for each value in comments, plus a ninth entry for encapsulated quercetin, which
is the same molecule on the targeted route rather than a separate agent.

The survival-curve reconstruction and the grade-weight calibration described in
the second manuscript are not included, because they read the published trial
figures directly from publisher PDFs, which cannot be redistributed here.

## License

No license file is included yet, which under GitHub's terms means all rights are
reserved. Decide before you announce the link, because journals increasingly ask
for reuse terms in a code availability statement. On GitHub: **Add file → Create
new file**, name it `LICENSE`, and a "Choose a license template" button appears.
MIT is the usual choice for research code; CC BY 4.0 suits documents better.

## Citation

See `CITATION.cff`. GitHub renders a "Cite this repository" button from it once
the repository is public.
