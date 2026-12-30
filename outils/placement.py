"""Place les composants bloc par bloc et écrit kicad/carte_analogique.kicad_pcb (Python de KiCad).
FIXE = positions choisies à la main ; le reste se range au plus près de ses broches, dans la zone de son bloc."""
import pcbnew, json, os, sys, subprocess, math, collections, xml.etree.ElementTree as ET
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ICI = os.path.dirname(os.path.abspath(__file__)); K = ICI+"/../kicad/"; NOM = "carte_analogique"
FP = "C:/Program Files/KiCad/10.0/share/kicad/footprints/"; L, H = 100.0, 64.0; PAS = 0.25; MARGE = 0.15
mm = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(mm(float(x)), mm(float(y)))
pieces = json.load(open(ICI+"/pieces.json", encoding="utf-8"))
ZONES = {"buckboost1": (0.5, 0.5, 58, 38), "alimentation": (0.5, 0.5, 58, 38), "microcontroleur": (0.8, 39, 63.7, 63.2),
         "debogueur": (64.3, 39, 99.2, 63.2), "audio": (77, 0.8, 99.2, 20.6), "signaux": (59, 0.8, 76.4, 20.6), "interface": (59, 21.4, 99.2, 38.1)}
FIXE = {"J301": (13.5, 6, 0), "J302": (36.5, 6, 0), "Q306": (20.8, 4.2, 90), "R341": (24.8, 5, 90), "R342": (28.9, 5, 90), "C342": (12, 12.95, 180), "R348": (15.4, 12.95, 0), "Q307": (28, 11.3, 270), "D311": (22.4, 11, 180), "D312": (38.2, 14.05, 0),   # buck-boost : bornes, protections
        "C353": (5, 19, 270), "C364": (46.5, 19.5, 270), "C352": (16, 16.5, 0), "C351": (16, 18.8, 0), "C345": (17.3, 20.7, 0), "C307": (17, 22.2, 0), "C346": (31, 21.8, 180), "C305": (34, 22.2, 0),   # C345 et C346 ferment la boucle de chaque bras au plus court
        "C360": (30.05, 16.2, 180), "C350": (13, 14.5, 0), "C361": (34, 19.9, 0), "C362": (34, 17.4, 0),
        "Q301": (17, 25, 270), "Q302": (21.5, 25, 270), "Q304": (28.5, 25, 270), "Q303": (33.5, 25, 270), "D313": (37.6, 26.1, 270), "L301": (24.5, 32.6, 0), "R350": (25, 19.5, 90),
        "C303": (24.7, 24.2, 0), "R303": (21.45, 19.9, 180), "NT301": (25, 20.85, 90), "NT302": (25, 18.05, 270), "R310": (31, 24.05, 270), "Q309": (55, 2.6, 180), "Q310": (50.9, 2.8, 0),   # au plus près des grilles
         "R355": (40.6, 52.4, 0), "C340": (40.6, 54.1, 180), "R352": (44, 52.4, 0), "R353": (44, 54.1, 0), "R351": (47.4, 54.1, 180), "R354": (47.4, 52.45, 180), "TP301": (16.5, 34.6, 0), "TP302": (32.6, 34.6, 0), "TP304": (16.5, 40.3, 0), "U1": (54.4, 30, 0), "Q315": (42.6, 28.7, 0), "Q316": (42.6, 32.6, 0), "Q314": (47.4, 30.4, 0),
        "H1": (4, 4, 0), "H2": (96, 4, 0), "H3": (4, 60, 0), "H4": (96, 60, 0), "U101": (30, 49, 90), "Y101": (28.6, 61.4, 0), "J101": (14, 60, 0), "J201": (71, 60, 0), "U201": (81, 48, 180), "R210": (73.7, 48.2, 0), "R209": (73.7, 49.8, 0), "Y201": (91.1, 52.75, 0), "C202": (88, 45.1, 0), "C206": (87.1, 50.4, 270), "C207": (87.1, 47.4, 90), "C201": (83.8, 55.2, 270), "C203": (78.2, 41.3, 90), "C204": (74.9, 52.1, 270),
        "C109": (40.6, 49, 0), "C111": (40.6, 50.6, 0), "C110": (43.8, 49, 0), "C112": (43.8, 50.6, 0), "U102": (47.3, 44.8, 180), "C113": (41.1, 46.72, 180), "FB101": (47, 48.9, 180), "C108": (47.6, 50.65, 0),   # filtre analogique collé aux broches 36 et 37
        "C114": (27, 58.7, 180), "C115": (30.2, 58.7, 0), "C116": (32.5, 59.4, 270), "C306": (34.05, 59.4, 270), "C301": (34, 61.7, 0), "C209": (88, 43.6, 0), "C106": (19.6, 53.5, 180), "C104": (29.5, 39.35, 0), "C105": (24, 39.35, 0),
        "J102": (39.1, 59.95, 90), "SW701": (60.4, 25.4, 0), "J501": (97.6, 10.2, 0), "J601": (60.6, 2.4, 90), "J701": (73.4, 36.9, 90),
        "J203": (97.4, 41, 0), "J202": (92.6, 41, 0), "SW101": (57.6, 44.8, 0), "SW102": (57.6, 51.8, 0), "SW103": (82, 27.9, 0), "C701": (84.8, 36.9, 0), "C704": (62.6, 36.7, 0), "R705": (65.9, 36.7, 0), "C703": (69.2, 36.7, 0),   # USER et LED hors de l'ombre de l'écran
        "C101": (24.7, 59.4, 270), "C102": (35.6, 59.4, 270), "C103": (40.6, 43.2, 0),
        "D1": (89.4, 23.2, 0), "D101": (93.4, 23.2, 0), "D102": (97.4, 23.2, 0), "D201": (89.4, 27.4, 0), "D202": (93.4, 27.4, 0), "MK501": (84.4, 8.8, 0)}
# pièces à coller à une broche précise ; commandes de grille à placer avant tout le reste, dans leur zone
CIBLE = {"C113": ("U102", "8"), "C503": ("Q501", "2"), "C116": ("U101", "14"), "C301": ("U101", "15"), "C306": ("U101", "16"), "C117": ("SW103", "1")}
GRILLES = (((0.5, 25.4, 15.2, 36.4), "D301 C302 Q312 Q313 R309 Q311 R308 R307 R306 R305"), ((33.8, 26.6, 50.4, 37.9), "D302 C304 R316 R315 R314 R313 R312"))
RAILS = {"GND", "+3V3", "+3V3A", "+5V", "VREF"}

b = pcbnew.NewBoard(K+NOM+".kicad_pcb"); b.SetCopperLayerCount(4)
subprocess.run(["C:/Program Files/KiCad/10.0/bin/kicad-cli.exe", "sch", "export", "netlist", "--format", "kicadxml", "-o", ICI+"/netlist.xml", K+NOM+".kicad_sch"], check=True, capture_output=True)
x = ET.parse(ICI+"/netlist.xml").getroot(); nets = {}; de = {}
for n in x.iter("net"):
    if n.get("name") not in nets: i = pcbnew.NETINFO_ITEM(b, n.get("name")); b.Add(i); nets[n.get("name")] = i
    for q in n.iter("node"): de[q.get("ref"), q.get("pin")] = n.get("name")
D3 = "${KICAD10_3DMODEL_DIR}/"; LOCAL = "${KIPRJMOD}/carte.3dshapes/"
MODELES = {"USB_C_Receptacle_HCTL_HC-TYPE-C-16P-01A": (D3+"Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step", 0), "Fuse_1812_4532Metric": (LOCAL+"C20627123.step", 0),   # modèles absents de KiCad, remplacés par un équivalent
           "RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm": (LOCAL+"encodeur.wrl", 0), "INMP441": (LOCAL+"INMP441.wrl", 0), "C48533471": (D3+"Package_TO_SOT_SMD.3dshapes/SOT-23-5.step", 270), "C132827": (D3+"Package_DFN_QFN.3dshapes/DFN-6-1EP_3x3mm_P0.95mm_EP1.7x2.6mm.step", 0)}
fps, blk = {}, {p["ref"]: p["bloc"] for p in pieces}; blk.update(C301="microcontroleur", C306="microcontroleur", R301="microcontroleur", R302="microcontroleur", R317="microcontroleur", R318="microcontroleur", **{r: "interface" for r in "D1 D101 D102 D201 D202 SW103 C117 R1 R103 R104 R105 R212 R213".split()})   # filtres au pied du convertisseur
comps = {c.get("ref"): c for c in x.iter("comp")}
for p in pieces:
    l, n = p["fp"].split(":"); f = pcbnew.FootprintLoad(K+"carte.pretty" if l == "carte" else FP+l+".pretty", n); c = comps[p["ref"]]
    f.SetFPID(pcbnew.LIB_ID(l, n)); f.SetReference(p["ref"]); f.SetValue(p["val"]); sp = c.find("sheetpath")
    f.SetPath(pcbnew.KIID_PATH(sp.get("tstamps")+c.find("tstamps").text.split()[0])); f.SetSheetname(sp.get("names")); f.SetSheetfile(sp.get("names").strip("/")+".kicad_sch")
    if n in MODELES:
        while f.Models().size(): f.Models().pop_back()
        m = pcbnew.FP_3DMODEL(); m.m_Filename, m.m_Rotation.z = MODELES[n]; f.Add3DModel(m)
    if p["ref"] == "J701": m = pcbnew.FP_3DMODEL(); m.m_Filename = LOCAL+"SSD1306.wrl"; f.Add3DModel(m)   # l'écran, par-dessus son connecteur
    if p["lcsc"]: f.SetField("LCSC", p["lcsc"]); f.GetField("LCSC").SetVisible(False)
    f.SetDNP(p["dnp"]); b.Add(f); f.Value().SetVisible(False)
    for q in f.Pads():
        if (p["ref"], q.GetNumber()) in de: q.SetNet(nets[de[p["ref"], q.GetNumber()]])
    fps[p["ref"]] = f
def formes(f):
    r = []
    for a in (0, 90, 180, 270):
        f.SetPosition(V(0, 0)); f.SetOrientationDegrees(a); bx = [q.GetBoundingBox() for q in f.Pads()]
        cy = f.GetCourtyard(pcbnew.F_CrtYd)
        if cy.OutlineCount(): bx.append(cy.BBox())
        r.append((min(pcbnew.ToMM(t.GetLeft()) for t in bx), min(pcbnew.ToMM(t.GetTop()) for t in bx), max(pcbnew.ToMM(t.GetRight()) for t in bx), max(pcbnew.ToMM(t.GetBottom()) for t in bx),
                  [(q.GetNetname(), pcbnew.ToMM(q.GetPosition().x), pcbnew.ToMM(q.GetPosition().y)) for q in f.Pads()]))
    return r
forme = {r: formes(f) for r, f in fps.items()}
NX, NY = int(L/PAS), int(H/PAS); occ = np.zeros((NY, NX), bool); posees = {}; pads = collections.defaultdict(list); chevauche = []
def pose(r, x, y, a):
    x0, y0, x1, y1, ps = forme[r][a//90]; i0, i1, j0, j1 = (int(max(0, min(m, v))) for m, v in zip((NX, NX, NY, NY), ((x+x0-MARGE)/PAS, math.ceil((x+x1+MARGE)/PAS), (y+y0-MARGE)/PAS, math.ceil((y+y1+MARGE)/PAS))))
    if occ[j0:j1, i0:i1].mean() > .04: c = [q for q, (u0, v0, u1, v1) in posees.items() if u0 < x+x1-.05 and u1 > x+x0+.05 and v0 < y+y1-.05 and v1 > y+y0+.05]; c and chevauche.append((r, c))
    if r.startswith("TP"): w = max(1.5, len(fps[r].GetValue())*.34+.1); occ[j0:int((y+y1+1.5)/PAS), max(0, int((x-w)/PAS)):int((x+w)/PAS)] = True
    occ[j0:j1, i0:i1] = True; posees[r] = (x+x0, y+y0, x+x1, y+y1); f = fps[r]; f.SetOrientationDegrees(a); f.SetPosition(V(x, y))
    for n, u, v in ps: pads[n].append((r, x+u, y+v))
def cherche(r, zone=None):
    x0z, y0z, x1z, y1z = zone or ZONES[blk[r]]; I = np.pad(occ.cumsum(0).cumsum(1), ((1, 0), (1, 0))); best = None
    signal = [n for n, *_ in forme[r][0][4] if n and n not in RAILS and any(q[0] != r for q in pads[n])]
    for a in ((0,) if r[0] in "UJSH" and not r.startswith("U") or r.startswith("TP") else (0, 90, 180, 270)):
        x0, y0, x1, y1, ps = forme[r][a//90]
        if r.startswith("TP"): w = max(1.5, len(fps[r].GetValue())*.34+.1); x0, x1, y1 = -w, w, y1+1.3   # avec la place de son nom
        w, h = math.ceil((x1-x0+2*MARGE)/PAS), math.ceil((y1-y0+2*MARGE)/PAS)
        ii = np.arange(int(x0z/PAS), int(x1z/PAS)-w); jj = np.arange(int(y0z/PAS), int(y1z/PAS)-h)
        if not len(ii) or not len(jj): continue
        S = I[np.ix_(jj+h, ii+w)]-I[np.ix_(jj, ii+w)]-I[np.ix_(jj+h, ii)]+I[np.ix_(jj, ii)]
        X = ii*PAS+MARGE-x0; Y = jj*PAS+MARGE-y0; cout = np.zeros((len(jj), len(ii)))
        for n, u, v in ps:
            if r in CIBLE and n != "GND": o, k = CIBLE[r]; q = fps[o].FindPadByNumber(k); assert q.GetNetname() == n, r; q = q.GetPosition(); cibles, w_ = [(pcbnew.ToMM(q.x), pcbnew.ToMM(q.y))] if o in posees else [], 1
            elif n in signal: cibles, w_ = [q[1:] for q in pads[n] if q[0] != r], 1
            elif n in RAILS and n != "GND" and r in cible_rail: cibles, w_ = [cible_rail[r]], 2
            elif n in RAILS and n != "GND" and not r.startswith("C"): cibles, w_ = [q[1:] for q in pads[n] if blk[q[0]] == blk[r] and q[0][0] in "UC"], .3
            else: continue
            if cibles: cout += w_*np.min([np.hypot(X[None, :]+u-tx, Y[:, None]+v-ty) for tx, ty in cibles[:40]], 0)
        cout[S > 0] = 1e9; k = np.unravel_index(cout.argmin(), cout.shape)
        if cout[k] < 1e8 and (best is None or cout[k] < best[0]): best = (cout[k], X[k[1]], Y[k[0]], a)
    return best
cible_rail = {}; pris = collections.Counter(); ratees = []
for r, p in FIXE.items(): pose(r, *p)
x, y, _ = FIXE["MK501"]; occ[int((y-2)/PAS):int((y+2)/PAS), int((x-6.5)/PAS):int((x+6.5)/PAS)] = False   # le module est surélevé : de petites pièces tiennent dessous
# réservé au cuivre des nœuds de commutation et aux passages de puissance
for x0, y0, x1, y1 in ((15.4, 26.7, 22.6, 29), (27.4, 26.7, 39.6, 30), (15.2, 29, 18.7, 34.6), (9.6, 16, 13.4, 24.8), (30.8, 14.6, 32.4, 25), (17.5, 20, 28.6, 25), (28.3, 21, 30.9, 25.2), (13.9, 19.6, 17.4, 25), (38.2, 16.4, 41.6, 24.8), (31.3, 11.4, 34.6, 15.6),
                       (14.6, 1.8, 22.6, 7.4), (14, 11.6, 26.4, 14.2), (3.7, 24, 6.4, 26.2), (45.2, 24.5, 47.9, 26.7)): occ[int(y0/PAS):int(y1/PAS), int(x0/PAS):int(x1/PAS)] = True
BOUTONS = ("SW101", "SW102", "SW103"); LED = {"D1": "3V3", "D101": "LED1", "D102": "LED2", "D201": "DAP", "D202": "ACT"}
for r in LED: x0, y0, x1, y1 = posees[r]; occ[int(y1/PAS):int((y1+2.5)/PAS), int((x0-.3)/PAS):int((x1+.3)/PAS)] = True   # nom de la LED, dessous
for r in BOUTONS: x0, y0, x1, y1 = posees[r]; occ[int((y0-1.8)/PAS):int(y0/PAS), int(x0/PAS):int(x1/PAS)] = True   # nom du bouton, dessus
def remplis(z, points=True):
    reste = [r for r in fps if blk[r] == z and r not in posees and (points or not r.startswith("TP"))]
    tp = [r for r in reste if r.startswith("TP")]; reste = [r for r in reste if r not in tp]
    while reste or tp:
        if reste:
            def prio(r):
                ns = {n for n, *_ in forme[r][0][4]}; lie = sum(1 for n in ns if n not in RAILS and pads.get(n)); a = forme[r][0]
                decoup = r[0] == "C" and ns <= RAILS and any(q[0][0] == "U" and blk[q[0]] == z for n in ns-{"GND"} for q in pads[n])
                return (r[0] == "U" and lie > 0, decoup and fps[r].GetValue() in ("100n", "1u"), lie/len(ns), (a[2]-a[0])*(a[3]-a[1]))
            r = max(reste, key=prio); reste.remove(r)
        else:
            r = tp.pop(0)
            if z == "audio": occ[np.hypot(XX-84.4, YY-8.8) < 7.6] = True   # les points de test restent accessibles, hors du module micro
            for u0, v0, u1, v1 in {"signaux": ((59.5, 3.6, 75, 9.4),), "audio": ((80, 13, 90, 19),)}.get(z, ()): occ[int(v0/PAS):int(v1/PAS), int(u0/PAS):int(u1/PAS)] = True   # noms écrits au dos
        if r[0] == "C":
            rail = [n for n, *_ in forme[r][0][4] if n in RAILS and n != "GND"]
            c = [q for n in rail for q in pads[n] if q[0][0] == "U" and blk[q[0]] == z]
            if c: t = min(c, key=lambda q: pris[q]); pris[t] += 1; cible_rail[r] = t[1:]
        m = cherche(r) or (r.startswith("TP") and cherche(r, (.8, 39, 99.2, 63.2)))   # bloc plein : au plus près, moitié basse
        if m: pose(r, *m[1:])
        else: ratees.append(r); pose(r, 135+4*(len(ratees) % 20), 5+6*(len(ratees)//20), 0)
for x0, y0, x1, y1 in ((1, 38.2, 99, 38.8), (58.2, 1, 58.8, 38.5), (76.4, 1, 77, 21), (58.5, 20.7, 99, 21.3), (63.7, 38.5, 64.3, 63), (8.3, 10.7, 18.8, 12.1), (31, 11, 42, 12.2), (6.6, 7, 8.6, 10.7), (77, 21.3, 87, 25.3), (91, 54, 95.5, 55.8)): occ[int(y0/PAS):int(y1/PAS), int(x0/PAS):int(x1/PAS)] = True   # séparations, titres, IN et USER
YY, XX = np.mgrid[0:NY, 0:NX]*PAS
for x0, x1, y1 in ((1.5, 17.6, 38.2), (52.5, 62.5, 63.3), (77.5, 83, 20.8), (59.5, 67, 20.8), (59.5, 69, 38.2)): occ[int((y1-1.8)/PAS):int(y1/PAS), int(x0/PAS):int(x1/PAS)] = True   # titres des blocs
for zone, l in GRILLES:
    for r in l.split():
        m = cherche(r, zone); m and pose(r, *m[1:])
        if not m: print("grille : pas de place pour", r)
remplis("alimentation", False); remplis("buckboost1", False); remplis("alimentation"); remplis("buckboost1")   # le régulateur d'abord : ses condensateurs doivent rester collés
for r in "Q501 C503".split(): pose(r, *cherche(r)[1:])   # condensateurs collés à leur broche
for z in ("microcontroleur", "debogueur", "audio", "signaux", "interface"): remplis(z)
# Amélioration : le rangement ci-dessus ne revient jamais en arrière. On échange et on déplace les petites pièces tant que les pistes raccourcissent, sans sortir de leur bloc.
MASSIFS = {"BB1_EXT", "BB1_EXT_P", "BB1_EXT_S", "BB1_VIN", "BB1_VOUT", "BB1_SWA", "BB1_SWB", "BB1_SH", "BB1_FM"}; court = lambda n: n.rsplit("/", 1)[-1]
POIDS = lambda n: 3 if any(k in n for k in ("BB1_G", "BB1_L", "_S", "BB1_I", "BB1_FB", "BB1_O", "BB1_X", "OSC", "HP_G")) else 1
def mst(P):
    if len(P) < 2: return 0
    d = [math.hypot(P[0][0]-q[0], P[0][1]-q[1]) for q in P[1:]]; Q = P[1:]; t = 0
    while d:
        i = d.index(min(d)); t += d.pop(i); u, v = Q.pop(i); d = [min(e, math.hypot(u-q[0], v-q[1])) for e, q in zip(d, Q)]
    return t
def rect(r): f = fps[r].GetPosition(); x, y = pcbnew.ToMM(f.x), pcbnew.ToMM(f.y); x0, y0, x1, y1, _ = forme[r][int(fps[r].GetOrientationDegrees() % 360)//90]; return slice(int(max(0, (y+y0-MARGE)/PAS)), math.ceil((y+y1+MARGE)/PAS)), slice(int(max(0, (x+x0-MARGE)/PAS)), math.ceil((x+x1+MARGE)/PAS))
def etat(r): f = fps[r]; p = f.GetPosition(); return pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), int(f.GetOrientationDegrees() % 360)
def ote(r):
    k = rect(r); compte[k] -= 1; occ[k] = fixe[k] | (compte[k] > 0); posees.pop(r)
    for n in {q[0] for q in forme[r][0][4]}: pads[n] = [q for q in pads[n] if q[0] != r]
def cout_net(n): return POIDS(court(n))*mst([q[1:] for q in pads[n]])
def cout_piece(r):   # vers une alimentation large ou une broche imposée : distance à la plus proche seulement
    t = 0
    for n, u, v in ((q.GetNetname(), pcbnew.ToMM(q.GetPosition().x), pcbnew.ToMM(q.GetPosition().y)) for q in fps[r].Pads()):
        if r in CIBLE and n not in RAILS: o, k = CIBLE[r]; q = fps[o].FindPadByNumber(k).GetPosition(); t += 3*math.hypot(u-pcbnew.ToMM(q.x), v-pcbnew.ToMM(q.y))
        elif r in cible_rail and n in RAILS and n != "GND": t += 4*math.hypot(u-cible_rail[r][0], v-cible_rail[r][1])
        elif court(n) in MASSIFS: t += min((math.hypot(u-x_, v-y_) for q, x_, y_ in pads[n] if q != r and q[0] in "QRCJL"), default=0)
    return t
def remet(r, *e): pose(r, *e); compte[rect(r)] += 1
def ameliore():
    global compte, fixe
    import random; random.seed(1); GR_ = {r for _, l in GRILLES for r in l.split()}
    mob = [r for r in fps if r not in FIXE and r in posees and r not in ratees and r[0] in "RCDQ" and r not in ("C503", "C113", "Q501")]
    compte = np.zeros(occ.shape, int); fixe = np.zeros(occ.shape, bool)
    for r in mob: compte[rect(r)] += 1
    for r in posees:
        if r not in mob and r != "MK501": fixe[rect(r)] = True
    fixe |= occ & (compte == 0)
    zone = {r: ZONES[blk[r]] for r in mob}; ns = {r: {q[0] for q in forme[r][0][4] if q[0] and q[0] not in RAILS and court(q[0]) not in MASSIFS} for r in mob}
    fam = collections.defaultdict(list)
    for r in mob: fam[zone[r], fps[r].GetFPID().GetUniStringLibItemName()].append(r)
    fam = [l for l in fam.values() if len(l) > 1]; local = lambda *R: sum(cout_net(n) for n in set().union(*(ns[r] for r in R)))+sum(cout_piece(r) for r in R)
    total = lambda: sum(cout_net(n) for n in pads if n and n not in RAILS and court(n) not in MASSIFS)+sum(map(cout_piece, mob)); avant = total(); N_ = 9000
    for tour in range(5):
        for i in range(N_):
            T = 6*(1-i/N_)**2/(1+2*tour)+.01; l = random.choices(fam, [len(l) for l in fam])[0]; r, q = random.sample(l, 2); av = local(r, q); er, eq = etat(r), etat(q)
            nr, nq = [(e[0], e[1], (e[2]+random.choice((0, 180))) % 360) for e in (eq, er)]
            if any(abs(forme[z][n[2]//90][k]-forme[w][e[2]//90][k]) > .06 for z, n, w, e in ((r, nr, q, eq), (q, nq, r, er)) for k in range(4)): continue   # encombrement différent une fois tourné
            ote(r); ote(q); remet(r, *nr); remet(q, *nq); d = local(r, q)-av
            if d > 0 and random.random() > math.exp(-d/T): ote(r); ote(q); remet(r, *er); remet(q, *eq)
        for r in sorted(mob, key=lambda r: -local(r)):   # puis chacune cherche une meilleure place libre
            av, e = local(r), etat(r); ote(r); m = cherche(r); remet(r, *(m[1:] if m else e))
            if local(r) > av-.01: ote(r); remet(r, *e)
    chevauche[:] = [(r, [q]) for r in posees for q in posees if r < q and "MK501" not in (r, q) and all(posees[r][k]+.05 < posees[q][k+2] and posees[q][k]+.05 < posees[r][k+2] for k in (0, 1))]   # bilan de l'état final seulement
    print(f"amélioration : {avant:.0f} -> {total():.0f} mm pondérés")
ameliore()
CADRES = {n: (x0-.2, y0-.2, x1+.2, y1+.2) for n, (x0, y0, x1, y1) in ZONES.items()}
TITRES = (("BUCK-BOOST + ALIM", 1.5, 37.3), ("STM32G474", 52.8, 62.6), ("DEBUG", 90.9, 56.3), ("SIGNAUX", 59.8, 19.9), ("AUDIO", 78, 19.9), ("INTERFACE", 77.6, 22.1))
def texte(t, x, y, h=1.0, a=0):
    q = pcbnew.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x, y)); q.SetTextSize(V(h, h)); q.SetTextThickness(mm(h*.15)); q.SetLayer(pcbnew.F_SilkS); q.SetTextAngleDegrees(a); b.Add(q)
def trait(c, x0, y0, x1, y1, w): s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetLayer(c); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetWidth(mm(w)); b.Add(s)
RC = 4.0   # rayon des coins, concentriques aux trous de vis
for a in ((RC, 0, L-RC, 0), (L, RC, L, H-RC), (L-RC, H, RC, H), (0, H-RC, 0, RC)): trait(pcbnew.Edge_Cuts, *a, .1)
k = RC*(1-math.sqrt(.5))
for d, m_, e in (((0, RC), (k, k), (RC, 0)), ((L-RC, 0), (L-k, k), (L, RC)), ((L, H-RC), (L-k, H-k), (L-RC, H)), ((RC, H), (k, H-k), (0, H-RC))):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts); s.SetArcGeometry(V(*d), V(*m_), V(*e)); s.SetWidth(mm(.1)); b.Add(s)
for q in ((1, 38.5, 99, 38.5), (58.5, 1, 58.5, 38.5), (76.7, 1, 76.7, 21), (58.5, 21, 99, 21), (64, 38.5, 64, 63)): trait(pcbnew.F_SilkS, *q, .2)   # séparations entre blocs ; rien au bord de la carte, où borniers, prises et vis couperaient le trait
for t, x, y in TITRES: texte(t, x+len(t)*.5, y)
# noms des broches : au dos partout, devant s'il y a la place. sens = côté du texte ; titre = (texte, x, y)
NOMS = {"J102": ("3V3 5V GND GND PW1 PWM2 SCK MISO MOS CRX CTX TX RX PD2 PD3 PD4 PD7 PB4 PB5 PB6", "bh", ("EXTENSION", 50, 49)), "J202": ("3V3 CLK GND DIO", "g", ("SONDE", 90, 38.6)), "J203": ("3V3 CLK GND DIO RST SWO", "g", ("G474", 97, 38.6)),
        "J301": ("GND +", "b", ("ENTREE 3,3-20 V", 13.5, 11.6)), "J302": ("+ GND", "b", ("SORTIE 1,8-20 V 1 A", 36.5, 11.6)), "J501": ("HP GND", "g", ("HP 8 OHMS", 94.6, 14.8)),
        "J601": ("GEN1 GND GEN2 AIN1 GND AIN2", "b", ("SIGNAUX", 67, 8.6)), "J701": ("GND 3V3 SCL SDA", "h", ("OLED SSD1306", 88.2, 36.6)), "MK501": ("GND VDD SD L/R WS SCK", "bh", ("MICRO INMP441", 84.4, 18.2))}
def ecris(t, x, y, a, dos, h=0):   # JLCPCB conseille 1 mm de haut et un trait de 0,15 mm ; 0,8 mm devant, faute de place
    h = h or (1.0 if dos else .8)
    q = pcbnew.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x, y)); q.SetTextSize(V(h, h)); q.SetTextThickness(mm(.15)); q.SetLayer(pcbnew.B_SilkS if dos else pcbnew.F_SilkS); q.SetMirrored(dos); q.SetTextAngleDegrees(a); q.SetKeepUpright(False); b.Add(q)
    w = pcbnew.ToMM(q.GetBoundingBox().GetWidth()); return q
caches = []
def boite(q): u = q.GetBoundingBox(); return [pcbnew.ToMM(v) for v in (u.GetLeft(), u.GetTop(), u.GetRight(), u.GetBottom())]
def libre(q, moi):
    u = q.GetBoundingBox(); u = [pcbnew.ToMM(v) for v in (u.GetLeft(), u.GetTop(), u.GetRight(), u.GetBottom())]
    return all(u[0] > m[2] or u[2] < m[0] or u[1] > m[3] or u[3] < m[1] for r_, m in posees.items() if r_ != moi) and u[0] > .5 and u[1] > .5 and u[2] < L-.5 and u[3] < H-.5
textes = [q for q in b.GetDrawings() if isinstance(q, pcbnew.PCB_TEXT) and q.GetLayer() == pcbnew.F_SilkS]
for r, (noms, sens, titre) in NOMS.items():
    ps = sorted((int(q.GetNumber()), pcbnew.ToMM(q.GetPosition().x), pcbnew.ToMM(q.GetPosition().y)) for q in fps[r].Pads() if q.GetNumber()); noms = noms.split(); assert len(ps) == len(noms), r
    devant = []
    for (n, x_, y_), t in zip(ps, noms):
        c = sens if len(sens) == 1 else (sens[0] if n % 2 else sens[1]) if r == "J102" else ("h" if n <= 3 else "b"); pas_ = 1.3 if r[:3] != "J30" else 2.4
        for dos in (True, False):
            droit = r in ("J301", "J302") or c == "g"; q = ecris(t, x_, y_, 0 if droit else 90, dos, .8 if r in ("J102", "J202", "J203") else 0); bb_ = q.GetBoundingBox(); w, h_ = pcbnew.ToMM(bb_.GetWidth())/2, pcbnew.ToMM(bb_.GetHeight())/2
            q.SetPosition(V(x_-pas_-w if c == "g" else x_, y_+{"g": 0, "b": pas_+h_, "h": -pas_-h_}[c]))
            if not dos:
                if r in ("J301", "J302"): q.SetPosition(V(x_, 11.4))   # sous le corps du bornier
                devant.append(q)
    if r == "MK501" or not all(libre(q, r) for q in devant): [b.Delete(q) for q in devant]
    else:
        print("noms devant :", r); textes += devant
        if r in ("J301", "J302"): textes.append(ecris("IN" if r == "J301" else "OUT", (ps[0][1]+ps[1][1])/2-(r == "J302")*.45, 11.4, 0, False))
    ecris(titre[0], titre[1], titre[2], 0, True, 1.0)
ecris("CARTE ANALOGIQUE  V1.0", 74, 47, 0, True, 1.5); ecris("USB G474", 13.8, 53.2, 0, True, 1.0); ecris("USB SONDE", 71, 53.2, 0, True, 1.0)
for q in ((63.5, 35, 90.9, 35), (90.9, 35, 90.9, 62.3), (90.9, 62.3, 63.5, 62.3), (63.5, 62.3, 63.5, 35)): trait(pcbnew.Dwgs_User, *q, .1)   # place de l'écran OLED, au-dessus du débogueur
for r, f in sorted(fps.items(), key=lambda q: (q[0] not in BOUTONS and q[0] not in LED, not q[0].startswith("TP"))):   # les boutons choisissent leur place en premier
    t = f.Value() if r.startswith("TP") or r in BOUTONS else f.Reference(); t.SetTextSize(V(.8, .8)); t.SetTextThickness(mm(.15)); t.SetVisible(True); t.SetLayer(pcbnew.F_SilkS)
    if r in LED: t.SetLayer(pcbnew.F_Fab); t = ecris(LED[r], 0, 0, 0, False)
    if r in LED or r in BOUTONS: t.SetTextSize(V(.9, .9)); t.SetTextThickness(mm(.15))
    if r.startswith("TP") or r[0] == "H" or r in BOUTONS: f.Reference().SetVisible(False)
    x0, y0, x1, y1 = posees[r]; t.SetTextAngleDegrees(0)
    if r[0] in "RC" and r[1:].isdigit() and x1-x0 < 5 and y1-y0 < 5: t.SetLayer(pcbnew.F_Fab); t.SetPosition(V((x0+x1)/2, (y0+y1)/2))
    else:   # première place libre autour de la pièce ; sinon la référence passe sur le plan de montage (F.Fab)
        xm, ym = (x0+x1)/2, (y0+y1)/2; cadres = list(CADRES.values()) if r.startswith("TP") else [CADRES[blk[r]]]
        for h, l, x, y, *a in [(h, l, *q) for h in ((.9,) if r in LED or r in BOUTONS else (.8, .7)) for l in [len(t.GetText())*(.46*h)+.25] for q in (((xm, y1+.95),) if r in LED else ((xm, y0-.95),) if r in BOUTONS else ((xm, y0-.75) if not r.startswith("TP") else (xm, y1+.65), (xm, y1+.75), (x1+l, ym), (x0-l, ym), (x0+l, y0-.75), (x1-l, y0-.75), (x0+l, y1+.75), (x1-l, y1+.75), (x1+l, y0+.5), (x1+l, y1-.5), (x0-l, y0+.5), (x0-l, y1-.5), (x0-.75, ym, 90), (x1+.75, ym, 90)))]:   # 0,7 mm seulement là où 0,8 ne tient pas
            t.SetTextSize(V(h, h)); t.SetTextThickness(mm(.15 if h > .7 else .12)); t.SetTextAngleDegrees(*a or (0,)); t.SetPosition(V(x, y)); u = boite(t)
            if libre(t, None) and all(u[0] > w[2] or u[2] < w[0] or u[1] > w[3] or u[3] < w[1] for w in map(boite, textes)) and any(u[0] > c[0]+.1 and u[1] > c[1]+.1 and u[2] < c[2]-.1 and u[3] < c[3]-.1 for c in cadres): textes.append(t); break
        else: t.SetTextAngleDegrees(0); t.SetLayer(pcbnew.F_Fab); t.SetPosition(V(xm, ym)); caches.append(r)
print("références sans place sur la sérigraphie :", caches)
# sérigraphie des empreintes : rien sur les pastilles, sinon JLCPCB rogne les traits
def rogne(f, g):
    a, c = g.GetStart(), g.GetEnd(); n = max(2, int(pcbnew.ToMM(g.GetLength())/.1)); ps = [q.GetBoundingBox() for q in f.Pads()]; w = pcbnew.ToMM(g.GetWidth())/2+.15; suite = []
    for i in range(n+2):
        p = pcbnew.VECTOR2I(int(a.x+(c.x-a.x)*i/n), int(a.y+(c.y-a.y)*i/n)) if i <= n else None
        if p and all(p.x < q.GetLeft()-mm(w) or p.x > q.GetRight()+mm(w) or p.y < q.GetTop()-mm(w) or p.y > q.GetBottom()+mm(w) for q in ps): suite.append(p); continue
        if len(suite) > 3: h = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_SEGMENT); h.SetLayer(pcbnew.F_SilkS); h.SetStart(suite[0]); h.SetEnd(suite[-1]); h.SetWidth(g.GetWidth()); f.Add(h)
        suite = []
    f.Delete(g)
for r in ("C353", "C364"): [rogne(fps[r], g) for g in list(fps[r].GraphicalItems()) if g.GetLayer() == pcbnew.F_SilkS and isinstance(g, pcbnew.PCB_SHAPE) and g.GetShape() == pcbnew.SHAPE_T_SEGMENT]
for g in fps["MK501"].GraphicalItems():
    if g.GetLayer() == pcbnew.F_SilkS and isinstance(g, pcbnew.PCB_SHAPE): g.SetLayer(pcbnew.F_Fab)   # des pièces sont soudées sous le module
    if isinstance(g, pcbnew.PCB_TEXT) and g.GetLayer() == pcbnew.F_SilkS: g.SetTextSize(V(.7, .7)); g.SetTextThickness(mm(.12))
b.Save(K+NOM+".kicad_pcb")
pire = sorted(((max(math.dist(p[1:], min((q for q in pads[n] if q[0] != p[0]), key=lambda q: math.dist(q[1:], p[1:]))[1:]) for p in l), n) for n, l in pads.items() if n not in RAILS and len({q[0] for q in l}) > 1), reverse=True)
print(len(posees), "posés | sans place :", ratees, "\nchevauchements :", chevauche, "\nliaisons longues :", [(round(d), n) for d, n in pire[:14]], "\nremplissage %.0f %%" % (occ.mean()*100))
for n in ("GHA", "XA", "OA", "BA", "GLA", "GHB", "XB", "OB", "BB", "GLB"):
    l = [p for k_, v in pads.items() if k_.endswith("BB1_"+n) for p in v]; print("%s %.0f mm" % (n, max(math.dist(p[1:], q[1:]) for p in l for q in l)), end=" | ")
print("\nvers leur broche :", {r: round(min(math.dist((pcbnew.ToMM(q.GetPosition().x), pcbnew.ToMM(q.GetPosition().y)), (pcbnew.ToMM(o.x), pcbnew.ToMM(o.y))) for q in fps[r].Pads() if q.GetNetname() != "GND"), 1) for r, (u_, k_) in CIBLE.items() for o in [fps[u_].FindPadByNumber(k_).GetPosition()]})
print("découplage le plus loin :", sorted(((round(min(math.dist(cible_rail[r], q[1:]) for n in RAILS-{"GND"} for q in pads[n] if q[0] == r), 1), r) for r in cible_rail), reverse=True)[:8])
