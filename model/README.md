# Reference implementation

`core2.py` is the two-buffer model the browser port in `../js/twobuffer.js`
reproduces, and the page agrees with it to within 5.2e-6 of killed fraction
across 161 cases.

`core3.py` forks it to add a second representation of MCL-1-directed priming.
`core2` has the agent accelerate MCL-1 turnover, which is what the published
mechanism in CLL describes: Spagnuolo et al. report that quercetin acts on
Mcl-1 mRNA stability and protein degradation (Br J Cancer 2011;105:221-30), and
Russo et al. report PI3K/Akt inhibition leading to Mcl-1 instability (Biochem
Pharmacol 2013;85:927-36). `core3` can instead suppress MCL-1 synthesis through
a first-order transcriptional intermediate, which is the slower alternative the
project's own pathway diagram implies. The two are matched at steady state so
that only the dynamics differ. Both give an optimal administered interval of
zero, which is why the app's priming-interval control starts there.

`agents.py` holds the nine agents. Every parameter carries the reasoning for its
value in a comment, including two corrections worth reading before changing
anything: the alkylators use the half-life of the persistent species rather than
the plasma parent, and the three covalent BTK inhibitors are treated as
equipotent because no evidence separates them on this axis.

Requires Python 3 with numpy and scipy.
