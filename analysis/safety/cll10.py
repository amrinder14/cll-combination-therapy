"""CLL10 (Eichhorst et al., Lancet Oncol 2016;17:928-942), Table 4.
Counts of patients by worst CTCAE grade. Top-level categories only, to avoid
double counting the hematological and infection subrows."""
N = {"all":{"FCR":279,"BR":278}, "le65":{"FCR":193,"BR":171}, "gt65":{"FCR":86,"BR":107}}

# category: {stratum: {arm: (G1_2, G3, G4, G5)}}
AE = {
"hematological":   {"all":{"FCR":(3,60,193,0), "BR":(4,79,109,0)},
                     "le65":{"FCR":(3,44,129,0),"BR":(1,45,66,0)},
                     "gt65":{"FCR":(0,16,64,0), "BR":(3,34,43,0)}},
"infections":       {"all":{"FCR":(103,97,8,6), "BR":(114,61,6,7)},
                     "le65":{"FCR":(77,60,7,3), "BR":(69,43,3,1)},
                     "gt65":{"FCR":(26,37,1,3), "BR":(45,18,3,6)}},
"secondary neoplasia":{"all":{"FCR":(1,7,9,4),  "BR":(6,3,3,3)},
                     "le65":{"FCR":(0,4,4,1),   "BR":(0,4,2,1)},
                     "gt65":{"FCR":(1,3,5,3),   "BR":(2,2,1,2)}},
"allergic":         {"all":{"FCR":(8,12,3,0),   "BR":(12,21,6,0)},
                     "le65":{"FCR":(8,9,2,0),   "BR":(9,12,3,0)},
                     "gt65":{"FCR":(0,3,1,0),   "BR":(3,9,3,0)}},
"cardiac/pulmonary":{"all":{"FCR":(11,19,5,2),  "BR":(12,16,6,4)},
                     "le65":{"FCR":(8,11,3,1),  "BR":(4,10,3,1)},
                     "gt65":{"FCR":(3,8,2,1),   "BR":(8,6,1,3)}},
"gastrointestinal": {"all":{"FCR":(20,19,2,0),  "BR":(15,16,2,0)},
                     "le65":{"FCR":(15,17,1,0), "BR":(10,12,1,0)},
                     "gt65":{"FCR":(5,2,2,1),   "BR":(5,4,1,0)}},
"neuro/psychiatric":{"all":{"FCR":(12,10,2,0),  "BR":(13,8,3,0)},
                     "le65":{"FCR":(7,6,2,0),   "BR":(4,4,3,0)},
                     "gt65":{"FCR":(5,4,0,0),   "BR":(9,4,0,0)}},
"skin":             {"all":{"FCR":(28,8,0,0),   "BR":(25,9,1,0)},
                     "le65":{"FCR":(18,6,0,0),  "BR":(14,6,1,0)},
                     "gt65":{"FCR":(5,2,0,0),   "BR":(11,3,0,0)}},
"pyrexia":          {"all":{"FCR":(16,1,0,0),   "BR":(15,6,0,0)},
                     "le65":{"FCR":(9,1,0,0),   "BR":(11,3,0,0)},
                     "gt65":{"FCR":(7,0,0,0),   "BR":(4,3,0,0)}},
"renal":            {"all":{"FCR":(3,7,2,0),    "BR":(3,2,0,0)},
                     "le65":{"FCR":(3,5,0,0),   "BR":(1,0,0,0)},
                     "gt65":{"FCR":(0,2,2,0),   "BR":(2,2,0,0)}},
"fatigue":          {"all":{"FCR":(6,2,0,0),    "BR":(3,2,0,0)},
                     "le65":{"FCR":(5,0,0,0),   "BR":(2,1,0,0)},
                     "gt65":{"FCR":(1,2,0,0),   "BR":(1,1,0,0)}},
"arthritis":        {"all":{"FCR":(7,0,1,0),    "BR":(7,1,1,0)},
                     "le65":{"FCR":(5,0,1,0),   "BR":(4,2,1,0)},
                     "gt65":{"FCR":(2,0,0,0),   "BR":(3,0,1,0)}},
"trauma/orthopaedic":{"all":{"FCR":(5,7,0,0),   "BR":(6,8,0,0)},
                     "le65":{"FCR":(5,3,0,0),   "BR":(4,5,0,0)},
                     "gt65":{"FCR":(0,4,0,0),   "BR":(2,3,1,0)}},
"lab abnormalities":{"all":{"FCR":(5,7,0,0),    "BR":(6,8,0,0)},
                     "le65":{"FCR":(2,0,0,0),   "BR":(2,1,0,0)},
                     "gt65":{"FCR":(0,0,1,0),   "BR":(0,2,0,0)}},
"urticaria":        {"all":{"FCR":(1,0,0,0),    "BR":(2,3,0,0)},
                     "le65":{"FCR":(1,0,0,0),   "BR":(1,3,0,0)},
                     "gt65":{"FCR":(0,0,0,0),   "BR":(0,0,0,0)}},
"other":            {"all":{"FCR":(25,12,0,0),  "BR":(18,16,2,0)},
                     "le65":{"FCR":(19,8,0,0),  "BR":(8,9,1,0)},
                     "gt65":{"FCR":(6,4,2,0),   "BR":(11,7,1,0)}},
}
W = {"G12":1.0,"G3":5.0,"G4":10.0,"G5":100.0}
def burden(arm,stratum,w=W):
    n=N[stratum][arm]; tot=0.0; parts=[]
    for cat,d in AE.items():
        a,b,c,e = d[stratum][arm]
        s = (a*w["G12"]+b*w["G3"]+c*w["G4"]+e*w["G5"])/n*100
        tot+=s; parts.append((cat,s))
    return tot, sorted(parts,key=lambda x:-x[1])

# efficacy: complete response rate (Table 3), available for both strata
CR = {"all":{"FCR":112/282,"BR":86/279},
      "le65":{"FCR":81/196,"BR":51/171},
      "gt65":{"FCR":31/86, "BR":35/108}}
PFS = {"all":{"FCR":55.2,"BR":41.7},"le65":{"FCR":53.6,"BR":38.5},
       "gt65":{"FCR":None,"BR":48.5}}

print("CLL10: CTCAE-weighted AE burden  (G1-2=1, G3=5, G4=10, G5=100; per 100 patients)\n")
print(f"{'stratum':8}{'arm':5}{'burden':>9}{'CR rate':>9}{'index':>9}   median PFS")
for st,lab in (("all","all"),("le65","<=65"),("gt65",">65")):
    for arm in ("FCR","BR"):
        b,_=burden(arm,st); cr=CR[st][arm]; p=PFS[st][arm]
        pt = f"{p:.1f} mo" if p else "not reached"
        print(f"{lab:8}{arm:5}{b:9.0f}{cr:9.3f}{cr/b*1000:9.2f}   {pt}")
    bf,_=burden("FCR",st); bb,_=burden("BR",st)
    iF=CR[st]["FCR"]/bf; iB=CR[st]["BR"]/bb
    win = "FCR" if iF>iB else "BR"
    print(f"{'':8}{'-> index favors':24}{win}   (ratio {max(iF,iB)/min(iF,iB):.2f})\n")

print("Top burden contributors, all patients:")
for arm in ("FCR","BR"):
    _,p=burden(arm,"all")
    print(f"  {arm}: " + ", ".join(f"{c} {s:.0f}" for c,s in p[:4]))
