# -*- coding: utf-8 -*-
"""Panel specifications for every calibration trial, and the published values
each extraction is checked against.

Two boxes are carried per trial, not one. The calibration box is the window the
printed axis labels are read from; the data box is the window the curve's line
work is read from. An earlier version used a single box and that is what
clipped the curves: a box tight enough to isolate the axis labels of one panel
also cut the curve short, and the extraction then returned whatever part of the
curve happened to fall inside it without complaining.

Every box here was derived from the figure's own geometry, by listing the
coloured path objects and the positions of the printed labels, rather than set
by eye.

ALPINE was previously recorded here as unrecoverable, on the grounds that its
panel is a raster image. That was wrong. ALPINE draws each curve as a thin
FILLED polygon with no stroke, which makes the arms invisible to a reader that
looks only at stroking colours, and the conclusion drawn from that silence was
that there was nothing vector to find. Its arms separate cleanly by fill
colour, so it is included.
"""
import os as _os
# Same rule as kmlib: the reader supplies the PDFs, CLL_TRIAL_PDFS says where.
_PDFDIR = _os.environ.get("CLL_TRIAL_PDFS",
                          _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "trials"))
BASE_CLL10 = _os.path.join(_PDFDIR, "cll10.pdf")
CLL8 = ("4fa07378-Paper_-_Addition_of_rituximab_to_fludarabine_and_cyclophosphamide_"
        "in_patients_with_chronic_lymphocytic_leukaemia-_a_randomised_open-label_"
        "phase_3_trial_Lancet_2010_1809_with_supp.pdf")
CLL14 = ("5c399c54-Paper_-_Venetoclax_and_Obinutuzumab_in_Patients_with_CLL_and_"
         "Coexisting_Conditions_NEJM_2019_818_with_supp.pdf")
ERR = ("219cdc8c-Paper_-_Acalabrutinib_Versus_Ibrutinib_in_Previously_Treated_"
       "Chronic_Lymphocytic_Leukemia-_Results_of_the_First_Randomized_Phase_III_"
       "Trial_J_Clin_Oncol_2021_648_with_supp.pdf")
GLOW = ("c170ed51-Paper_-_Fixed-Duration_Ibrutinib-Venetoclax_in_Patients_with_"
        "Chronic_Lymphocytic_Leukemia_and_Comorbidities_NEJM_Evid_2022_236.pdf")
ALPINE = ('7d6dc5e6-Paper_-_Zanubrutinib_or_Ibrutinib_in_Relapsed_or_Refractory_Chronic_Lymphocytic_Leukemia_NEJM_2023_494.pdf')
MURANO = ("bdc37f64-Paper_-_Venetoclax_Rituximab_in_Relapsed_or_Refractory_"
          "Chronic_Lymphocytic_Leukemia_NEJM_2018_871.pdf")

LANCET_A = (0.59, 0.0, 1.0, 0.07)      # Lancet house pair, used by CLL8 and CLL10
LANCET_B = (1.0, 0.69, 0.0, 0.09)

SPECS = {
 # Eichhorst et al., Lancet Oncol 2016;17:928-42. Figure 2B, progression-free
 # survival by age stratum: the panel the grade weights are identified from.
 "CLL10": dict(
    pdf=BASE_CLL10, page=5,
    calib=(318.0, 560.0, 312.0, 448.0), data=(310.0, 562.0, 308.0, 450.0),
    xband=16.0,
    arms={"FCR <=65": LANCET_B, "FCR >65": LANCET_A,
          "BR <=65": (0.37, 1.0, 0.0, 0.26), "BR >65": (0.0, 1.0, 0.63, 0.29)},
    horizon=60.0,
    expect={"FCR <=65": dict(median=53.6, at=None),
            "BR <=65":  dict(median=38.5, at=None),
            "FCR >65":  dict(median=None, at=None),
            "BR >65":   dict(median=48.5, at=None)}),

 # Hallek et al., Lancet 2010;376:1164-74. Figure 2A.
 "CLL8": dict(
    pdf=CLL8, page=4,
    calib=(101.0, 318.0, 461.0, 650.0), data=(96.0, 320.0, 420.0, 660.0),
    arms={"FCR": LANCET_A, "FC": LANCET_B},
    horizon=60.0,
    expect={"FCR": dict(median=51.8, at=(36, 65.0)),
            "FC":  dict(median=32.8, at=(36, 45.0))}),

 # Fischer et al., NEJM 2019;380:2225-36. Figure 2A. Both arms are black; the
 # venetoclax arm is drawn at full tint and the chlorambucil arm at 40%.
 "CLL14": dict(
    pdf=CLL14, page=6,
    calib=(371.0, 521.0, 548.0, 680.0), data=(368.0, 524.0, 546.0, 682.0),
    arms={"venetoclax-obinutuzumab": dict(colour=(0.0, 0.0, 0.0, 1.0), lw=0.5),
          "chlorambucil-obinutuzumab": dict(colour=(0.0, 0.0, 0.0, 0.4), lw=0.5)},
    horizon=36.0,
    expect={"venetoclax-obinutuzumab":   dict(median=None, at=(24, 88.2)),
            "chlorambucil-obinutuzumab": dict(median=None, at=(24, 64.1))}),

 # Byrd et al., J Clin Oncol 2021;39:3441-52. Panel A of three; B is overall
 # and C event-free survival, both in the same house colours.
 "ELEVATE-RR": dict(
    pdf=ERR, page=5,
    calib=(79.5, 282.7, 621.0, 714.2), data=(78.0, 281.0, 625.0, 719.0),
    arms={"acalabrutinib": (0.0, 0.43922, 0.66667),
          "ibrutinib":     (0.78824, 0.05098, 0.10588)},
    horizon=48.0,
    expect={"acalabrutinib": dict(median=38.4, at=None),
            "ibrutinib":     dict(median=38.4, at=None)}),

 # Brown et al., NEJM 2023;388:319-32. Curves are filled polygons, and the
 # paler fills of the same hue are the confidence bands, not the curves.
 "ALPINE": dict(
    pdf=ALPINE, page=7,
    calib=(170.0, 472.0, 552.0, 682.0), data=(162.0, 474.0, 548.0, 684.0),
    # The arms were first entered the other way round. Neither curve is
    # labelled in the panel and the two fills are equally plausible, so the
    # assignment is settled by the 24-month rates the figure itself prints:
    # 78.4% for zanubrutinib and 65.9% for ibrutinib.
    arms={"zanubrutinib": dict(colour=(0.0, 0.75, 0.75, 0.2),
                               key="non_stroking_color"),
          "ibrutinib":    dict(colour=(0.85, 0.5, 0.0, 0.0),
                               key="non_stroking_color")},
    horizon=24.0,
    expect={"zanubrutinib": dict(median=None, at=(24, 78.4)),
            "ibrutinib":    dict(median=None, at=(24, 65.9))}),

 # Kater et al., NEJM Evid 2022;1(7). Upper panel, by independent review.
 # This trial was briefly held to 24 months on the view that its tail was badly
 # recovered: the ibrutinib-venetoclax arm reads 75.5% at 30 months against the
 # 80.5% the Results section states. Rendering the panel settled it the other
 # way. The published curve does sit at about 75.5% at the right-hand edge, and
 # the quoted 80.5% is the estimate just before the final event at 29.6 months.
 # The extraction was right and the text comparison was being read as though a
 # stated landmark and the value after the last drop were the same number. The
 # lesson is kept here because it nearly removed a correct curve: a disagreement
 # with a number in the prose is checked against the figure before the
 # extraction is blamed.
 "GLOW": dict(
    pdf=GLOW, page=5,
    calib=(225.0, 495.0, 560.0, 745.0), data=(222.0, 500.0, 558.0, 748.0),
    arms={"ibrutinib-venetoclax":      (0.20205, 0.4217, 0.50736),
          "chlorambucil-obinutuzumab": (0.7825, 0.32809, 0.23292)},
    horizon=30.0,
    # 24-month rates printed in the paper's own Results, added after the first
    # pass left this trial with only a median to check and its tail 5 points
    # adrift at 30 months.
    expect={"ibrutinib-venetoclax":      dict(median=None, at=(24, 84.4)),
            "chlorambucil-obinutuzumab": dict(median=21.0, at=(24, 44.1))}),

 # Seymour et al., NEJM 2018;378:1107-20. Panel A.
 "MURANO": dict(
    pdf=MURANO, page=5,
    calib=(216.0, 492.0, 528.0, 680.0), data=(212.0, 494.0, 522.0, 682.0),
    arms={"venetoclax-rituximab":     (0.75, 0.0, 0.8, 0.35),
          "bendamustine-rituximab":   (0.65, 0.4, 0.0, 0.02)},
    horizon=24.0,
    expect={"venetoclax-rituximab":   dict(median=None, at=(24, 84.9)),
            "bendamustine-rituximab": dict(median=17.0, at=(24, 36.3))}),
}
