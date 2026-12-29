"""Bilan d'une carte routée : longueur, vias, largeur par net sensible, résistance estimée, et longueur des mesures qui passent près d'un net qui découpe. bilan_routage.py [carte]"""
import pcbnew, collections, sys, math
sys.stdout.reconfigure(encoding="utf-8"); b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else "../kicad/carte_analogique.kicad_pcb"); m = pcbnew.ToMM
N = collections.defaultdict(lambda: [0, 0, collections.Counter(), collections.Counter()]); segs = []
for t in b.GetTracks():
    n = t.GetNetname().rsplit("/", 1)[-1]
    if t.GetClass() == "PCB_VIA": N[n][1] += 1; continue
    l = m(t.GetLength()); w = round(m(t.GetWidth()), 2); N[n][0] += l; N[n][2][w] += l; N[n][3][b.GetLayerName(t.GetLayer())] += l
    segs.append((n, t.GetLayer(), (m(t.GetStart().x), m(t.GetStart().y)), (m(t.GetEnd().x), m(t.GetEnd().y))))
GR = {"grilles": "BB1_GHA BB1_GLA BB1_GHB BB1_GLB BB1_LIA BB1_LIB BB1_HIA BB1_HIB", "puissance": "BB1_EXT BB1_EXT_P BB1_FM BB1_EXT_S BB1_VIN BB1_SWA BB1_SWB BB1_VOUT BB1_SH", "alimentation": "VBUS_USR VBUS_DBG +5V +3V3 +3V3A VREF",
      "mesures": "BB1_IP BB1_IM BB1_IL BB1_VIN_S BB1_VOUT_S AIN1 AIN2", "USB": "USB_G4_D+ USB_G4_D- USB_F1_D+ USB_F1_D- F1_DP F1_DM", "horloges": "G4_OSC_IN G4_OSC_OUT F1_OSC_IN F1_OSC_OUT"}
for g, ns in GR.items():
    print("==", g)
    for n in ns.split():
        if n in N: l, v, w, c = N[n]; print(f"  {n:11} {l:5.1f} mm, {v:2} vias, largeurs {dict((a, round(z, 1)) for a, z in sorted(w.items()))}, {dict((a, round(z)) for a, z in c.items())}, {sum(.0175/.035*z/a for a, z in w.items()):.0f} mohm bout à bout")
        else: print(f"  {n:11} plan ou zone seulement")
def ech(a, c, pas=.25): k = max(1, int(math.dist(a, c)/pas)); return [(a[0]+(c[0]-a[0])*i/k, a[1]+(c[1]-a[1])*i/k) for i in range(k+1)]
bruit = [(l, p, n) for n, l, a, c in segs if any(n.startswith("BB1_"+k) for k in ("SW", "GH", "GL", "X", "O")) or n.startswith("SPK") for p in ech(a, c)]
for z in b.Zones():
    n = z.GetNetname().rsplit("/", 1)[-1]
    if n in ("BB1_SWA", "BB1_SWB"): print("zone", n, [b.GetLayerName(l) for l in z.GetLayerSet().Seq()], round(z.GetFilledArea()/1e12, 1), "mm2")
print("== mesures à moins de 0,6 mm d'un net qui découpe, même couche")
for n, l, a, c in segs:
    if n in GR["mesures"].split()+["VREF", "+3V3A"]:
        q = [(math.dist(p, r), k) for p in ech(a, c) for L, r, k in bruit if L == l and abs(r[0]-p[0]) < .6 and abs(r[1]-p[1]) < .6]
        if q: d, k = min(q); print(f"  {n} / {k} : {d:.2f} mm entre axes, {b.GetLayerName(l)} vers {a[0]:.0f},{a[1]:.0f}, segment de {math.dist(a, c):.1f} mm")
W = collections.Counter(w for n in N for w in N[n][2]); print("largeurs utilisées", dict(sorted(W.items())), "| vias", sum(v[1] for v in N.values()), "| perçages", dict(collections.Counter((m(t.GetWidth(pcbnew.F_Cu)), m(t.GetDrillValue())) for t in b.GetTracks() if t.GetClass() == "PCB_VIA")))
