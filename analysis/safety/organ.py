# -*- coding: utf-8 -*-
"""
Organ-system toxicity vectors with an explicit overlap penalty.

Why this replaces the scalar burden
-----------------------------------
A scalar burden B = sum over events of (incidence x grade weight) treats overlapping
and non-overlapping toxicity identically. It cannot represent the fact that two agents
sharing no dose-limiting organ can often be given at full single-agent doses, while two
agents that both suppress the marrow cannot. Ferry's phase I data make the point
concretely: quercetin has *zero* hematological burden, and fludarabine's burden is
almost entirely myelosuppression. Summing them hides exactly the property that makes
the pairing attractive.

Formulation
-----------
Each agent carries a vector b over organ systems. For a combination, in each system s:

    T_s = sum_i b_is                      total burden in that system
    O_s = T_s - max_i b_is                the part contributed by non-dominant agents
    B_s = T_s + lam * O_s                 burden with the overlap penalty

O_s is zero when a single agent accounts for all of a system's toxicity, and largest
when two agents contribute equally. lam is a structural parameter, not fitted here;
results are reported across a range, and the conclusions that matter are the ones
that do not depend on it.

The dose-limiting system is argmax_s B_s, which is the clinically meaningful output:
what will force the dose reduction, not an abstract total.
"""
SYSTEMS = ["hematological", "infection", "gastrointestinal", "cardiac/pulmonary",
           "renal", "neuro/psychiatric", "dermatological", "allergic/infusion",
           "metabolic", "constitutional", "secondary neoplasia"]

W = {"G12": 1.0, "G3": 5.0, "G4": 20.0, "G5": 100.0}   # from the five-trial calibration

def vec(entries, w=W):
    """entries: {system: (G1-2 %, G3 %, G4 %, G5 %)} -> burden vector over SYSTEMS."""
    v = {s: 0.0 for s in SYSTEMS}
    for s, (a, b, c, d) in entries.items():
        if s not in v: raise KeyError("unknown organ system: %s" % s)
        v[s] += a*w["G12"] + b*w["G3"] + c*w["G4"] + d*w["G5"]
    return v

def combine(vectors, lam=1.0):
    """Returns (per-system burden, total, dose-limiting system, per-system overlap)."""
    B, O = {}, {}
    for s in SYSTEMS:
        contrib = [v[s] for v in vectors]
        T = sum(contrib)
        O[s] = T - (max(contrib) if contrib else 0.0)
        B[s] = T + lam*O[s]
    dls = max(SYSTEMS, key=lambda s: B[s])
    return B, sum(B.values()), dls, O

def shared_systems(vectors, frac=0.15):
    """Systems where the non-dominant agents carry at least `frac` of the total:
    the operational definition of overlapping dose-limiting toxicity."""
    out = []
    for s in SYSTEMS:
        contrib = [v[s] for v in vectors]
        T = sum(contrib)
        if T <= 0: continue
        if (T - max(contrib))/T >= frac: out.append((s, T, (T-max(contrib))/T))
    return out

# ---------------------------------------------------------------- agent vectors
# REAL: Ferry et al., Clin Cancer Res 1996;2:659-68, i.v. bolus at 1400 mg/m2 (n=51).
# Emesis, Ferry Table 3 at the recommended 1400 mg/m2. The table's columns are CTC
# vomiting grades 0 to 4, for two schedules. At 1400 the rows read:
#     without antiemetics            G0 4, G1 1, G2 0, G3 0, G4 0   (5 courses)
#     with granisetron + dexameth.   G0 6, G1 4, G2 2, G3 2, G4 1   (15 courses)
# Pooled over 20 courses: grade 1-2 = 7/20 = 35%, grade 3 = 2/20 = 10%,
# grade 4 = 1/20 = 5%.
#
# CORRECTION OF A CORRECTION. An earlier pass read the with-antiemetics row as
# G1 6, G2 4, G3 2, G4 2, shifting every grade up by one and dropping the last
# entry, and "corrected" this vector to 60/10/10. That was wrong; 35/10/5 is right
# and is restored. The column assignment above is confirmed against Ferry's own
# prose, which states that at doses of 945 and above grade 2-4 vomiting occurred in
# 4 courses without antiemetics and 6 of 27 with them. Summing the table as read
# here reproduces both figures exactly; the shifted reading does not.
# Caveat, unchanged: Ferry reports emesis per course, not per patient.
# Renal at 1400, Table 4, pooled n=10: G1 2, G2 1, G4 1 -> 30% grade 1-2, 10% grade 4.
QUERCETIN_ENTRIES = {
    "renal":             (30.0, 0.0, 10.0, 0.0),     # Table 4, n=10 evaluable at 1400: PER PATIENT
    "gastrointestinal":  (35.0, 10.0,  5.0, 0.0),    # emesis, Table 3 at 1400: PER COURSE, n=20
    "cardiac/pulmonary": ( 0.0, 2.0,  0.0, 3.9),     # 3 events/51 PATIENTS, ALL dose levels
    "allergic/infusion": (60.0, 0.0,  0.0, 0.0),     # NARRATIVE, not a table: see note
    "hematological":    ( 0.0, 0.0,  0.0, 0.0),     # explicitly absent: no myelosuppression
    "infection":         ( 0.0, 0.0,  0.0, 0.0),     # explicitly absent
}
# THREE DENOMINATORS IN ONE VECTOR. Each entry above is correctly sourced, but they
# are not mutually comparable: renal is per patient among the 10 evaluable at 1400,
# emesis is per COURSE among 20 courses at 1400, and the cardiac entry is per patient
# among all 51 across every dose level, including levels below the recommended one.
# The per-course entry is handled explicitly in the exposure conversion below; the
# cardiac entry's wider population is not correctable from the published tables and
# is a stated limitation.
QUERCETIN = vec(QUERCETIN_ENTRIES)
# The two deaths, from Ferry's Cardiovascular Toxicity section, verbatim in substance:
# BOTH occurred at 945 mg/m2, which is BELOW the recommended 1400 mg/m2.
#  - one patient with a PRIOR HISTORY OF ANGINA developed central chest pain 24 h
#    after the second course and died on the second day;
#  - one developed grade 3 nephrotoxicity and back pain and died in heart failure
#    16 days after the second course; POSTMORTEM SHOWED AORTIC DISSECTION
#    extending beyond the renal arteries.
# Ferry assigns no formal causality to either. Both are confounded: pre-existing
# angina in one, a structural vascular catastrophe in the other. They are therefore
# carried BOTH ways in the analysis rather than being silently included or dropped.
# PROVENANCE NOTE on allergic/infusion. Unlike every other entry in this file it is
# NOT read from a numbered table. Ferry describes injection-site pain and transient
# whole-body flushing in the Toxicity during Bolus Injection narrative, worse at and
# above 945 mg/m2, but gives no incidence. 60% grade 1-2 is a conservative stand-in
# for something the text reads as near-universal. It is flagged in the paper and it
# never touches a conclusion: this system is not dose-limiting for any combination.
QUERCETIN_NO_DEATHS = vec({
    "renal":             (30.0, 0.0, 10.0, 0.0),
    "gastrointestinal":  (35.0, 10.0,  5.0, 0.0),
    "cardiac/pulmonary": ( 0.0, 2.0,  0.0, 0.0),
    "allergic/infusion": (60.0, 0.0,  0.0, 0.0),
})



# ---------------------------------------------------------------------------
# REAL: venetoclax monotherapy. Roberts et al., N Engl J Med 2016;374:311-22
# (PMID 26639348, doi 10.1056/NEJMoa1513257), Table 2, n=116, relapsed/refractory
# CLL or SLL. The table reports ANY GRADE and GRADE 3-4 only, not grade 3 and 4
# separately, so a two-tier weighting is used and the grade 3 to 4 split is
# carried through the sensitivity analysis rather than assumed.
def vec2(entries, split=0.5, w=W):
    """entries: {system: (any-grade %, grade3-4 %, grade5 %)}.
    `split` is the fraction of the grade 3-4 events assumed to be grade 4."""
    w34 = (1-split)*w["G3"] + split*w["G4"]
    v = {s: 0.0 for s in SYSTEMS}
    for s, (any_g, g34, g5) in entries.items():
        if s not in v: raise KeyError(s)
        v[s] += max(any_g - g34, 0.0)*w["G12"] + g34*w34 + g5*w["G5"]
    return v

VENETOCLAX_ENTRIES = {
    "hematological":    (45.0+25.0+21.0, 41.0+12.0+12.0, 0.0),  # neutropenia, anemia, thrombocytopenia
    "infection":         (48.0 + 4.0,      1.0 + 4.0,      0.0),  # URTI, pneumonia (serious)
    "gastrointestinal":  (52.0+47.0+21.0+18.0, 2.0+2.0+1.0+2.0, 0.0),  # diarrhoea, nausea, constipation, vomiting
    "constitutional":    (40.0+26.0+18.0, 3.0+1.0+1.0,    0.0),  # fatigue, pyrexia, arthralgia
    "cardiac/pulmonary": (30.0+16.0,       0.0,           0.0),  # cough, peripheral edema
    "neuro/psychiatric": (24.0,            1.0,           0.0),  # headache
    "metabolic":         (17.0 + 3.0,      9.0 + 3.0,     0.9),  # hyperglycaemia, TLS; 1 TLS death in 116
}
def venetoclax(split=0.5):
    return vec2(VENETOCLAX_ENTRIES, split)
VENETOCLAX = venetoclax()
PROVISIONAL = {"fludarabine", "bendamustine"}      # venetoclax is now real

def vec3(entries, split=0.5, w=W):
    """For sources reporting only grade 3-4 and grade 5: {system: (g34%, g5%)}.
    Grade 1-2 is not recorded by these trials, so the resulting vector is a lower
    bound on total burden. It does not affect which system is dose-limiting,
    because grade 1-2 carries weight 1 against 5 and 20."""
    w34 = (1-split)*w["G3"] + split*w["G4"]
    v = {s: 0.0 for s in SYSTEMS}
    for s, (g34, g5) in entries.items():
        if s not in v: raise KeyError(s)
        v[s] += g34*w34 + g5*w["G5"]
    return v

# REAL: fludarabine monotherapy. Eichhorst et al., Blood 2006;107:885-91
# (PMID 16219797, doi 10.1182/blood-2005-06-2395), Table 3, n=173, first line.
# "Myelotoxicity" is the parent category: its subrows (leukocytopenia, anemia,
# thrombocytopenia) are NOT added, exactly as for the CLL10 table.
# 3 of 173 treatment-related deaths in this arm: pneumonia with sepsis, cerebral
# bleeding from thrombocytopenia, autoimmune haemolytic anemia.
FLUDARABINE_ENTRIES = {
    "hematological":   (39.3, 1.2),     # myelotoxicity; 2 of the 3 deaths are hematological
    "infection":        ( 8.7, 0.6),     # 1 of the 3 deaths
    "gastrointestinal": ( 1.7, 0.0),
}
def fludarabine(split=0.5): return vec3(FLUDARABINE_ENTRIES, split)
FLUDARABINE = fludarabine()
# Cross-check, Rai et al., N Engl J Med 2000;343:1750-7 (PMID 11114313,
# doi 10.1056/NEJM200012143432402), Table 4, n=170: neutropenia 27%,
# thrombocytopenia 13%, infection 16%, any grade 3-4 55%. Eichhorst's total is
# 54.0%, so the two independent trials agree on overall severe-toxicity rate.
FLUDARABINE_RAI_ENTRIES = {
    "hematological":   (27.0+13.0, 0.6),
    "infection":        (16.0,      0.0),
}
FLUDARABINE_RAI = vec3(FLUDARABINE_RAI_ENTRIES)

# REAL: bendamustine monotherapy. Knauf et al., J Clin Oncol 2009;27:4378-84
# (PMID 19652068, doi 10.1200/JCO.2008.20.8389), Table 3, n=161, first line.
# Reported as all grades and grade 3-4 by system organ class.
BENDAMUSTINE_ENTRIES = {
    "hematological":   (27.3+24.8+21.7+17.4+6.2, 23.0+11.8+2.5+14.3+6.2, 0.0),
    "gastrointestinal": (19.3+15.5+9.9,            0.6+1.2+1.2,           0.0),
    "constitutional":   (24.8+8.7+8.7+5.6+5.6,     1.9+0.0+1.2+0.0+0.0,   0.0),
    "allergic/infusion":( 5.0,                     1.2,                   0.0),
    "infection":        ( 6.8+6.2,                 8.0,                   0.0),  # 8% per text
    "metabolic":        ( 7.5,                     1.9,                   0.0),  # hyperuricaemia
    "cardiac/pulmonary":( 6.2,                     0.6,                   0.0),  # cough
    "dermatological":   ( 9.3+5.0,                 2.5+0.0,               0.0),
}
def bendamustine(split=0.5): return vec2(BENDAMUSTINE_ENTRIES, split)
BENDAMUSTINE = bendamustine()

# REAL: chlorambucil comparator, same table, n=151.
CHLORAMBUCIL_ENTRIES = {
    "hematological":   (13.9+20.5+13.9+3.3+0.7, 10.6+7.9+0.0+1.3+0.0, 0.0),
    "gastrointestinal": (13.9+6.6+4.0,            0.7+0.0+0.0,         0.0),
    "constitutional":   ( 5.3+4.6+4.6+1.3+3.3,    1.3+0.0+0.0+0.0+0.7, 0.0),
    "allergic/infusion":( 2.0,                    0.0,                 0.0),
    "infection":        ( 7.3+1.3,                3.0,                 0.0),
    "metabolic":        ( 1.3,                    0.0,                 0.0),
    "cardiac/pulmonary":( 4.6,                    0.7,                 0.0),
    "dermatological":   ( 4.6+2.6,                2.0+0.0,             0.0),
}
CHLORAMBUCIL = vec2(CHLORAMBUCIL_ENTRIES)


# ---------------------------------------------------------------- BTK inhibitors
# REAL, and head-to-head. Byrd et al., J Clin Oncol 2021;39:3441-52 (PMID 34310172,
# doi 10.1200/JCO.21.01210), ELEVATE-RR, Table 2 plus Tables S3 and S11 of the data
# supplement. Acalabrutinib n=266, ibrutinib n=263, safety population, previously
# treated CLL with del(17p) or del(11q), median exposure 38.3 and 35.5 months.
# Reported as any grade and grade 3 or higher, which is the vec2 format.
#
# THREE DECISIONS, each recorded because each could be made differently.
#
# 1. Bleeding terms (contusion, epistaxis) are counted as hematological. They are
#    manifestations of BTK-mediated platelet dysfunction, which is how bleeding risk
#    is managed clinically, and no bleeding system exists in SYSTEMS. A reader who
#    would place contusion under dermatological can move 18.3/0.4 for ibrutinib and
#    11.7/0.0 for acalabrutinib; it does not change either dose-limiting system.
#
# 2. Grade 3 or higher infection is taken from Table S11 (30.0% and 30.8%), NOT from
#    summing the Table 2 infection terms, which gives 12.2% and 14.6% because Table 2
#    prints only terms reaching 10% any grade or 5% grade 3. The any-grade infection
#    figure has no equivalent complete source and is therefore the Table 2 sum, a
#    LOWER BOUND. Understating grade 1-2 is the safe direction: it carries weight 1
#    against 5 and 20, and the understatement cannot create a dose-limiting system.
#
# 3. Grade 5 events are attributed by cause from Table S3, restricted to deaths within
#    30 days of last dose, which is the window the trial's own safety analysis uses:
#    25 deaths (9.5%) on ibrutinib and 17 (6.4%) on acalabrutinib. The attributions
#    below sum to 9.7% and 6.5%, reconciling with those totals to rounding. This
#    matters more than it looks. Fatal events on both arms are overwhelmingly
#    INFECTIOUS (5.7% and 4.5%), not cardiac (1.2% and 0.4%), so the weight-100 term
#    lands on infection. An earlier pass that lacked Tables S3 and S11 would have put
#    these agents' dose-limiting burden on the cardiac system, which is the clinically
#    famous answer and would have been reached for the wrong reason.
IBRUTINIB_ENTRIES = {
    # anemia, neutropenia, thrombocytopenia, contusion, epistaxis
    "hematological":    (18.6+24.7+13.3+18.3+10.6, 12.9+22.8+6.8+0.4+0.4,      0.0),
    # any-grade is a lower bound (see note 2); grade 3+ and grade 5 are complete
    "infection":         (24.7+16.3+8.7+10.3+13.7,  30.0,                       5.7),
    # diarrhoea, nausea, constipation, vomiting, dyspepsia; grade 5 ileus
    "gastrointestinal":  (46.0+18.6+14.1+13.7+12.2, 4.9+0.4+0.8+1.1+0.0,        0.4),
    # hypertension composite 23.2/9.1 from the Results text, not the Table 2 preferred
    # term alone (22.8/8.7), which excludes blood pressure increased; then atrial
    # fibrillation, cough, dyspnoea, peripheral edema. Grade 5: cardiac disorders 0.8,
    # sudden cardiac death 0.4, respiratory failure 0.4, circulatory collapse 0.4
    "cardiac/pulmonary": (23.2+15.6+21.3+8.7+14.4,  9.1+3.4+0.4+0.4+0.4,        2.0),
    "renal":             ( 0.0,                     0.0,                        0.4),
    "neuro/psychiatric": (20.2+9.9,                 0.0,                        0.0),
    "dermatological":    (12.5,                     0.0,                        0.0),
    # pyrexia, fatigue, arthralgia, myalgia, back pain, muscle spasms
    "constitutional":    (19.0+16.7+22.8+10.3+12.9+13.3, 0.8+0.0+0.8+0.4+0.8+0.8, 0.0),
    "metabolic":         ( 0.0,                     0.0,                        0.8),   # cachexia, TLS
    "secondary neoplasia":( 7.6,                    0.0,                        0.4),   # SPM excl NMSC
}
def ibrutinib(split=0.5): return vec2(IBRUTINIB_ENTRIES, split)
IBRUTINIB = ibrutinib()

ACALABRUTINIB_ENTRIES = {
    "hematological":    (21.8+21.1+15.0+11.7+7.1,  11.7+19.5+9.8+0.0+0.4,      0.0),
    "infection":         (26.7+17.7+12.8+10.9+8.3,  30.8,                       4.5),
    "gastrointestinal":  (34.6+17.7+11.7+10.5+3.8,  1.1+0.0+0.0+0.4+0.0,        0.0),
    # hypertension composite 9.4/4.1 from the Results text; grade 5 cardiorespiratory
    # arrest 0.4 and dyspnoea 0.4
    "cardiac/pulmonary": ( 9.4+9.0+28.9+13.9+9.8,   4.1+4.5+0.8+2.3+0.0,        0.8),
    "renal":             ( 0.0,                     0.0,                        0.4),
    "neuro/psychiatric": (34.6+10.5,                1.5+0.0,                    0.4),   # grade 5 CVA
    "dermatological":    ( 9.8,                     0.8,                        0.0),
    "constitutional":    (23.3+20.3+15.8+9.4+7.5+6.0, 3.0+3.4+0.0+0.8+0.0+0.0,  0.4),   # grade 5 pyrexia
    "secondary neoplasia":( 9.0,                    0.0,                        0.0),
}
def acalabrutinib(split=0.5): return vec2(ACALABRUTINIB_ENTRIES, split)
ACALABRUTINIB = acalabrutinib()

# ZANUBRUTINIB, DERIVED rather than read off, and weaker evidence than the two above.
# Brown et al., N Engl J Med 2023;388:319-32 (PMID 36511784, doi 10.1056/NEJMoa2211582),
# ALPINE, n=324 per arm. Its numbers cannot be used directly alongside ELEVATE-RR's for
# two reasons. ALPINE ran through the COVID-19 pandemic, and its infection and fatality
# signal is dominated by it: of 69 patients with a fatal adverse event, 44 died of
# infection, primarily COVID-19 related. And median exposure differs between its arms by
# 17% (28.4 against 24.3 months), which inflates the longer arm's event counts.
#
# Both trials contain an ibrutinib arm, so ibrutinib bridges them. Each system takes the
# WITHIN-ALPINE zanubrutinib-to-ibrutinib ratio applied to the ELEVATE-RR ibrutinib
# vector, which cancels trial-level effects, the pandemic among them, to first order.
# This is indirect comparison through a common comparator, the same device used for
# chlorambucil against bendamustine, and it is weaker than a direct reading.
ZANU_RATIO = {
    "hematological":     1.20,   # neutropenia, any grade 22.8/18.2 and grade 3+ 16.0/13.9
    "cardiac/pulmonary":  0.72,   # cardiac disorders, any grade, 21.3/29.6. LEAST SECURE
                                  # of these: atrial fibrillation runs with it (any grade
                                  # 5.2/13.3, grade 3+ 2.5/4.0) but hypertension runs
                                  # AGAINST it (grade 3+ 14.8/11.1), so the system's
                                  # component terms disagree in direction.
    "gastrointestinal":   0.66,   # diarrhoea, any grade 16.0/24.1
    "infection":          1.00,   # NO usable ratio: the arms' infection difference is
                                  # confounded by COVID-19 and by the exposure gap, and
                                  # the raw ratio (URTI 1.48, COVID-19 1.29) measures
                                  # those rather than the drug. Set to parity and said so.
}
ZANU_G5_RATIO = 0.92              # adverse-event deaths, 10.2% against 11.1%
def zanubrutinib(split=0.5):
    out = {}
    for s,(a,g34,g5) in IBRUTINIB_ENTRIES.items():
        r = ZANU_RATIO.get(s, 1.0)
        out[s] = (a*r, g34*r, g5*ZANU_G5_RATIO)
    return vec2(out, split)
ZANUBRUTINIB = zanubrutinib()
DERIVED = {"zanubrutinib"}        # not read from a table; see the note above

REAL_AGENTS = {"quercetin": QUERCETIN, "fludarabine": FLUDARABINE,
               "ibrutinib": IBRUTINIB, "acalabrutinib": ACALABRUTINIB,
               "zanubrutinib": ZANUBRUTINIB,
               "venetoclax": VENETOCLAX, "bendamustine": BENDAMUSTINE,
               "chlorambucil": CHLORAMBUCIL}
PROVISIONAL = set()        # nothing provisional remains

# REAL and FULLY GRADE-RESOLVED: venetoclax monotherapy, Stilgenbauer et al.,
# Lancet Oncol 2016;17:768-778 (PMID 27178240, doi 10.1016/S1470-2045(16)30019-5),
# Table 3, n=107, relapsed/refractory del(17p). Unlike Roberts, this table reports
# grades 1-2, 3, 4 and 5 separately, so no grade 3 vs 4 split has to be assumed.
# System organ class rows are used, never their subrows.
#
# Disease progression is EXCLUDED. The trial records it as a treatment-emergent
# event (malignant neoplasm progression 1/2/1/7), but counting a patient's
# leukemia killing them as drug toxicity would corrupt the measure. Only
# squamous cell carcinoma of skin, 2/2/0/0, is kept as a genuine second cancer.
VENETOCLAX_GR = vec({
    "hematological":     ( 8.0, 24.0, 29.0, 0.0),
    "infection":          (52.0, 13.0,  6.0, 1.0),
    "gastrointestinal":   (56.0,  7.0,  0.0, 0.0),
    "constitutional":     (51.0-0.0 + 23.0, 4.0+6.0, 1.0+1.0, 0.0),   # general + musculoskeletal, progression removed
    "cardiac/pulmonary":  ( 7.0+8.0,  4.0+7.0, 0.0, 1.0),             # cardiac + vascular
    "neuro/psychiatric":  (26.0,  3.0,  2.0, 1.0),
    "metabolic":          (34.0+2.0, 12.0+2.0, 2.0, 1.0),             # metabolism + hepatobiliary
    "secondary neoplasia":( 2.0,  2.0,  0.0, 0.0),                    # SCC skin only
})
# Investigations (laboratory findings) are omitted: they are measurements, not
# organ toxicity, and their constituents are already counted in other systems.

# ---------------------------------------------------- exposure and time base
# THE PROBLEM THIS FIXES. calib_weights.py derives the grade weights in W against
# five adjudicated trial preferences using burden PER TREATMENT-MONTH, following
# the ToxT argument (Thanarajasingam et al., Lancet Oncol 2016) that crude
# incidence misrepresents chronically administered agents; ELEVATE-RR and ALPINE
# are two of those five trials. The vectors above are crude incidences on no
# stated time base. The weights are therefore derived under one convention and
# applied under another. That was survivable when exposures ran from 5.5 to 19
# months. It is not survivable with a phase I agent dosed over three weeks sitting
# beside kinase inhibitors dosed for three years.
#
# Neither convention is correct alone. Crude incidence under-penalises
# short-exposure agents; per-month over-corrects when a fixed-duration regimen is
# set against a continuous one, as Section 8 already notes. Both are therefore
# reported, exactly as lambda is reported across a range, and the conclusions that
# count are the ones that hold under both.
EXPOSURE = {
  "quercetin":     dict(months=0.74, courses_per_patient=2.00,
      src="Ferry 1996 Table 2 at the recommended 1400 mg/m2: 13 patients, 26 courses, "
          "5 on 3-week and 8 on weekly intervals. Whole study is 1.06 months over 51 patients."),
  "fludarabine":   dict(months=5.52, courses_per_patient=6.0,
      src="Eichhorst 2006: median 6 courses, repeated every 28 days."),
  "bendamustine":  dict(months=5.52, courses_per_patient=6.0,
      src="Knauf 2009: median 6 cycles per patient, cycles repeated every 4 weeks."),
  "chlorambucil":  dict(months=5.52, courses_per_patient=6.0,
      src="Knauf 2009, same table and schedule as bendamustine."),
  "venetoclax":    dict(months=19.0, courses_per_patient=None,
      src="EMA Venclyxto assessment report 2016, study M12-175 (the Roberts 2016 cohort): "
          "median duration of exposure 19 months in the 400 mg cohort, n=67. The vector is "
          "built from the full n=116, for which no exposure figure is published; noted."),
  "ibrutinib":     dict(months=35.5, courses_per_patient=None,
      src="ELEVATE-RR, Byrd 2021: median treatment exposure 35.5 months."),
  "acalabrutinib": dict(months=38.3, courses_per_patient=None,
      src="ELEVATE-RR, Byrd 2021: median treatment exposure 38.3 months."),
  "zanubrutinib":  dict(months=28.4, courses_per_patient=None,
      src="ALPINE, Brown 2023: median treatment exposure 28.4 months."),
}

# Entries whose denominator is COURSES rather than patients. A per-course rate
# converts to a per-month rate by multiplying by courses per month; a per-patient
# rate converts by dividing by months on treatment. The two differ, and for
# quercetin they differ by a factor of two, so the distinction is not cosmetic.
PER_COURSE = {("quercetin", "gastrointestinal")}

_ENTRIES = {"quercetin": (QUERCETIN_ENTRIES, vec),
            "fludarabine": (FLUDARABINE_ENTRIES, vec3),
            "bendamustine": (BENDAMUSTINE_ENTRIES, vec2),
            "chlorambucil": (CHLORAMBUCIL_ENTRIES, vec2),
            "venetoclax": (VENETOCLAX_ENTRIES, vec2),
            "ibrutinib": (IBRUTINIB_ENTRIES, vec2),
            "acalabrutinib": (ACALABRUTINIB_ENTRIES, vec2)}

def per_month(name):
    """The agent's vector expressed per treatment-month rather than as crude incidence."""
    e = EXPOSURE[name]
    if name == "zanubrutinib":
        # derived from ibrutinib by the ALPINE ratios, so scale the derived vector
        base = {k: v for k, v in ZANUBRUTINIB.items()}
        return {k: v/e["months"] for k, v in base.items()}
    entries, ctor = _ENTRIES[name]
    out = {}
    for sysname, tup in entries.items():
        if (name, sysname) in PER_COURSE:
            fac = e["courses_per_patient"]/e["months"]      # courses per month
        else:
            fac = 1.0/e["months"]                           # per patient-month
        out[sysname] = tuple(x*fac for x in tup)
    return ctor(out)

REAL_AGENTS_PM = {n: per_month(n) for n in EXPOSURE}
