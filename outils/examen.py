"""Examen de la carte routée, pièce par pièce (Python de KiCad) : examen.py carte.kicad_pcb sortie.csv. Une ligne par broche reliée : longueur de cuivre de sa liaison, longueur idéale, vias, largeur la plus fine au départ de la broche, défauts."""
import pcbnew, sys, csv, math, collections
sys.stdout.reconfigure(encoding="utf-8"); b = pcbnew.LoadBoard(sys.argv[1]); m = pcbnew.ToMM; court = lambda n: n.rsplit("/", 1)[-1]
PLANS = {z.GetNetname() for z in b.Zones() if z.GetNetname() and not z.IsTeardropArea()}
def mst(p):   # longueur idéale : arbre le plus court entre les broches
    r, t = p[1:], 0.; d = [math.dist(p[0], q) for q in r]
    while r: i = min(range(len(r)), key=d.__getitem__); t += d.pop(i); q = r.pop(i); d = [min(x, math.dist(q, y)) for x, y in zip(d, r)]
    return t
broches = collections.defaultdict(list); pistes = collections.defaultdict(list)
for q in b.GetPads(): broches[q.GetNetname()].append(q)
for t in b.GetTracks(): pistes[t.GetNetname()].append(t)
N = {}
for n, l in broches.items():
    if not n or len(l) < 2 or n in PLANS: continue
    T = [t for t in pistes[n] if t.GetClass() != "PCB_VIA"]; lg = sum(m(t.GetLength()) for t in T); ideal = mst([(m(q.GetPosition().x), m(q.GetPosition().y)) for q in l]); N[n] = (lg, ideal, sum(t.GetClass() == "PCB_VIA" for t in pistes[n]), {b.GetLayerName(t.GetLayer()) for t in T})
lignes = []
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    for q in f.Pads():
        n = q.GetNetname(); d = []
        if not n or "unconnected" in n: continue
        T = [t for t in pistes[n] if t.GetClass() != "PCB_VIA" and t.IsOnLayer(q.GetLayer() if q.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else t.GetLayer()) and (q.HitTest(t.GetStart()) or q.HitTest(t.GetEnd()))]; w = min((m(t.GetWidth()) for t in T), default=None)
        cote = min(m(q.GetBoundingBox().GetWidth()), m(q.GetBoundingBox().GetHeight()))
        if w and w < .6*min(cote, .5): d.append("départ fin")
        for t in T:   # piste qui repart sous la pièce vers l'autre pastille, ou qui entre de travers
            dx, dy = abs(t.GetStart().x-t.GetEnd().x), abs(t.GetStart().y-t.GetEnd().y)
            if min(dx, dy) > 1000 and abs(dx-dy) > 5000 and t.GetClass() == "PCB_TRACK": d.append("angle libre"); break
        lg, ideal, v, c = N.get(n, (0, 0, 0, set()))
        if n in N and lg > 1.35*ideal+3: d.append("détour")
        if n in N and v > 2*(len(broches[n])-1): d.append("trop de vias")
        if n in N and v and ideal < 4: d.append("via sur liaison courte")
        lignes.append([f.GetReference(), q.GetNumber(), court(n), w or "plan", round(lg, 1), round(ideal, 1), v, " + ".join(d)])
csv.writer(open(sys.argv[2], "w", newline="", encoding="utf-8")).writerows([["piece", "broche", "liaison", "largeur_mm", "longueur_mm", "ideal_mm", "vias", "defauts"]]+lignes)
print(len(lignes), "broches |", collections.Counter(x for l in lignes for x in l[7].split(" + ") if x), "| signaux %.0f mm pour %.0f idéaux, %d vias" % (sum(x[0] for x in N.values()), sum(x[1] for x in N.values()), sum(x[2] for x in N.values())))
for n, (lg, i, v, c) in sorted(N.items(), key=lambda x: x[1][1]-x[1][0])[:15]: print(f"{court(n):12} {lg:5.0f} mm pour {i:4.0f}, {v} vias, {', '.join(sorted(c))}")
