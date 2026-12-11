# The seven trial reports these scripts read

The survival-curve reconstruction reads published Kaplan-Meier figures
directly out of the publishers' PDFs. Those PDFs are under copyright and
cannot be redistributed here, so you supply them yourself.

Put them in a directory, give them the filenames in the first column, and
either place that directory at `survival/trials/` or point the environment
variable `CLL_TRIAL_PDFS` at it:

```
export CLL_TRIAL_PDFS=/path/to/your/pdfs
python3 run_km.py
```

`run_km.py` names every arm it recovers and every arm it refuses, so a missing
or wrong file is reported rather than silently skipped.

| filename | trial | report | DOI |
|---|---|---|---|
| `cll8.pdf` | CLL8 | Hallek et al. Addition of rituximab to fludarabine and cyclophosphamide in patients with chronic lymphocytic leukaemia: a randomised, open-label, phase 3 trial. *Lancet* 2010;376(9747):1164-74 | [10.1016/S0140-6736(10)61381-5](https://doi.org/10.1016/S0140-6736(10)61381-5) |
| `cll10.pdf` | CLL10 | Eichhorst et al. First-line chemoimmunotherapy with bendamustine and rituximab versus fludarabine, cyclophosphamide, and rituximab in patients with advanced chronic lymphocytic leukaemia (CLL10): an international, open-label, randomised, phase 3, non-inferiority trial. *Lancet Oncol* 2016;17(7):928-942 | [10.1016/S1470-2045(16)30051-1](https://doi.org/10.1016/S1470-2045(16)30051-1) |
| `cll14.pdf` | CLL14 | Venetoclax and obinutuzumab in patients with CLL and coexisting conditions. *N Engl J Med* 2019 | [10.1056/NEJMoa1815281](https://doi.org/10.1056/NEJMoa1815281) |
| `elevate_rr.pdf` | ELEVATE-RR | Acalabrutinib versus ibrutinib in previously treated chronic lymphocytic leukemia: results of the first randomized phase III trial. *J Clin Oncol* 2021 | [10.1200/JCO.21.01210](https://doi.org/10.1200/JCO.21.01210) |
| `alpine.pdf` | ALPINE | Zanubrutinib or ibrutinib in relapsed or refractory chronic lymphocytic leukemia. *N Engl J Med* 2023 | [10.1056/NEJMoa2211582](https://doi.org/10.1056/NEJMoa2211582) |
| `glow.pdf` | GLOW | Fixed-duration ibrutinib-venetoclax in patients with chronic lymphocytic leukemia and comorbidities. *NEJM Evid* 2022 | [10.1056/EVIDoa2200006](https://doi.org/10.1056/EVIDoa2200006) |
| `murano.pdf` | MURANO | Venetoclax-rituximab in relapsed or refractory chronic lymphocytic leukemia. *N Engl J Med* 2018 | [10.1056/NEJMoa1713976](https://doi.org/10.1056/NEJMoa1713976) |

Where a supplementary appendix was published, use the version that includes
it. CLL8, CLL14 and ELEVATE-RR carry curves that the reconstruction reads from
the supplement.

The CLL8 and CLL10 citations were confirmed against PubMed; their PDFs carry
no DOI string in the text. The other five DOIs were read from the PDFs
themselves.

## Why the filenames are plain

They were not. Until December 2026 the scripts expected names like
`4fa07378-Paper_-_Addition_of_rituximab_to_...pdf`, which were upload
identifiers from the session the analysis was written in. They are
meaningless to anyone else, so no reader could have supplied the files the
scripts asked for. The names above replace them, and this table exists so the
mapping from a filename to a citation is written down rather than assumed.

## What the scripts do with them

`extract_km.py` and `kmlib.py` recover each curve from the figure's own vector
path objects rather than digitising pixels, and calibrate the axes against the
printed tick labels. An arm is used only if it starts at the origin, spans its
horizon, never rises, and reproduces the published median or landmark rate.
`run_km.py` prints the agreement for every arm and writes `km_trials.json`.

Three different conventions are used by these publishers to store a curve in a
PDF, and a reader written for one defeats the others. Section 3 of the
companion manuscript describes them.
