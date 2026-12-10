"""Read the CLL10 progression-free survival curves straight out of the PDF.

The Lancet figure is vector, not raster, so the Kaplan-Meier step functions are
stored as line segments and can be recovered exactly. This avoids pixel
digitisation and the error that comes with it.
"""
import pdfplumber, json, os
# The reader supplies the trial PDFs; CLL_TRIAL_PDFS says where they are.
_CLL10 = os.path.join(os.environ.get("CLL_TRIAL_PDFS",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "trials")), "cll10.pdf")
PAGE = 5
PANELS = {   # panel: (x-axis y, y-axis span low, high)
    "A": (506.61, 503.44, 636.92),
    "B": (316.14, 312.96, 446.44),
    "C": (109.81, 106.63, 240.12),
}
def calib(p, ylo, yhi, yax):
    blk=[L for L in p.lines if L.get("stroking_color")==(0.0,0.0,0.0,1.0)]
    xt=sorted(L["x0"] for L in blk if abs(L["x0"]-L["x1"])<0.5
              and yax-11<L["y1"]<yax+2 and L["y1"]-L["y0"]<8)
    yt=sorted(L["y0"] for L in blk if abs(L["y0"]-L["y1"])<0.5
              and L["x1"]<318 and L["x1"]-L["x0"]<8 and ylo-4<L["y0"]<yhi+4)
    dx=(xt[-1]-xt[0])/(len(xt)-1); x0=xt[0]-dx          # months per tick = 12
    dy=(yt[-1]-yt[0])/(len(yt)-1); y0=yt[0]-dy          # percent per tick = 20
    return (lambda x: (x-x0)/dx*12.0), (lambda y: (y-y0)/dy*20.0), (x0,dx,y0,dy)

def curves(panel="B"):
    p=pdfplumber.open(_CLL10).pages[PAGE]
    yax,ylo,yhi = PANELS[panel]
    t_of,s_of,cal = calib(p,ylo,yhi,yax)
    out={}
    for L in p.lines:
        c=L.get("stroking_color")
        if c==(0.0,0.0,0.0,1.0) or c is None: continue
        if not (ylo-2 <= L["y0"] <= yhi+2 and ylo-2 <= L["y1"] <= yhi+2): continue
        if not (313 <= L["x0"] <= 560): continue
        out.setdefault(c,[]).append(L)
    steps={}
    for c,segs in out.items():
        pts=set()
        for L in segs:
            pts.add((round(t_of(L["x0"]),4), round(s_of(L["y0"]),4)))
            pts.add((round(t_of(L["x1"]),4), round(s_of(L["y1"]),4)))
        pts=sorted(pts)
        # collapse the vertical risers: keep the LOWEST survival at each time
        mono={}
        for t,s in pts: mono[t]=min(s,mono.get(t,1e9))
        seq=sorted(mono.items())
        # A survival curve cannot rise. Anything that does is not curve: the panel
        # also contains legend swatches in these colours, and their segments fall
        # inside the plot box. Enforce monotonicity to drop them. Without this the
        # area under the curve, and so RMST, is inflated by the swatch.
        out=[]; lo=1e9
        for t,v in seq:
            if v<=lo+1e-9: lo=min(lo,v); out.append((t,lo))
        steps[c]=out
    return steps,cal

if __name__=="__main__":
    steps,cal=curves("B")
    print("panel B calibration: x0=%.2f dx=%.2f  y0=%.2f dy=%.2f"%cal)
    for c,pts in sorted(steps.items(), key=lambda kv:-len(kv[1])):
        t0,s0=pts[0]; tE,sE=pts[-1]
        print("\ncolour %s : %d step points" % (str(c), len(pts)))
        print("   starts (%.2f mo, %.1f%%)   ends (%.2f mo, %.1f%%)"%(t0,s0,tE,sE))
        print("   at 12/24/36/48 mo: " + "  ".join(
            "%.1f%%"%max([s for t,s in pts if t<=T], default=float('nan')) for T in (12,24,36,48)))
