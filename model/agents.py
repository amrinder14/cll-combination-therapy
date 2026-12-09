"""Five-agent inventory for the two-buffer model.

Each agent is placed in exactly one of the model's three permitted actions.
t_half is the persistence of the species that actually drives the effect, which
is not always the plasma parent: for fludarabine the driver is intracellular
F-ara-ATP, for venetoclax it is plasma venetoclax occupying BCL-2.

Sources (all PubMed):
  quercetin     0.72 h   Ferry 1996, plasma, the value already used in Paper 2
  fludarabine  15.0 h    intracellular F-ara-ATP. Plasma F-ara-A terminal half-life
                         is 9.3 h (Hersh 1986) and 10.9 h (Knebel 1998); the longer
                         intracellular figure is the right driver here.
  venetoclax   26.0 h    population PK, n=505 (Jones 2016). Noncompartmental gives
                         14.1-18.2 h (Salem 2017). The model previously hard-coded
                         14.0 h, the bottom of that range; corrected here.
  bendamustine  0.67 h   40 min (Dubbelman 2013); 29 min (Ogura 2010).
  chlorambucil  1.50 h   NOMINAL. No numeric human half-life was retrievable;
                         relative potency is anchored in the Knauf 2009 head-to-head
                         instead, not in this number.
"""
LN2 = 0.6931471805599453

AGENTS = {
  "quercetin":    dict(cls="P1", target="B1", t_half=43/60, Emax=0.90, EC50=0.30, hill=1.0,
                       label="quercetin",    short="Q"),
  "venetoclax":   dict(cls="P2", target="B2", t_half=26.0,  Emax=0.85, EC50=0.30, hill=1.0,
                       label="venetoclax",   short="V"),
  "fludarabine":  dict(cls="A",  target="S",  t_half=15.0,  Emax=1.00, EC50=0.35, hill=1.5,
                       label="fludarabine",  short="F"),
  "bendamustine": dict(cls="A",  target="S",  t_half=6.00,  Emax=1.00, EC50=0.35, hill=1.5,
                       label="bendamustine", short="B", target_kill=0.250),
  "chlorambucil": dict(cls="A",  target="S",  t_half=6.00,  Emax=1.00, EC50=0.35, hill=1.5,
                       label="chlorambucil", short="C", target_kill=0.114),
  "ibrutinib":    dict(cls="P1", target="B1", t_half=24.0,  Emax=0.90, EC50=0.30, hill=1.0,
                       label="ibrutinib",    short="I",  target_kill=0.250),
  "acalabrutinib":dict(cls="P1", target="B1", t_half=24.0,  Emax=0.90, EC50=0.30, hill=1.0,
                       label="acalabrutinib",short="Ac", target_kill=0.250),
  "zanubrutinib": dict(cls="P1", target="B1", t_half=24.0,  Emax=0.90, EC50=0.30, hill=1.0,
                       label="zanubrutinib", short="Z",  target_kill=0.250),
  "quercetin-LNP":dict(cls="P1", target="B1", t_half=43/60, Emax=0.90, EC50=0.30, hill=1.0,
                       k_rel_t_half=9.0, label="encapsulated quercetin", short="QL"),
}

# CORRECTION, and it matters. The first pass gave the alkylators their PLASMA
# half-lives, 0.67 h and 1.5 h. At those values neither can reach 25% kill at ANY
# dose (ceilings 0.048 and 0.158), because activator generation stops when the drug
# clears. That is wrong physiology: an alkylator's activator signal comes from DNA
# adducts, which outlive the drug by many hours. The driver half-life here is
# therefore the damage signal, not the parent, and 6.0 h is this project's own
# alkylator class constant from onset.py. Plasma values are kept in the docstring
# for reference but are not what the model should be integrating.
#
# Relative potency is then anchored in trial data rather than in a half-life:
# bendamustine is dose-matched to the others at 25% monotherapy kill, and
# chlorambucil to 0.114 = 0.25 x 31/68, preserving the response-rate ratio of the
# Knauf 2009 head-to-head in which the two were compared directly.
CLASS_NAME = {"P1": "lowers MCL-1", "P2": "occupies BCL-2", "A": "raises activator"}
# which pool each class leaves untouched; a pair covering only two classes pins the third
UNTOUCHED = {"P1": {"B2eff", "S"}, "P2": {"B1", "S"}, "A": {"B1", "B2eff"}}

# ---------------------------------------------------------------- BTK inhibitors
# PLACEMENT. All three are P1 agents, acting on B1, on the strength of Deng et al.,
# Leukemia 2017;31:2075-84 (dynamic BH3 profiling of CLL cells treated ex vivo and of
# primary cells from patients on trial). That study found BTK inhibition raises
# mitochondrial BCL-2 dependence, which in this model's terms is a fall in B1 with B2
# left intact. It is the same action quercetin performs, reached by a different route.
#
# THE COMPLICATION, stated rather than hidden. Deng also found that BCL-2 dependence
# rose TOGETHER WITH the pro-apoptotic protein BIM, which is an activator and would
# therefore be an action on S. An agent touching both B1 and S is a two-pool agent,
# and a two-pool agent paired with venetoclax would span all three pools and pin
# nothing, which would put it outside the single-surface geometry of Appendix A.7.
# The warrant for setting the S term to zero is Deng's own third finding: overall
# mitochondrial priming did NOT significantly change. Priming is what S drives in
# this model. A measured null change in priming is the evidence that the extra BIM
# is absorbed by the remaining buffer rather than appearing as free activator, so
# the modeled action is the redistribution Deng measured and not the BIM rise that
# accompanied it. This is a modeling decision resting on one study's null result,
# and Section 7.4 says so.
#
# DRIVER HALF-LIFE, 24 h for all three. The same correction applied to the alkylators
# applies here and for the same reason: the plasma parent is not the driver. All three
# are covalent irreversible binders, so signaling recovers only as BTK protein is
# resynthesised, not as drug clears. Ibrutinib's plasma half-life is a few hours, yet
# Chen et al., Blood 2018;132:2249-59 found that even 140 mg/d occupied on average
# more than 95% of BTK and held downstream signaling, total and phospho-BTK, and the
# CCL3/CCL4 response at the levels seen with 420 mg/d. Acalabrutinib clears faster
# still and is given twice daily to the same end. Occupancy, not exposure, is the
# persistent species, so one class constant is used and the three are not separated
# on this axis.
#
# POTENCY, deliberately NOT differentiated. ELEVATE-RR (Byrd et al., J Clin Oncol
# 2021;39:3441-52) is the only randomised head-to-head among these agents that reached
# a final analysis with a null result available: median PFS was 38.4 months in BOTH
# arms, HR 1.00 (0.79-1.27), with overall response 81.0% versus 77.0%. That is the
# evidence for equipotency, so all three carry the class reference kill of 0.250 and
# differ only in their toxicity vectors. ALPINE (Brown et al., N Engl J Med
# 2023;388:319-32) did find zanubrutinib superior to ibrutinib on PFS, HR 0.65
# (0.49-0.86); that is handled as a sensitivity case in Section 7.3 rather than
# written into the base case, because one superiority trial against one noninferiority
# trial is not a basis for a potency ordering.
