# Depositing this on Zenodo, and getting the DOI the manuscripts print

Companion to `PUBLISHING.md`, which covers GitHub. The two do different jobs
and you want both:

| | GitHub Pages | Zenodo |
|---|---|---|
| What it is | the running application | a frozen zip of this repository at one release |
| Changes | on every push | never, by design |
| Survives a rename or a closed account | no | yes |
| Citable in a reference list | not reliably | yes, by DOI |
| Installs on a phone | yes | no, it downloads as a file |
| Your `settings.json` reaches the reader | yes | no, a download is a local copy |

Zenodo is free: no fee for depositing, for the DOI, or for the storage. This
package is about 36 MB against a 50 GB allowance per record.

---

## This file used to say something different

An earlier version recommended holding the deposit as an unpublished draft
until the article was accepted, because publishing a record makes its metadata
public straight away.

**That reasoning no longer applies.** The repository is already public on
GitHub, so the software, the author names and the title are discoverable
already. Depositing adds essentially nothing to that exposure, and waiting
costs you the thing a deposit is for: a fixed point the manuscripts can be
checked against. The manuscripts themselves are not in this repository and
never should be, so no unpublished writing is exposed either way.

Deposit now.

---

## Before you start

Finish whatever changes are in flight and push them. A DOI minted for a
version that changes an hour later is worse than no DOI, because it invites a
reader to check the paper against code that has already moved.

---

## The steps

### 1. Accounts, once

1. Sign in at https://zenodo.org, choosing **Sign in with GitHub** if you want
   the two linked from the start.
2. Go to your Zenodo account settings and open the **GitHub** page.
3. Press **Connect** to authorise Zenodo to see your repositories.
4. Find `cll-combination-therapy` in the list and **turn its switch on**.

Nothing is archived yet. The switch only tells Zenodo to watch for releases.

> The sequence above follows Zenodo's documented GitHub integration, described
> as: connect the GitHub account, then "flip the switch on the repository you
> would like to preserve." The wording of that guidance dates from 2015, so the
> buttons may be named slightly differently now. The shape of it is unchanged.

### 2. Cut a release on GitHub

Releases are made on github.com in a browser, **not** in GitHub Desktop.

1. Open the repository on github.com.
2. On the right-hand side, click **Releases**, then **Draft a new release**.
3. **Choose a tag** and type `v1.0.0`, then "Create new tag on publish".
4. Release title: `v1.0.0`.
5. Description: a line or two on what this version is. For the first one,
   something like: *Version accompanying the two manuscripts: interactive
   model, reference implementation, analysis scripts, instruction manual and
   video guide.*
6. Press **Publish release**.

### 3. Collect the DOI

Within a minute or two, Zenodo picks the release up and archives it.

1. Go back to the **GitHub** page in your Zenodo account.
2. The repository now shows a DOI badge. Open the record.

You will find **two** DOIs, and the difference matters:

- a **version DOI**, which points at `v1.0.0` and will never point at anything
  else;
- a **concept DOI**, which Zenodo describes as "a DOI representing all of the
  versions of your record".

**Put the version DOI in the manuscripts.** A reader checking a number needs
the code that produced it, not whatever is newest.

### 4. Check the record

- Does the title read sensibly, or has it defaulted to the repository name?
- Are you listed as an author, with your ORCID if you have one?
- Is the licence right?
- Does the zip contain what you expect? It holds only committed files, so the
  manual screenshots and `__pycache__` that `.gitignore` excludes will not be
  there. That is correct.

Metadata can be edited after publishing. Files cannot: Zenodo states that once
a record is published, "Files and the persistent identifier CANNOT be
modified." Get the files right before you press publish, not after.

### 5. Put the DOI in the manuscripts

Both manuscripts carry the placeholder `10.5281/zenodo.XXXXXXX` in three
places:

- Paper 1, Appendix A
- Paper 1, Code availability
- Paper 2, Code availability

Replace all three with the version DOI and rebuild.

---

## Updating before submission

You can, and you should expect to. This is what Zenodo versioning is for.

Make the changes, push them, then cut a new release on github.com, `v1.1.0`.
Zenodo archives it as a **new version of the same record**: a new version DOI,
grouped under the same concept DOI, with `v1.0.0` still present and still
resolving.

Then swap the version DOI in the manuscripts and rebuild before you submit.

Two things follow from this that are worth being clear about. The earlier
version stays published, because a deposit cannot be withdrawn to tidy up;
that is the point of an archive, not a defect. And nothing is lost by
depositing early, since the only cost of a superseded version is that it sits
in the record looking older than the current one.

---

## What not to do

**Do not put the manuscripts in this repository**, and so not in the deposit.
Some journals treat prior public distribution as a reason to refuse a
submission. The deposit is the software and the analysis, which is a research
output in its own right and is not the article.

**Do not point a reader at the DOI as the way to use the application.** The
deposit is a zip. On a phone it downloads an archive and does nothing useful.
The manuscripts now say this explicitly: the Pages address is where the tool
runs, the DOI is what the results are checked against.

**Do not cite the concept DOI for reproducibility.** It represents the set of
versions, not the one you used.
