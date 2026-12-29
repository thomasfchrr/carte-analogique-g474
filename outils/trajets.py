"""Pièces mal placées : pour chaque résistance, condensateur, diode ou petit transistor, distance de chaque broche de signal à la broche la plus proche du même net, et détour par rapport à une liaison directe entre les pièces reliées. trajets.py [carte] [nombre]"""
import pcbnew, sys, math, collections
sys.stdout.reconfigure(encoding="utf-8"); b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else "kicad/carte_analogique.kicad_pcb"); m = pcbnew.ToMM
N = collections.defaultdict(list); F = {}
for f in b.GetFootprints():
    r = f.GetReference(); F[r] = f
    for q in f.Pads():
        if q.GetNetname() and "unconnected" not in q.GetNetname(): N[q.GetNetname().rsplit("/", 1)[-1]].append((m(q.GetPosition().x)-98.5, m(q.GetPosition().y)-73, r))
RAIL = {"GND", "+3V3", "+5V", "+3V3A"}
def mst(P):
    if len(P) < 2: return 0
    d = {i: math.dist(P[0][:2], P[i][:2]) for i in range(1, len(P))}; t = 0
    while d:
        i = min(d, key=d.get); t += d.pop(i)
        for j in d: d[j] = min(d[j], math.dist(P[i][:2], P[j][:2]))
    return t
L = []
for r, f in F.items():
    if r[0] not in "RCDQ" or not r[1].isdigit(): continue
    ns = {q.GetNetname().rsplit("/", 1)[-1] for q in f.Pads()}; ns = {n for n in ns if n in N and n not in RAIL and len(N[n]) > 1}
    if not ns: continue
    avec = sum(mst(N[n]) for n in ns)
    # sans la pièce : les autres broches de ses nets reliées directement (série) ou net par net (vers une alimentation)
    autres = [[p for p in N[n] if p[2] != r] for n in ns]; sans = mst(sum(autres, [])) if len(ns) == 2 else sum(mst(a) for a in autres)
    L.append((avec-sans, r, f.GetValue(), {n: round(min(math.dist(p[:2], q[:2]) for p in N[n] if p[2] == r for q in N[n] if q[2] != r), 1) for n in ns}))
L.sort(reverse=True); print(f"longueur totale idéale des signaux : {sum(mst(N[n]) for n in N if n not in RAIL):.0f} mm")
for d, r, v, n in L[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]: p = F[r].GetPosition(); print(f"{d:5.1f} mm de détour  {r:5} {v:9} en {m(p.x)-98.5:.0f},{m(p.y)-73:.0f}  {n}")
