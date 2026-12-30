"""Replace les petites pièces pour des liaisons courtes et sans croisement (recuit simulé) : replace.py graine secondes [départ.json bloc]. Lit D:/carte_route/pl.json (géométrie exportée), écrit D:/carte_route/pl_<graine>.json. Bornes, puces, puissance, découplage et blocs routés à la main ne bougent pas."""
import json, sys, math, random, time, re, collections, numpy as np
G = json.load(open("D:/carte_route/pl.json")); D = G["parts"]; seed, duree = int(sys.argv[1]), float(sys.argv[2]); random.seed(seed)
ZB = {"puissance": (1, 1, 57.9, 37.9), "mcu": (1.1, 39.1, 63.5, 62.9), "debug": (64.5, 39.1, 98.9, 62.9), "interface": (59.2, 21.5, 98.9, 37.9)}
def bouge(r):
    k, n = r[0], r[1:]
    if not n.isdigit(): return None
    n = int(n)
    if not (k == "R" and n not in (303, 310, 341, 342, 350, 351, 352, 353, 354, 355, 360) and not 500 <= n < 700 or k == "Q" and n in (102, 103, 202, 203, 308, 309, 310, 311, 312, 313, 314, 315, 316) or k == "D" and n in (301, 302, 305, 306) or k == "C" and n in (341, 342, 343, 344)): return None
    s = D[r]["sheet"]
    return "mcu" if k == "R" and n in (301, 302, 317, 318) else "interface" if s == "/interface/" or r in ("R1", "R104", "R105", "R212", "R213") else "debug" if s == "/debogueur/" or r[1] == "2" else "mcu" if s in ("/microcontroleur/", "/usb/") else "puissance"
M = {r: z for r in D if (z := bouge(r)) and (len(sys.argv) < 5 or z == sys.argv[4])}   # facultatif : départ d'une variante, un seul bloc
if len(sys.argv) > 3:
    for r, e in json.load(open(sys.argv[3])).items(): D[r]["x"], D[r]["y"], D[r]["a"] = e
ZONE = {n: p for n, p in G["zones"]}; IGN = {"", "GND", "+3V3", "BB1_SH_P", "BB1_SH_N"}
def tourne(q, a): t = math.radians(a); c, s = round(math.cos(t)), round(math.sin(t)); x, y = (q[0], q[2]), (q[1], q[3]); u = [i*c+j*s for i in x for j in y]; v = [-i*s+j*c for i in x for j in y]; return min(u), min(v), max(u), max(v)
F = {r: {a: (tourne(d["c"], a), [(n, tourne(q, a)) for _, n, *q in d["pads"]]) for a in (0, 90, 180, 270)} for r, d in D.items() if d["a"] % 90 == 0}
noms = list(D); I = {r: i for i, r in enumerate(noms)}; E = {r: [D[r]["x"], D[r]["y"], D[r]["a"]] for r in noms}; GAP = .16
B = np.zeros((len(noms), 4)); etat_p = {}
def pose(r, x, y, a):
    E[r] = [x, y, a]; c, p = F[r][a]; B[I[r]] = [c[0]+x, c[1]+y, c[2]+x, c[3]+y]; etat_p[r] = [(n, (q[0]+q[2])/2+x, (q[1]+q[3])/2+y, (q[2]-q[0])/2, (q[3]-q[1])/2) for n, q in p]
for r in noms: pose(r, *E[r])
for r in noms:
    if r[0] == "H" or r[:2] == "NT" or r == "MK501": B[I[r]] = [-9, -9, -8, -8] if r != "H1" else B[I[r]]
fixes = [(4-3.4, 4-3.4, 7.4, 7.4), (92.6, .6, 99.4, 7.4), (.6, 56.6, 7.4, 63.4), (92.6, 56.6, 99.4, 63.4)]
fixes += [(D[r]["x"]-1.8, B[I[r]][3], D[r]["x"]+1.8, B[I[r]][3]+1.7) for r in ("D1", "D101", "D102", "D201", "D202")]+[(B[I[r]][0], B[I[r]][1]-1.8, B[I[r]][2], B[I[r]][1]) for r in ("SW101", "SW102", "SW103")]
fixes += [(1.5, 36.4, 17.6, 38.2), (52.5, 61.5, 62.5, 63.3), (59.5, 36.4, 69, 38.2), (88, 55.4, 94, 57.2), (8.3, 10.7, 18.8, 12.1), (31, 11, 42, 12.2), (9.6, 16, 13.4, 24.8), (38.2, 16.4, 41.6, 24.8), (15.4, 26.7, 33.6, 36), (17.5, 20, 30.9, 25)]
libre_hia = lambda t: (t[0] == "+5V" and t[4] < 31 and t[5] > 36 and t[2] == "F.Cu") or (t[0] == "BB1_HIA" and t[4] < 18.6 and t[6] < 18 and t[2] == "F.Cu") or (t[0] == "BB1_HIB" and t[6] > 35)
MOB_N = {n for r in M for n, *_ in etat_p[r]}
PT = []   # cuivre posé à la main : aucune pastille d'un autre net dessus
for n, k, c, w, x0, y0, x1, y1 in G["tracks"]:
    if libre_hia((n, k, c, w, x0, y0, x1, y1)) or k != "PCB_VIA" and c != "F.Cu": continue
    l = math.hypot(x1-x0, y1-y0); nb = max(1, int(l/.25))
    for i in range(nb+1): PT.append((n, x0+(x1-x0)*i/nb, y0+(y1-y0)*i/nb, w/2+.17))
NETS = {n: i for i, n in enumerate(sorted({p[0] for l in etat_p.values() for p in l} | {p[0] for p in PT} | set(ZONE)))}
PA = np.array([(NETS[n], x, y, g) for n, x, y, g in PT]); FX = np.array(fixes); ZP = [(n, np.array(p), (min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p))) for n, p in G["zones"]]
def dedans(x, y, P):
    x1, y1 = P[:, 0], P[:, 1]; x2, y2 = np.roll(x1, -1), np.roll(y1, -1); k = (y1 > y) != (y2 > y)
    return bool(((x < (x2-x1)*(y-y1)/np.where(y2 == y1, 1, y2-y1)+x1) & k).sum() % 2)
def proche(x, y, P):
    a = P; c = np.roll(P, -1, 0)-P; t = np.clip(((x-a[:, 0])*c[:, 0]+(y-a[:, 1])*c[:, 1])/np.maximum((c**2).sum(1), 1e-9), 0, 1); q = a+t[:, None]*c; d = np.hypot(q[:, 0]-x, q[:, 1]-y); i = d.argmin(); return d[i], *q[i]
ANCRE = {"BB1_HIA": [(18.55, 38.9)], "BB1_HIB": [(34.18, 37.75)]}
porte = collections.defaultdict(list)
for r in noms:
    for j, p in enumerate(etat_p[r]):
        if p[0] not in IGN: porte[p[0]].append((r, j))
SUIVI = [n for n in porte if n in MOB_N]
def aretes(n):
    P = [(etat_p[r][j][1], etat_p[r][j][2]) for r, j in porte[n]]
    if n in ZONE:
        out = []
        for x, y in P:
            l = [(0, x, y) if dedans(x, y, Q) else proche(x, y, Q) for m_, Q, _ in ZP if m_ == n]; d = min(l)
            if d[0] > 0: out.append((x, y, d[1], d[2]))
        return out
    P += ANCRE.get(n, [])
    out = []; reste = P[1:]; cx = {i: (math.dist(p, P[0]), P[0]) for i, p in enumerate(reste)}
    while cx:
        i = min(cx, key=lambda k: cx[k][0]); d, q = cx.pop(i); p = reste[i]; out.append((*p, *q))
        for k in cx:
            e = math.dist(reste[k], p)
            if e < cx[k][0]: cx[k] = (e, p)
    return out
A = {n: aretes(n) for n in SUIVI}; TA = [(NETS[n], x0, y0, x1, y1) for n, k, c, w, x0, y0, x1, y1 in G["tracks"] if k != "PCB_VIA" and c == "F.Cu" and not libre_hia((n, k, c, w, x0, y0, x1, y1))]; TA = np.array(TA)
VERS_PUCE = {n for n in porte if any(r[0] in "UJ" for r, _ in porte[n])}; POIDS = lambda n: 3 if re.match(r"BB1_G[HL]|BB1_[XOB][AB]$", n) else 1   # grilles et leur commande : au plus court
def cout_long(l, n): return POIDS(n)*sum((d if d < 10 or n not in VERS_PUCE else 10+.35*(d-10)) for d in (math.hypot(a-c, b-e) for a, b, c, e in l))
def croise(e, S):   # nombre de segments de S coupés par e
    if not len(S): return 0
    ax, ay, bx, by = e; cx, cy, dx, dy = S.T; o = lambda px, py, qx, qy, rx, ry: (qx-px)*(ry-py)-(qy-py)*(rx-px)
    return int(((o(ax, ay, bx, by, cx, cy)*o(ax, ay, bx, by, dx, dy) < 0) & (o(cx, cy, dx, dy, ax, ay)*o(cx, cy, dx, dy, bx, by) < 0)).sum())
def pads_np(): return np.array([(NETS[p[0]], *p[1:]) for r in noms for p in etat_p[r]])
base_p = {}; k = 0
for r in noms: base_p[r] = (k, k+len(etat_p[r])); k += len(etat_p[r])
PN = pads_np()
def majpn(r): a, b = base_p[r]; PN[a:b, 1:] = [p[1:] for p in etat_p[r]]
def cout_piece(r):
    b = B[I[r]]; z = ZB[M[r]]; c = 40*(max(0, z[0]-b[0])+max(0, z[1]-b[1])+max(0, b[2]-z[2])+max(0, b[3]-z[3]))
    def rec(S, g): w = np.minimum(b[2], S[:, 2])-np.maximum(b[0], S[:, 0])+g; h = np.minimum(b[3], S[:, 3])-np.maximum(b[1], S[:, 1])+g; return np.where((w > 1e-6) & (h > 1e-6), 1+np.minimum(w, h), 0).sum()
    c += 14*(rec(B, GAP)-(1+min(b[2]-b[0], b[3]-b[1])+GAP))+14*rec(FX, 0); ns = {p[0] for p in etat_p[r]}
    for n, x, y, u, v in etat_p[r]:
        c += 10*int(((PA[:, 0] != NETS[n]) & (np.abs(PA[:, 1]-x) < u+PA[:, 3]) & (np.abs(PA[:, 2]-y) < v+PA[:, 3])).any())
    for m_, Q, bb in ZP:
        if m_ not in ns and b[2] > bb[0] and b[0] < bb[2] and b[3] > bb[1] and b[1] < bb[3] and (dedans((b[0]+b[2])/2, (b[1]+b[3])/2, Q) or any(dedans(x, y, Q) for x in (b[0], b[2]) for y in (b[1], b[3]))): c += 14
    return c
def cout_nets(ns):
    autres = [(*e,) for n in SUIVI if n not in ns for e in A[n] if math.hypot(e[0]-e[2], e[1]-e[3]) < 14]; S = np.array(autres) if autres else np.zeros((0, 4)); c = 0; l_ = list(ns)
    for i, n in enumerate(l_):
        c += cout_long(A[n], n); T = TA[TA[:, 0] != NETS[n]][:, 1:]
        for e in A[n]:
            if math.hypot(e[0]-e[2], e[1]-e[3]) > 14: continue
            c += 5*croise(e, S)+5*croise(e, T)+5*sum(croise(e, np.array(A[q])) for q in l_[i+1:] if A[q])
            q = PN[(PN[:, 0] != NETS[n]) & (PN[:, 1] > min(e[0], e[2])-1) & (PN[:, 1] < max(e[0], e[2])+1) & (PN[:, 2] > min(e[1], e[3])-1) & (PN[:, 2] < max(e[1], e[3])+1)]
            if len(q):
                L2 = max((e[2]-e[0])**2+(e[3]-e[1])**2, 1e-9); t = np.clip(((q[:, 1]-e[0])*(e[2]-e[0])+(q[:, 2]-e[1])*(e[3]-e[1]))/L2, 0, 1); dx = np.abs(e[0]+t*(e[2]-e[0])-q[:, 1]); dy = np.abs(e[1]+t*(e[3]-e[1])-q[:, 2]); c += 2.5*int(((dx < q[:, 3]+.1) & (dy < q[:, 4]+.1)).sum())
    return c
nets_de = {r: {p[0] for p in etat_p[r]} & set(SUIVI) for r in M}; mob = list(M)
def global_(): return cout_nets(set(SUIVI))+sum(cout_piece(r) for r in mob)
def essai(chg):
    ns = set().union(*(nets_de[r] for r in chg)); av = cout_nets(ns)+sum(cout_piece(r) for r in chg); sauve = {r: E[r][:] for r in chg}; sa = {n: A[n] for n in ns}
    for r, e in chg.items(): pose(r, *e); majpn(r)
    for n in ns: A[n] = aretes(n)
    ap = cout_nets(ns)+sum(cout_piece(r) for r in chg)
    def annule():
        for r, e in sauve.items(): pose(r, *e); majpn(r)
        A.update(sa)
    return ap-av, annule
c0 = global_(); t0 = time.time(); meil = (c0, {r: E[r][:] for r in mob}); cour = c0; n = 0; memes = collections.defaultdict(list); [memes[D[r]["fp"], M[r]].append(r) for r in mob]
while (u := (time.time()-t0)/duree) < 1:
    T = (3 if len(sys.argv) > 4 else 8)*(1-u)**2+.02; r = random.choice(mob); x, y, a = E[r]; q = random.random(); n += 1
    if q < .45: s = .1+(1 if len(sys.argv) > 4 else 2.5)*(1-u); chg = {r: (round(x+random.gauss(0, s), 2), round(y+random.gauss(0, s), 2), a if random.random() < .7 else random.choice((0, 90, 180, 270)))}
    elif q < .6: chg = {r: (x, y, random.choice((0, 90, 180, 270)))}
    elif q < .8 and len(memes[D[r]["fp"], M[r]]) > 1:
        s = random.choice(memes[D[r]["fp"], M[r]])
        if s == r: continue
        chg = {r: tuple(E[s]), s: (x, y, a)}
    else:
        ns = [m_ for m_ in nets_de[r] if m_ not in ZONE]
        if not ns: continue
        s, j = random.choice(porte[random.choice(ns)]); p = etat_p[s][j]; chg = {r: (round(p[1]+random.gauss(0, 2), 2), round(p[2]+random.gauss(0, 2), 2), random.choice((0, 90, 180, 270)))}
    d, annule = essai(chg)
    if d > 0 and random.random() > math.exp(-d/T): annule(); continue
    cour += d
    if u > .5 and cour < meil[0]-1e-6: meil = (cour, {r: E[r][:] for r in mob})
for r, e in meil[1].items(): pose(r, *e); majpn(r)
for m_ in SUIVI: A[m_] = aretes(m_)
fin = global_(); json.dump({r: [round(v, 3) for v in e] for r, e in meil[1].items()}, open(f"D:/carte_route/pl_{seed}.json", "w"))
print(f"graine {seed} : {c0:.0f} -> {fin:.0f} en {n} essais ; pièces encore gênées :", {r: round(cout_piece(r)) for r in mob if cout_piece(r) > .5})
