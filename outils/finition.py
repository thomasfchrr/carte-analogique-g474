"""Finition après routage (Python de KiCad) : finition.py carte.kicad_pcb. Élargit les pistes de signal là où la place existe, surtout entre pastille et via, puis remplace les coins par des arcs. Chaque changement est vérifié contre le cuivre des autres liaisons."""
import pcbnew, sys, math, collections
sys.stdout.reconfigure(encoding="utf-8"); F = sys.argv[1]; b = pcbnew.LoadBoard(F); mm, m = pcbnew.FromMM, pcbnew.ToMM; court = lambda t: t.GetNetname().rsplit("/", 1)[-1]
MES = {"BB1_IP", "BB1_IM", "BB1_IL", "BB1_VIN_S", "BB1_VOUT_S", "AIN1", "AIN2", "VREF"}; BRUIT = {f"BB1_{k}{x}" for k in ("GH", "GL", "HI", "LI", "SW") for x in "AB"} | {"HP_H", "HP_L", "HP_SW", "MIC_SCK", "QSPI_CLK"}
FIXES = lambda n: n.startswith(("USB_", "F1_D", "G4_OSC", "F1_OSC", "BB1_SH")) or n in ("BB1_IP", "BB1_IM", "GND")   # paires, quartz et mesure à 4 fils : tels quels
CASE = mm(2); grille = collections.defaultdict(set); objets = {}
def cases(r): return ((i, j) for i in range((r.GetLeft()-mm(.6))//CASE, (r.GetRight()+mm(.6))//CASE+1) for j in range((r.GetTop()-mm(.6))//CASE, (r.GetBottom()+mm(.6))//CASE+1))
def range_(o): k = o.m_Uuid.AsString(); objets[k] = o; [grille[c].add(k) for c in cases(o.GetBoundingBox())]
def sort(o): k = o.m_Uuid.AsString(); objets.pop(k); [grille[c].discard(k) for c in cases(o.GetBoundingBox())]
for o in list(b.GetPads())+list(b.GetTracks()): range_(o)
VOIS = lambda o: {k for c in cases(o.GetBoundingBox()) for k in grille[c]}
def permis(o, avant=None):
    c, n = o.GetLayer(), court(o); s = o.GetEffectiveShape()
    for k in VOIS(o):
        v = objets[k]
        if v.GetNetCode() == o.GetNetCode() and v.GetNetCode() or not v.IsOnLayer(c): continue
        w = court(v); e = .51 if v.GetClass() != "PAD" and v.GetClass() != "PCB_VIA" and (n in MES and w in BRUIT or n in BRUIT and w in MES) else .152
        if s.Collide(v.GetEffectiveShape(c), mm(e)): return False
    r = o.GetBoundingBox(); return r.GetLeft() > mm(99.51) and r.GetRight() < mm(197.49) and r.GetTop() > mm(74.01) and r.GetBottom() < mm(135.99)
def piste(t): return t.GetClass() in ("PCB_TRACK", "PCB_ARC")
def bout(t, p): return any(o is not t and o.GetNetCode() == t.GetNetCode() and o.GetClass() in ("PAD", "PCB_VIA") and o.IsOnLayer(t.GetLayer()) and o.HitTest(p) for k in VOIS(t) for o in [objets[k]])
larges = collections.Counter()
for t in [t for t in b.GetTracks() if piste(t) and not FIXES(court(t))]:
    w0 = t.GetWidth(); courte = t.GetLength() < mm(2.5) and (bout(t, t.GetStart()) or bout(t, t.GetEnd()))
    for w in (.4, .35, .3, .25, .2) if courte else (.25, .2):
        if mm(w) <= w0: break
        sort(t); t.SetWidth(mm(w)); ok = permis(t); range_(t)
        if ok: larges[w] += 1; break
        sort(t); t.SetWidth(w0); range_(t)
arcs = collections.Counter(); bouts = collections.defaultdict(list)
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK": [bouts[p.x, p.y, t.GetLayer(), t.GetNetCode()].append(t) for p in (t.GetStart(), t.GetEnd())]
reste = {}   # longueur encore droite de chaque piste, pour deux coins voisins
for (x, y, c, n), l in list(bouts.items()):
    if len(l) != 2 or l[0] is l[1] or FIXES(court(l[0])) and court(l[0]) != "GND" or n == 0: continue
    p = pcbnew.VECTOR2I(x, y); u, v = l
    if any(o.GetNetCode() == n and o.IsOnLayer(c) and o not in (u, v) and k not in (u.m_Uuid.AsString(), v.m_Uuid.AsString()) and o.HitTest(p) for k in VOIS(u) for o in [objets[k]]): continue
    loin = lambda t: t.GetEnd() if t.GetStart() == p else t.GetStart(); a, d = loin(u), loin(v); L1, L2 = math.hypot(a.x-x, a.y-y), math.hypot(d.x-x, d.y-y)
    if min(L1, L2) < mm(.1): continue
    e1, e2 = ((a.x-x)/L1, (a.y-y)/L1), ((d.x-x)/L2, (d.y-y)/L2); cos_ = max(-1, min(1, e1[0]*e2[0]+e1[1]*e2[1])); ang = math.acos(cos_)   # angle intérieur
    if ang > math.radians(175) or ang < math.radians(60): continue
    lib = min(reste.get(u.m_Uuid.AsString(), L1/2), reste.get(v.m_Uuid.AsString(), L2/2), L1*.5, L2*.5)*.98
    for R in (2.5, 1.8, 1.2, .8, .5, .3, .15):
        q = mm(R)/math.tan(ang/2)
        if q > lib: continue
        A, D = pcbnew.VECTOR2I(int(x+e1[0]*q), int(y+e1[1]*q)), pcbnew.VECTOR2I(int(x+e2[0]*q), int(y+e2[1]*q)); bi = (e1[0]+e2[0], e1[1]+e2[1]); lb = math.hypot(*bi); h = mm(R)/math.sin(ang/2)-mm(R); M = pcbnew.VECTOR2I(int(x+bi[0]/lb*h), int(y+bi[1]/lb*h))
        k = pcbnew.PCB_ARC(b); k.SetStart(A); k.SetMid(M); k.SetEnd(D); k.SetWidth(min(u.GetWidth(), v.GetWidth())); k.SetLayer(c); k.SetNetCode(n)
        if not permis(k): continue
        for t, z in ((u, A), (v, D)): sort(t); (t.SetStart if t.GetStart() == p else t.SetEnd)(z); range_(t)
        b.Add(k); range_(k); arcs[R] += 1; break
for t in list(b.GetPads())+[v for v in b.GetTracks() if v.GetClass() == "PCB_VIA"]: t.SetTeardropsEnabled(False)   # pas de gouttes d'eau, décision du 30/12/2026
[b.Remove(z) for z in list(b.Zones()) if z.IsTeardropArea()]
b.Save(F); print("élargies :", dict(larges), "| coins arrondis par rayon (mm) :", dict(sorted(arcs.items())))
