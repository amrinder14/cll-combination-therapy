# Publishing this to GitHub, and to GitHub Pages later

Written for GitHub Desktop on Windows. Nothing here needs the command line.

The plan this follows: the repository goes up **private** now, so the work is
backed up and can be shared by invitation, and the public website is switched on
only when the article is published.

---

## Read this first: what "private" does and does not buy you

Keeping the repository invite-only works. It does **not** make the website
private, and the distinction matters enough to state before you start.

GitHub's documentation is blunt about it: *"GitHub Pages sites are publicly
available on the internet, even if the repository for the site is private."*
There is no setting on a personal account that changes this. Access-controlled
Pages does exist, but it requires GitHub Enterprise Cloud and an
organization-owned repository, so it is not available to an individual.

Separately, publishing Pages from a private repository at all needs a paid
plan: *"GitHub Pages is available in public repositories with GitHub Free"* and
*"in public and private repositories with GitHub Pro, GitHub Team, GitHub
Enterprise Cloud, and GitHub Enterprise Server."*

So: **a private repository on a paid plan does not give you a private site.**
If you switch Pages on, the page is readable by anyone with the URL, and search
engines can reach it. The steps below therefore leave Pages off until the end.

---

## 1. Put the folder where you want it

Unzip the package and move the folder somewhere permanent, for example
`C:\Users\<you>\Documents\GitHub\cll-combination-therapy`. Avoid OneDrive-synced folders: the
sync client and Git watch the same files and occasionally fight.

If Windows flagged the unzipped files, clear it once: right click the folder,
**Properties**, and if there is an **Unblock** checkbox, tick it and apply.

## 2. Install GitHub Desktop and sign in

Download it from desktop.github.com, install, and sign in under
**File → Options → Accounts**.

## 3. Make the folder a repository

**File → Add local repository**, browse to the folder, select it. GitHub Desktop
will say it is not a Git repository and offer **create a repository** here.
Click that. On the form:

- **Name:** `cll-combination-therapy` (if you change it, remember it for step 4)
- **Git ignore:** None. The package already contains a `.gitignore`.
- **License:** None for now. Step 5 covers this.

Click **Create repository**.

## 4. The address is already filled in

This package is built for `amrinder14/cll-combination-therapy`, so the address

    https://amrinder14.github.io/cll-combination-therapy/

is already written into `README.md`, into `CITATION.cff` (`repository-code:`,
`url:` and `license-url:`), into Appendix A of the review manuscript and into
the code availability section of the companion manuscript. There is nothing to
edit here.

If the repository is ever renamed or moved to another account, those four have
to change together, or a reader who follows the citation lands somewhere the
article does not point. `set_app_url.py`, beside the manuscript sources, takes
the new username and repository name and rewrites all of them in one step:

    python3 set_app_url.py <username> <repository-name>

It rewrites web addresses only. The service worker's cache key, the settings
format tag and the downloadable video were renamed to match at the same time;
the settings reader still accepts the old tag, so a share link made before the
rename keeps working.

One thing is deliberately left: the `QFP_CLL_` prefix on exported figures, as
in `QFP_CLL_Phase2.svg`. That is a label on content rather than an address, and
it tells someone who drops the file into a slide what the figure is, which the
repository name would not.

## 5. Choose a license

Without one, all rights are reserved, which is legal but reads oddly in a code
availability statement. Create a plain text file named `LICENSE` in the folder
and paste in the text you want; MIT is the usual choice for research code, and
GitHub will offer a template later if you would rather pick one there.

You can also skip this now and add it at step 8, when GitHub's web interface
gives you a **Choose a license template** button.

## 6. Commit and publish, privately

The Changes tab will list about 118 files. In the summary box at the bottom
left type `Initial commit of the interactive model`, then **Commit to main**.

Click **Publish repository** at the top. **Leave "Keep this code private"
ticked.** Click **Publish repository**. The upload is about 75 MB and takes a
few minutes; most of it is the video guide.

The work is now backed up and shareable by invitation, under
**Settings → Collaborators** on GitHub. Nothing is on the public internet.

**Stop here until the article is accepted.**

---

## Giving reviewers the app in the meantime

`index.html` on its own is the whole application: the model runs inside it and
it needs no server. This was tested from a plain double-click with no network
connection: every tab works and the model computes.

Attach that one file to the submission as supplementary material. Journals
accept HTML supplements, and it is worth a line in the cover letter saying the
page needs no installation and runs offline, because reviewers are reasonably
wary of being asked to run software.

Two links inside it will not work in that form, because they point at files
that live beside it in the repository: the video guide and the instruction
manual. If reviewers should have those as well, send the whole folder zipped and
tell them to unzip it and open `index.html`.

---

## 7. On acceptance: make the repository public

On GitHub, **Settings → General**, scroll to **Danger Zone**,
**Change visibility → Make public**.

## 8. Turn on Pages

In GitHub Desktop, **Repository → View on GitHub**. Then:

1. **Settings** (the repository's tab, not your account settings)
2. **Pages** in the left sidebar
3. Under **Build and deployment**, set **Source** to `Deploy from a branch`
4. Set **Branch** to `main` and the folder to `/ (root)`, then **Save**

Wait a minute or two and reload. It will show
`Your site is live at https://<your-username>.github.io/cll-combination-therapy/`.

Open the link. A 404 at first is normal; give it another two or three minutes,
because the first build is the slow one. Check that the URL matches the one
printed in the article.

---

## Updating it later

1. Edit the files in your local folder.
2. GitHub Desktop shows what changed. Write a summary, **Commit to main**.
3. Click **Push origin**.

The site rebuilds in under a minute. Allow roughly ten minutes before the change
is visible to everyone, because GitHub's CDN caches the page briefly; Ctrl+F5
bypasses that for you.

Readers always get the current version when they are online. The service worker
serves the page network-first, so its stored copy is used only when a reader is
offline. This was tested rather than assumed: with the service worker already
installed from a previous visit, a returning visitor receives the updated page.

If you change the app, edit the build date so versions can be told apart. Open
`index.html` in a text editor, search for `build 2026-12-05`, change it, and
push. Nothing depends on it; it is there to be read.

## The video, and what it costs the repository

The video guide is already in the package, in `video/`, and the app's help panel
links to it. Nothing needs uploading separately. The sizes sit well inside
GitHub's limits:

| | size | limit |
| --- | --- | --- |
| largest single file | 11.2 MB | GitHub warns at 50 MiB, blocks at 100 MiB |
| whole package | 41 MB | Pages sites may be no larger than 1 GB |
| repository | 41 MB | GitHub recommends under 1 GB |

So there is no size problem today, and no reason to reach for Git LFS, which
only becomes necessary above the 100 MiB per-file block.

**The cost is in the history, not the working tree.** Git keeps every version of
every file forever. The four MP4s come to about 32 MB, and they do not change a
little when the video is regenerated, they change completely, so each rebuild
adds another 32 MB that stays in the repository permanently. Ten regenerations
leave roughly 320 MB of superseded video in the history behind a working tree
that still looks like 41 MB. That is the thing to watch, and it is why the
freshness check notifies rather than regenerating on its own.

Two ways to keep it in hand, neither needed yet:

- Regenerate deliberately, in batches, rather than after every small edit to the
  app. Colour and copy changes do not make the video stale; the check in
  `tools/video_fingerprint.py` already encodes which changes do.
- If the history does become unwieldy, move the downloadable 1080p copy to a
  GitHub Release and point the download button at it. GitHub's own guidance
  recommends Releases for distributing large binaries, and states that it does
  not limit their total size or the bandwidth used to deliver them. Keep the
  480p and 720p streams in the repository so the in-page player still works from
  relative paths.

**Bandwidth.** Pages has a soft limit of 100 GB a month. At 11.1 MB for the
1080p stream that is roughly 9,000 full views a month, or about 33,000 at 480p.
For an invite-only audience this is not a constraint; it would only matter if
the paper lands well and the link circulates widely.

One thing that does not apply to you: GitHub's browser uploader caps files at
25 MiB, which would reject the 1080p files. GitHub Desktop does not use that
path, so pushing the folder as these instructions describe is unaffected.

## If something is wrong

- **404 at the Pages URL.** Pages is not enabled, or the branch or folder is
  wrong. Recheck step 8. The folder must be `/ (root)`, not `/docs`.
- **The page loads but looks unstyled or the icons are missing.** The repository
  is missing `.nojekyll`. It ships in this package, but Windows Explorer hides
  files whose names start with a dot, so a hand copy can lose it. On GitHub use
  **Add file → Create new file**, type `.nojekyll`, leave it empty, commit.
- **An old version keeps appearing.** Ctrl+F5. If it persists past ten minutes,
  check the push succeeded: GitHub Desktop's History tab should show the commit,
  and so should the repository page on GitHub.
- **The push fails on size.** Nothing here approaches GitHub's limits; the
  largest single file is the 22 MB video. A size error means you are probably
  pushing a folder that still contains the `index.html.bak*` working copies,
  which `.gitignore` excludes but a hand copy can reintroduce.
