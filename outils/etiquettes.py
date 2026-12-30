"""Écrit la référence de chaque pièce sur la sérigraphie, une fois la carte routée (Python de KiCad) : etiquettes.py carte.kicad_pcb. Évite pastilles, trous, corps des pièces voisines, traits et textes ; déplace un nom déjà posé s'il bloque une autre pièce."""
import pcbnew, sys, math, random, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); F = sys.argv[1]; b = pcbnew.LoadBoard(F); m = pcbnew.ToMM; mm = pcbnew.FromMM; OX, OY = 98.5, 73; L, H, P = (*(round(m(v)) for v in (b.GetBoardEdgesBoundingBox().GetWidth(), b.GetBoardEdgesBoundingBox().GetHeight())), .05); NX, NY = int(L/P), int(H/P)
NOMMES = {"SW101", "SW102", "SW103", "D1", "D101", "D102", "D201", "D202"}   # boutons et LED : leur fonction est déjà écrite
occ = np.zeros((NY, NX), bool)
def bloque(x0, y0, x1, y1): occ[max(0, int(y0/P)):max(0, math.ceil(y1/P)), max(0, int(x0/P)):max(0, math.ceil(x1/P))] = True
def bb(q, g=0): r = q.GetBoundingBox(); return m(r.GetLeft())-OX-g, m(r.GetTop())-OY-g, m(r.GetRight())-OX+g, m(r.GetBottom())-OY+g
occ[:int(1/P)] = occ[-int(1/P):] = True; occ[:, :int(1/P)] = occ[:, -int(1/P):] = True
corps = {}; aplacer = {}
def trace(s):   # points le long d'un trait de sérigraphie
    w = m(s.GetWidth())/2+.1; k = s.GetShape(); V = lambda p: (m(p.x)-OX, m(p.y)-OY)
    if k in (pcbnew.SHAPE_T_SEGMENT,): S = [(V(s.GetStart()), V(s.GetEnd()))]
    elif k == pcbnew.SHAPE_T_CIRCLE: c, r = V(s.GetCenter()), m(s.GetRadius()); q = [(c[0]+r*math.cos(a/16*math.pi), c[1]+r*math.sin(a/16*math.pi)) for a in range(33)]; S = list(zip(q, q[1:]))
    elif k == pcbnew.SHAPE_T_ARC: q = [V(s.GetStart()), V(s.GetArcMid()), V(s.GetEnd())]; S = list(zip(q, q[1:]))
    else: bloque(*bb(s, .1)) if k == pcbnew.SHAPE_T_POLY else None; x0, y0, x1, y1 = bb(s); S = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for (x0, y0), (x1, y1) in S:
        n = max(1, int(math.hypot(x1-x0, y1-y0)/.1))
        for i in range(n+1): x, y = x0+(x1-x0)*i/n, y0+(y1-y0)*i/n; bloque(x-w, y-w, x+w, y+w)
for f in b.GetFootprints():
    r = f.GetReference()
    for q in f.Pads():
        if q.IsOnLayer(pcbnew.F_Cu): bloque(*bb(q, .12))
    for g in f.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS: trace(g) if isinstance(g, pcbnew.PCB_SHAPE) else bloque(*bb(g, .05)) if g.IsVisible() else None
    if f.Value().IsVisible() and f.Value().GetLayer() == pcbnew.F_SilkS: bloque(*bb(f.Value(), .05))
    fab = [bb(g) for g in f.GraphicalItems() if isinstance(g, pcbnew.PCB_SHAPE) and g.GetLayer() == pcbnew.F_Fab] or [bb(q) for q in f.Pads()]
    if r in ("J301", "J302"): fab = [bb(g) for g in f.GraphicalItems() if isinstance(g, pcbnew.PCB_SHAPE) and g.GetLayer() == pcbnew.F_SilkS]   # borniers : leur corps cache tout le cadre
    pads = [bb(q) for q in f.Pads()]; c = [min(x[0] for x in fab), min(x[1] for x in fab), max(x[2] for x in fab), max(x[3] for x in fab)]; e = fab+pads
    corps[r] = [min(x[0] for x in e), min(x[1] for x in e), max(x[2] for x in e), max(x[3] for x in e)]
    if r != "MK501" and r[:2] != "NT" and r[0] != "H" and r[:2] != "TP": bloque(*c)
    if r[0] != "H" and r[:2] not in ("NT", "TP") and r not in NOMMES: aplacer[r] = f
def ecris(t, x, y, h, a=0):
    q = pcbnew.PCB_TEXT(b); q.SetText(t); q.SetLayer(pcbnew.F_SilkS); q.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); q.SetTextThickness(mm(.15)); q.SetTextAngleDegrees(a); q.SetPosition(pcbnew.VECTOR2I(mm(x+OX), mm(y+OY))); b.Add(q)
if not any(isinstance(g, pcbnew.PCB_TEXT) and g.GetText() == "G474" and g.GetLayer() == pcbnew.F_SilkS for g in b.GetDrawings()):   # quelle puce est derrière J202 et J203, et le nom des broches entre les deux
    p2, p3 = ({q.GetNumber(): bb(q) for q in b.FindFootprintByReference(r).Pads()} for r in ("J202", "J203")); xm = (p2["1"][2]+p3["1"][0])/2
    for n, t in zip("1234", ("3V3", "CLK", "GND", "DIO")): ecris(t, xm+.27, (p2[n][1]+p2[n][3])/2, .7, 90)
    [ecris(t, (q["1"][0]+q["1"][2])/2, p3["1"][1]-.92, .6) for t, q in (("F103", p2), ("G474", p3))]
for g in b.GetDrawings():
    if g.GetLayer() == pcbnew.F_SilkS: trace(g) if isinstance(g, pcbnew.PCB_SHAPE) else bloque(*bb(g, .05))
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA": x, y = m(t.GetPosition().x)-OX, m(t.GetPosition().y)-OY; bloque(x-.2, y-.2, x+.2, y+.2)
S = np.pad(occ.cumsum(0).cumsum(1), ((1, 0), (1, 0))); R = [(r, c) for r, c in corps.items() if r[0] != "H" and r[:2] != "NT"]
ecart = lambda u, c: math.hypot(max(c[0]-u[2], u[0]-c[2], 0), max(c[1]-u[3], u[1]-c[3], 0))
def candidats(r, f):
    t = f.Reference(); t.SetVisible(True); t.SetLayer(pcbnew.F_SilkS); t.SetKeepUpright(True); c = corps[r]; out = []
    for h, e in ((.8, .153), (.7, .153), (.6, .153)):   # trait minimal de JLCPCB
        t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(e)); t.SetTextAngleDegrees(0); u = bb(t); lx, ly = (u[2]-u[0])/2, (u[3]-u[1])/2*.86
        for a, w, v in ((0, lx, ly), (90, ly, lx)):
            for x in np.arange(c[0]-w-1.3, c[2]+w+1.31, .1):
                for y in np.arange(c[1]-v-1.3, c[3]+v+1.31, .1):
                    i0, i1, j0, j1 = int((x-w)/P), int((x+w)/P)+1, int((y-v)/P), int((y+v)/P)+1
                    if i0 < 0 or j0 < 0 or i1 > NX or j1 > NY or S[j1, i1]-S[j0, i1]-S[j1, i0]+S[j0, i0]: continue
                    q = (x-w, y-v, x+w, y+v); d = ecart(q, c); 
                    if d > 1.3: continue
                    au = min((ecart(q, k) for s, k in R if s != r and abs(k[0]-x) < 12 and abs(k[1]-y) < 12), default=9); milieu = min(abs(x-(c[0]+c[2])/2), abs(y-(c[1]+c[3])/2))
                    out.append((d+.15*milieu+(.5+d-au if au < d+.05 else 0)+(.8-h)*6+(a > 0)*.15, q, h, e, a, x, y))
    out.sort(key=lambda o: o[0]); return out[:400]
C = {r: candidats(r, f) for r, f in aplacer.items()}; random.seed(1); pose = {}; file = sorted(C, key=lambda r: len(C[r])); poids = {r: 1 for r in C}; vide = [r for r in C if not C[r]]; file = [r for r in file if C[r]]
croise = lambda u, v: u[0] < v[2]+.08 and v[0] < u[2]+.08 and u[1] < v[3]+.08 and v[1] < u[3]+.08
meilleur = {}
for tour in range(9000):
    if not file: break
    r = file.pop(0); pr = [(s, o[1]) for s, o in pose.items() if ecart(o[1], corps[r]) < 6]
    def cout(o): return o[0]+sum(1.5*poids[s] for s, q in pr if croise(o[1], q))
    o = min(C[r], key=cout); [(pose.pop(s), file.append(s)) for s, q in pr if croise(o[1], q)]; pose[r] = o; poids[r] += .3
    if len(pose) > len(meilleur): meilleur = dict(pose)
else: pose = meilleur
sans = vide+[r for r in C if r not in pose and r not in vide]
for r, f in aplacer.items():
    t = f.Reference(); f.Value().SetVisible(f.Value().IsVisible() and f.Value().GetLayer() == pcbnew.F_SilkS)
    if r in pose:
        _, q, h, e, a, x, y = pose[r]; x, y = float(x), float(y); t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(e)); t.SetTextAngleDegrees(a); u = bb(t); p = t.GetPosition(); t.SetPosition(pcbnew.VECTOR2I(int(p.x+mm(x-(u[0]+u[2])/2)), int(p.y+mm(y-(u[1]+u[3])/2))))
    else: t.SetTextSize(pcbnew.VECTOR2I(mm(.6), mm(.6))); t.SetLayer(pcbnew.F_Fab); t.SetTextAngleDegrees(0); t.SetPosition(f.GetPosition())
for r, x, y, h in (("D305", 22.65, 10.15, .7), ("R341", 25.5, 10.1, .7), ("R342", 29, 10.1, .7), ("Q304", 26, 30.13, .6), ("C112", 33.7, 42.2, .6)):   # carte 1.2 : posés à la main, le calcul les mettait sous la pièce voisine
    t = b.FindFootprintByReference(r).Reference(); t.SetVisible(True); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(.153)); t.SetTextAngleDegrees(0); t.SetPosition(pcbnew.VECTOR2I(mm(x+OX), mm(y+OY)))
b.Save(F); print("noms posés", len(pose), "sur", len(aplacer), "| tailles", {h: sum(o[2] == h for o in pose.values()) for h in (.8, .7, .6)}, "| sans place :", sans)
