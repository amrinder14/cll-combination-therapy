"""Quercetin AE burden from Ferry et al., Clin Cancer Res 1996;2(4):659-68 (PMID 9816216).
51 patients, i.v. bolus, 60-2000 mg/m2. DLT nephrotoxicity at 1700. Recommended dose 1400 mg/m2.
Grades below are at the RECOMMENDED dose, pooling the 3-week and weekly schedules."""
W = {"G12":1.0,"G3":5.0,"G4":20.0,"G5":100.0}   # calibrated weights from the five-trial fit

# Table 4, nephrotoxicity at 1400 mg/m2: 3-week n=4 (G0 3, G1 1); weekly n=6 (G0 3, G1 1, G2 1, G4 1)
# pooled n=10 -> G1 2, G2 1, G3 0, G4 1
# Table 3, emesis at 1400: no antiemetic n=5 (G0 4, G1 1); with antiemetic n=15 (G0 6, G1 4, G2 2, G3 2, G4 1)
# pooled n=20 -> G1 5, G2 2, G3 2, G4 1
AE = {   # category: (G1-2 %, G3 %, G4 %, G5 %)
 "renal":            (30.0, 0.0, 10.0, 0.0),
 "emesis":           (35.0,10.0,  5.0, 0.0),
 "cardiovascular":   ( 0.0, 2.0,  0.0, 3.9),   # 3 events/51; 1 grade 3, 2 deaths
 "injection pain / flushing": (60.0, 0.0, 0.0, 0.0),
 "hematological":   ( 0.0, 0.0,  0.0, 0.0),   # explicitly absent: no myelosuppression
 "infection":        ( 0.0, 0.0,  0.0, 0.0),   # none reported
 "mucositis / alopecia / neurological": (0.0,0.0,0.0,0.0),  # explicitly absent
}
def burden(ae,w=W):
    return sum(a*w["G12"]+b*w["G3"]+c*w["G4"]+d*w["G5"] for a,b,c,d in ae.values())
B_Q = burden(AE)
print("QUERCETIN, i.v. bolus at the recommended 1400 mg/m2 (Ferry 1996)")
for k,(a,b,c,d) in AE.items():
    s=a*W["G12"]+b*W["G3"]+c*W["G4"]+d*W["G5"]
    if s: print(f"   {k:34s}{s:8.0f}")
print(f"   {'TOTAL':34s}{B_Q:8.0f}      (my earlier placeholder was 60)")
print()
print("   Driven by: grade 4 nephrotoxicity (200) and two deaths among 51 patients (390).")
print("   ABSENT: myelosuppression, any hematological toxicity, infection, mucositis,")
print("   alopecia, neurological toxicity. Renal toxicity was abrogated by i.v. hydration.")
print()

# Recompute the therapeutic index table with the real quercetin burden
EFF = {"ibrutinib + venetoclax":0.234, "quercetin + venetoclax":0.161,
       "fludarabine + venetoclax":0.372, "quercetin + fludarabine":0.278}
BUR = {"ibrutinib":1689.0, "venetoclax":420.0, "fludarabine":780.0, "quercetin":B_Q}
print(f"{'combination':30s}{'killed':>8}{'burden':>9}{'index':>8}   vs placeholder")
old={"ibrutinib + venetoclax":0.11,"quercetin + venetoclax":0.34,
     "fludarabine + venetoclax":0.31,"quercetin + fludarabine":0.33}
rows=[]
for name,e in EFF.items():
    a,b=name.split(" + "); bu=BUR[a]+BUR[b]; rows.append((e/bu*1000,name,e,bu))
for idx,name,e,bu in sorted(rows,reverse=True):
    print(f"{name:30s}{e:8.3f}{bu:9.0f}{idx:8.2f}   was {old[name]:.2f}")
print()
print("Non-overlapping toxicity, quercetin vs fludarabine (both at recommended dose):")
print("   fludarabine: dominated by myelosuppression and infection")
print("   quercetin:   zero hematological burden; renal and emetic instead")
print("   The pair shares no dose-limiting organ, which is the formal condition for")
print("   combining at full single-agent doses rather than reducing both.")
