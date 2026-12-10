# Depositing this on Zenodo, and getting a DOI you can print

Companion to `PUBLISHING.md`, which covers GitHub. The two do different jobs:
GitHub Pages carries the living copy that is always current, Zenodo carries a
frozen, citable copy with a DOI. You want both, and they do not conflict.

Zenodo is free. No fee for depositing, for the DOI, or for the storage you need
here; your package is 36 MB against a 50 GB allowance per record.

---

## The sequencing problem, and the route that avoids it

A DOI has to appear in the manuscript before the article exists, but you do not
want the files public until it does. Zenodo's documentation says plainly: "The
DOI will only be registered once the record is published." So a DOI reserved on
a draft is printable but will not resolve until you publish the record.

There are two ways through, and the second is cleaner.

**Publish now with files restricted.** The DOI resolves immediately, and the
landing page says the files are restricted. The cost is that "Metadata for all
records in Zenodo are always publicly accessible", so your title, authors and
abstract become discoverable straight away. There is also a wrinkle the
documentation does not settle: it is clear that metadata stays editable after
publication, and clear that files "can only be edited... by contacting
support", but it does not say unambiguously whether flipping restricted files
to public is something you can do yourself. I would not build a plan on it.

**Keep it as a draft until acceptance.** Recommended. Nothing is public at all,
which matches what you want. You can still reserve the DOI and print it. You
can still give reviewers access, through a secret link. On acceptance you set
the files public and press Publish once, so the restricted-to-open question
never arises. By the time a reader meets the DOI in the published article, it
resolves.

The steps below follow the second route.

### Holding a draft

Zenodo's documentation states no expiry for unpublished drafts and no cleanup of
inactive ones. It does not promise they last forever either, so over a long wait
it would be worth asking support. Over a few weeks it is a non-issue.

Two things are worth doing regardless. Keep the reserved DOI written down
somewhere outside Zenodo, and never press Delete on the draft: the docs are
explicit that "If you delete the draft upload, the reserved DOI is lost." The
GitHub repository, not the draft, is your backup.

If you want to see the sharing flow before committing, sandbox.zenodo.org is a
full copy of the service for testing. Nothing there is real, including its DOIs.

---

## 1. Make an account

Go to zenodo.org and sign up. Sign in with your ORCID if you have one: it binds
the deposit to your researcher identity and saves typing later. GitHub also
works as a sign-in.

## 2. Start the upload and attach the files

**New upload**, then drag in two files from the package:

- `cll-combination-therapy-github-package.zip`, the whole thing
- `Supplementary_File_S1_interactive_model.html`, the app on its own

Both, not one. The zip is the archival record; the loose HTML means a reader can
open the application in one click without downloading 36 MB and unzipping it.

Click **Save draft** before anything else. Sharing and some other controls stay
disabled until the draft exists.

## 3. Reserve the DOI

In the DOI section, answer **No** to "Do you already have a DOI for this
upload?", then click **Get a DOI now!**. Zenodo shows the reserved DOI.

Copy it somewhere safe immediately. The documentation warns: "If you delete the
draft upload, the reserved DOI is lost." Do not delete the draft.

## 4. Fill in the metadata

- **Resource type:** Software. Not Dataset, not Publication. It changes how the
  record is indexed and cited.
- **Title:** Apoptotic Priming in Chronic Lymphocytic Leukemia: an interactive
  kinetic model of quercetin and fludarabine phosphate
- **Creators:** Amrinder Singh Rai and Stephen R. Byrn, each with ORCID and the
  Purdue affiliation. `CITATION.cff` in the package has the exact forms.
- **Description:** the first two paragraphs of `README.md` serve well.
- **License:** whatever you chose for GitHub. Keep them the same.
- **Keywords:** chronic lymphocytic leukemia, apoptotic priming, MCL-1, BCL-2,
  quercetin, fludarabine, lipid nanoparticle, pharmacokinetic-pharmacodynamic
  model.
- **Related works:** add the GitHub repository URL as "is supplement to", and
  once the article has its own DOI, add that too. This is what links the archive
  to the paper in the indexes.

## 5. Set the files restricted and leave it as a draft

Under visibility choose **Restricted** for the files. Then **Save draft**.

**Do not press Publish.** That is the whole point of this route.

## 6. Put the DOI in the manuscripts

The appendix of the review article and the code availability section of the
companion manuscript currently carry the GitHub URL. Add the reserved DOI
beside it, so each reads along the lines of:

> ...will be made public at https://amrinder14.github.io/cll-combination-therapy/ and archived at
> https://doi.org/10.5281/zenodo.XXXXXXX.

## 7. Giving reviewers access

Two documented ways, and the first needs nothing of them.

**Secret link.** Click the blue **Share** button, open the **Links** tab, choose
the **Can preview draft** permission, optionally set an expiry date, click
**Create a new link**, then **Copy link**. Anyone with that link can see the
draft. Put it in the cover letter.

**Named people.** If a reviewer has a Zenodo account, **Share → Add people**
searches by name, username or email. Note that "only users who have public
profile visibility can be found and added", so the link is usually simpler.

Attaching `Supplementary_File_S1_interactive_model.html` to the submission as
well is still worth doing. It is the lowest-friction thing a reviewer can do:
double-click, no download, no account, no network.

## 8. On acceptance

1. Open the draft, set the files to **Public**.
2. Press **Publish**. The DOI registers and now resolves.
3. Make the GitHub repository public and switch Pages on, per `PUBLISHING.md`.
4. Check that the DOI in the proofs matches the one that registered.

At this first publication Zenodo quietly registers a second DOI: "a DOI
representing all of the versions of your record", the concept DOI, which
"resolves to the landing page of the latest version of your record". You will
see both on the landing page.

---

## Updating it afterwards

A published record is frozen on purpose. Metadata stays editable, but for files
there is only a narrow correction window: edits can be started within 30 days
and "The draft must be published within 45 days of the original publishing of
the record. Publishing the draft will not change the DOI."

Past that, an update means **New version**, which creates "a completely new
record with separate metadata, files and persistent identifier". Your old DOI
keeps pointing at the old snapshot, which is what a citation is for, and the
concept DOI follows the newest.

Which DOI to print is a real choice. Zenodo recommends the version-specific one:
"You should normally always use the DOI for the specific version of your record
in citations... to ensure that other researchers can access the exact research
artefact you used." The concept DOI is for "when it is desirable to cite an
evolving research artifact, without being specific about the version." Since the
reserved DOI you print in step 6 is a version DOI, and since the landing page of
any version links to the others, the simple route is to print the reserved one
and let readers navigate.

## When the video is ready

The video guide is already in `video/` in the package, so the zip you deposit
contains it. If you regenerate it later with subtitles and audio tracks, that is
a **New version** of the Zenodo record: upload the new zip, publish, and the
concept DOI starts resolving there. 68 MB of video is comfortably inside the
50 GB per-record allowance.

## Once the repository is public

Zenodo can then archive each GitHub release automatically. GitHub's own
documentation is explicit that this needs a public repository: "Zenodo can only
access public repositories, so make sure the repository you want to archive is
public." After that, "Zenodo archives your repository and issues a new DOI each
time you create a new GitHub release." Until then, uploading the zip by hand, as
above, is the way.
