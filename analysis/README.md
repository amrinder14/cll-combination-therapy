# Analysis code

Every number, table and figure in the kinetic manuscript is produced by a script
in this directory. The files are the ones the results came out of, copied
unchanged except that absolute paths from the machine the work was done on have
been rewritten relative to this tree. Nothing was refactored or tidied on the
way in: the published numbers came out of these exact files, and a cleanup that
moved a digit would invalidate the paper.

## What you need

Python 3.9 or newer (developed on 3.13.18), with:

| package | version used | needed for |
|---|---|---|
| SciPy | 1.18.1 | the LSODA integrator and the root finder |
| NumPy | 2.5.3 | arrays throughout |
| pdfplumber | 0.11.10 | reading survival-curve geometry out of trial PDFs |
| Matplotlib | 3.11.2 | the figure scripts only |

Older versions of SciPy and NumPy will very likely work; these are simply the
versions the reported results were produced with. The code uses no syntax newer
than f-strings.

Hardware is not a constraint. The heaviest script holds under 100 MB of memory
and the whole directory runs in about twelve minutes on two cores at 2.1 GHz.
Nothing here needs a GPU, and nothing is parallel, so more cores shorten the
total only by letting you run scripts side by side.

## The trial reports

The analysis reads published trial reports directly. Those are under publisher
copyright and are not distributed here. Put your own copies in a directory and
point the code at it:

    export CLL_TRIAL_PDFS=/path/to/your/pdfs

`survival/trials.py` lists the exact filename each trial is expected under, and
names the article, so you can rename your copies to match. Without that
directory the survival scripts will stop with a file-not-found error; everything
else runs without it.

## Order

Most scripts stand alone. Three pairs do not, because one writes a file the
other reads:

| run this first | before this | why |
|---|---|---|
| `survival/run_km.py` | `safety/calib_rmst.py` | writes `survival/km_trials.json`, the recovered survival curves |
| `allcombo/final.py` | `allcombo/genspec.py` | writes `allcombo/final.json`, the combination table |
| `rsm.py`, `rsm_pairs.py`, `traj3d.py`, `seq_surface.py`, `seq_test.py` | the figure scripts beside the manuscript | each writes the data its figure draws |

Run out of order and the dependent script does not fail loudly; it produces a
shorter answer with the missing part silently absent. `safety/calib_rmst.py`
run on its own prints the weight calibration but not the recovered survival
times, and nothing says why. This caught us during preparation, which is the
only reason the table above exists.

## Reproducibility

Nothing here is stochastic: no seeds, no sampling, no randomly-started
optimisation. A rerun on the same inputs reproduces the same numbers exactly
rather than to within a tolerance. If a number you get differs from the paper,
that is a real disagreement and worth reporting.

## What produces what

Times are from two cores at 2.1 GHz. Anything under a second is left blank.


### The model

| script | produces | appears in | runtime |
|---|---|---|---|
| `core2.py` | the two-buffer kinetic model: exposure, buffers, free activator, hazard | Section 2 | 1 s |
| `core3.py` | the same model with a choice of priming mechanism, degradative or transcriptional | Section 2.7, Appendix A.4 | 1 s |
| `allcombo/agents.py` | the agent inventory: target, half-life, Emax, EC50, Hill coefficient, dose | Table 2 |  |

### Toxicity

| script | produces | appears in | runtime |
|---|---|---|---|
| `safety/organ.py` | adverse-event incidences by system organ class, the weighted burden, the overlap penalty and the dose-limiting system | Sections 6 and 7, Table 4 |  |
| `safety/cll10.py` | the CLL10 trial table as published | Section 3.3 |  |
| `safety/calib_weights.py` | inverse calibration of the CTCAE grade weights against the adjudicated head-to-head trials | Section 3.2 |  |
| `safety/calib_rmst.py` | the same calibration run on both efficacy measures, response rate and restricted mean survival time | Section 3.3 | 1 s |
| `safety/quercetin.py` | the quercetin adverse-event burden from the phase I report | Section 6 |  |

### Survival-curve reconstruction

| script | produces | appears in | runtime |
|---|---|---|---|
| `survival/kmlib.py` | exact Kaplan-Meier recovery from vector PDF figures, with the audit that refuses a bad arm | Section 3.4 |  |
| `survival/trials.py` | panel specification and published statistics for every calibration trial | Section 3.4, Table 3 |  |
| `survival/run_km.py` | recovers every trial's curves and writes only the arms that pass the audit | Section 3.4 | 2 s |
| `survival/extract_km.py` | reads the CLL10 progression-free survival curves out of the PDF | Section 3.3 | 1 s |
| `survival/rmst.py` | restricted mean survival time by direct integration of the recovered step functions | Section 3.3 | 1 s |

### Combination scans

| script | produces | appears in | runtime |
|---|---|---|---|
| `allcombo/scan.py` | best kill, order, interval and burden for one combination | Section 7 | 2 min 31 s |
| `allcombo/final.py` | every combination the model can validly evaluate; the combinations table | Section 7, Table 5 | 1 min 45 s |
| `allcombo/eff_scan.py` | efficacy and pinning only, without toxicity coupling | Section 5 | 36 s |
| `allcombo/genspec.py` | generates the interactive page's parameter file from the Python model | Section 2.10 |  |
| `allcombo/conform_dump.py` | dumps the Python model over a dense grid for comparison with the browser implementation | Methods, agreement between the two implementations | 7 s |
| `allcombo/control.py` | null control: splitting one agent into two half-doses | Section 5.2 | 21 s |
| `allcombo/seqcontrol.py` | null controls for the venetoclax-first result | Section 5.2 | 6 s |
| `allcombo/seqprofile.py` | whether the sequence optimum is real or an artefact of the surface | Section 5.2 | 3 s |
| `allcombo/dose_conv.py` | the fallback dose for an agent whose ceiling is below its target | Section 7.4 | 21 s |

### Delivery routes

| script | produces | appears in | runtime |
|---|---|---|---|
| `routes9/scan.py` | the nine-cell route cross product, quercetin route against fludarabine route | Section 9 | 78 s |
| `routes9/sens.py` | why targeting the executing agent is worth more than targeting the primer | Section 9 | 18 s |
| `routes9/sens2.py` | the second hypothesis for the same asymmetry | Section 9 | 14 s |

### Further analyses reported in the text

| script | produces | appears in | runtime |
|---|---|---|---|
| `multi.py` | quercetin modelled against MCL-1 alone, or MCL-1 with BCL-XL | Section 4.1 | 3 s |
| `onset_lag.py` | whether a fast-onset executing agent needs an administered lead | Section 5.3 | 62 s |
| `retro.py` | retrodiction of published combinations, mechanism only, no refitting | Section 5 |  |
| `retro2.py` | retrodiction with the dose solved to a common effect | Section 5 | 2 s |
| `retro3.py` | retrodiction, third variant | Section 5 | 1 s |
| `routes.py` | the single-route calculation the nine-cell scan generalises | Section 9 | 12 s |
| `rsm.py` | response surfaces | Section 9, Figure 5 | 31 s |
| `rsm_pairs.py` | the design surface for one pair from each mechanism class | Section 9 | 51 s |
| `seq_surface.py` | slow release with transcriptional priming, the last case where a lead could pay | Section 5.3 | 24 s |
| `seq_test.py` | whether a lead time pays once priming is transcriptional | Section 5.3 | 73 s |
| `traj3d.py` | data for the three-dimensional state-space figure | Section 2, Figure 1 | 2 s |

### The review paper's trial registry census

This one belongs to the review, not to the kinetic model, and it is the only
analysis here that does not use the model at all. It needs Python 3.9 or later
and nothing outside the standard library.

| script | produces | appears in | runtime |
|---|---|---|---|
| `census/make_census.py` | the quercetin trial census: screening verdict, phase, status, enrollment and assigned purpose per record | Review, Section 5.3 and Table 2 | under 1 s |

`census/raw_all.json` is the unmodified response ClinicalTrials.gov returned on
10 December 2026 for interventional studies with quercetin in the intervention
field. The script reads that file and writes `census/census.csv` and
`census/census.json`, so it reproduces the published numbers offline and
without repeating the search. This matters: the registry changes continuously,
and a repeat of the same search returns a different count, so the deposited
response and not the query is what makes the numbers checkable.

The assignment of each oncology trial to a purpose was made by hand and is
written into the script. If you re-run the search and feed in a newer
response, the script stops with the identifiers of any trial its classification
does not cover, so new trials are reported rather than silently dropped.
