"""Ajoute classes de pistes, zones de puissance, plans de masse et vias (Python de KiCad), après placement.py."""
import pcbnew, json, math, os, sys
sys.stdout.reconfigure(encoding="utf-8")
F = os.path.dirname(os.path.abspath(__file__))+"/../kicad/carte_analogique"; mm = pcbnew.FromMM; MM = pcbnew.ToMM
bbn = lambda *l: [f"BB{n}_{x}" for n in (1,) for x in l]
CLASSES = {"Alim": (.4, .15, ["+5V", "+3V3", "+3V3A", "VBUS_DBG", "VBUS_USR", "VREF", "SPK", "HP_SW", "HP_F"]),
           "Puissance": (.4, .15, bbn("EXT", "EXT_P", "FM", "EXT_S", "VIN", "SWA", "SWB", "SH", "VOUT")),
           "Grille": (.3, .15, bbn("GHA", "GHB", "GLA", "GLB")),
           "Commande": (.25, .15, bbn(*"FA FB FC FD FE FG FK FL PG XA XB OA OB BA BB EA EB".split())),
           "USB": (.2, .15, ["USB_G4_D+", "USB_G4_D-", "USB_F1_D+", "USB_F1_D-"])}
base = dict(name="Default", clearance=.15, track_width=.15, via_diameter=.5, via_drill=.3, microvia_diameter=.3, microvia_drill=.1, diff_pair_width=.2, diff_pair_gap=.15, diff_pair_via_gap=.25, wire_width=6, bus_width=12, line_style=0, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", priority=2147483647)
pro = json.load(open(F+".kicad_pro", encoding="utf-8")); pro.setdefault("board", {}).setdefault("design_settings", {})["rules"] = dict(min_clearance=.127, min_track_width=.127, min_via_diameter=.45, min_through_hole_diameter=.3, min_via_annular_width=.1, min_copper_edge_clearance=1.0, min_hole_to_hole=.25, min_hole_clearance=.15, min_text_height=.6, min_text_thickness=.08, min_resolved_spokes=1)
pro["net_settings"] = dict(classes=[base]+[dict(base, name=n, track_width=w, clearance=c, priority=i) for i, (n, (w, c, _)) in enumerate(CLASSES.items())], netclass_patterns=[dict(netclass=n, pattern=p_)  for n, (_, _, l) in CLASSES.items() for x in l for p_ in (x, "/*/"+x)], meta=dict(version=4))
pro["kicad_routing_tools"] = dict(same_net_pad_clearance=.1)   # pas de via dans les pastilles : la soudure y coulerait
json.dump(pro, open(F+".kicad_pro", "w", encoding="utf-8"), indent=2)
b = pcbnew.LoadBoard(F+".kicad_pcb"); nets = {str(n).rsplit("/", 1)[-1]: i for n, i in b.GetNetsByName().items()}   # nom court, sans la feuille
for z in list(b.Zones()): b.Delete(z)
for t in list(b.GetTracks()): b.Delete(t)
C1, C2, C3, C4 = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
CARTE = pcbnew.SHAPE_POLY_SET(); CARTE.NewOutline()   # contour de la carte rentré de 1,02 mm, coins arrondis
for cx, cy, a0 in ((4, 4, 180), (96, 4, 270), (96, 60, 0), (4, 60, 90)):
    for a in range(a0, a0+91, 6): CARTE.Append(mm(cx+2.98*math.cos(math.radians(a))), mm(cy+2.98*math.sin(math.radians(a))))
def zone(net, couche, rects, prio, plein=True, ecart=.2):
    p = pcbnew.SHAPE_POLY_SET()
    for x0, y0, x1, y1 in rects:
        q = pcbnew.SHAPE_POLY_SET(); q.NewOutline(); [q.Append(mm(x), mm(y)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; p.BooleanAdd(q)
    p.BooleanIntersection(CARTE)
    assert p.OutlineCount() == 1, (net, "zone en plusieurs morceaux")
    z = pcbnew.ZONE(b); z.SetLayer(couche); z.SetNet(nets[net]); z.AddPolygon(p.Outline(0)); z.SetAssignedPriority(prio); z.SetLocalClearance(mm(ecart)); z.SetMinThickness(mm(.2))
    z.SetThermalReliefGap(mm(.2)); z.SetThermalReliefSpokeWidth(mm(.4)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if plein else pcbnew.ZONE_CONNECTION_THERMAL); b.Add(z)
for c in (C1, C2, C4): zone("GND", c, [(.8, .8, 99.2, 63.2)], 0, False)
zone("+3V3", C3, [(.8, .8, 99.2, 63.2)], 0, False)
prises = [(MM(p.GetPosition().x), MM(p.GetPosition().y), MM(p.GetBoundingBox().GetWidth())/2, MM(p.GetBoundingBox().GetHeight())/2) for p in b.GetPads()]
via_pos = []
def vias(net, rects, pas, d=.6, t=.3):
    n = 0
    for x0, y0, x1, y1 in rects:
        y = y0
        while y <= y1:
            x = x0
            while x <= x1:
                if all(abs(x-a) > w+d/2+.2 or abs(y-c) > h+d/2+.2 for a, c, w, h in prises) and all((x-u)**2+(y-v)**2 > .8**2 for u, v in via_pos):
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); v.SetWidth(mm(d)); v.SetDrill(mm(t)); v.SetNet(nets[net]); b.Add(v); via_pos.append((x, y)); n += 1
                x += pas
            y += pas
    return n
bilan = {}; regles = []
def reserve(net, rects, c=C1):   # aucune piste d'un autre net ne coupe ce cuivre, sauf celles des pastilles qui sont dedans
    p = pcbnew.SHAPE_POLY_SET()
    for x0, y0, x1, y1 in rects:
        q = pcbnew.SHAPE_POLY_SET(); q.NewOutline(); [q.Append(mm(x), mm(y)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; p.BooleanAdd(q)
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); nom = ("R_" if c == C1 else "RB_")+net; z.SetLayer(c); z.AddPolygon(p.Outline(0)); z.SetZoneName(nom)
    for f in (z.SetDoNotAllowTracks, z.SetDoNotAllowVias, z.SetDoNotAllowPads, z.SetDoNotAllowFootprints, z.SetDoNotAllowZoneFills): f(False)
    b.Add(z); ok = {net}
    for a in b.GetPads():
        r = a.GetBoundingBox()
        if a.GetNetname() and any(MM(r.GetRight()) > x0 and MM(r.GetLeft()) < x1 and MM(r.GetBottom()) > y0 and MM(r.GetTop()) < y1 for x0, y0, x1, y1 in rects): ok.add(a.GetNetname())
    regles.append(f"""(rule "{nom}" (layer "{b.GetLayerName(c)}") (constraint disallow track) (condition "A.intersectsArea('{nom}')"""+"".join(f" && A.NetName != '{o}'" for o in sorted(ok))+'"))')
V5 = [(49.4, 28.2, 51.6, 30.8), (51.2, 26.4, 58.2, 29.45), (56.9, 26.4, 58.2, 31.2)]; zone("+5V", C1, V5, 5); reserve("+5V", V5)   # petit plan 5 V autour du régulateur
for n_, r_ in (("HP_SW", [(79.4, 8.3, 83.1, 9.7)]), ("HP_F", [(84.25, 8.4, 85.3, 10.8), (84.25, 9.7, 92.3, 10.8), (90.7, 9, 92.3, 16.7), (88.8, 15.3, 92.3, 16.05)]), ("SPK", [(93.7, 9, 95.2, 16.7), (93.7, 9.2, 98.5, 11.1)])): zone(n_, C1, r_, 5); reserve(n_, r_)   # courant du haut-parleur : rectangles pleins plutôt que des pistes de condensateur à condensateur
z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(C2); z.SetZoneName("PLAN_DE_MASSE")   # aucune piste sur la couche de masse
for x, y in ((0, 0), (100, 0), (100, 64), (0, 64)): z.AppendCorner(pcbnew.VECTOR2I(mm(x), mm(y)), -1)
z.SetDoNotAllowTracks(True); [f(False) for f in (z.SetDoNotAllowVias, z.SetDoNotAllowPads, z.SetDoNotAllowFootprints, z.SetDoNotAllowZoneFills)]; b.Add(z)
for n in (1,):
    d = 50*(n-1); T = lambda l: [(x0+d, y0, x1+d, y1) for x0, y0, x1, y1 in l]; N = f"BB{n}_"
    for net, c, r in (("EXT", C1, [(14.6, 1.8, 19.2, 7.4), (14.6, 1.8, 22.6, 4)]), ("EXT_P", C1, [(21.4, 4.7, 22.7, 8.9), (21.4, 7, 26.3, 8.9), (23.3, 7, 26, 12.2)]), ("FM", C1, [(22.9, 1.2, 30.1, 2.9)]), ("EXT_S", C1, [(26.7, 7, 30.2, 8.9), (26.4, 7.6, 27.7, 10.9)]),
                      ("VIN", C1, [(27.3, 11.8, 28.8, 14.4), (14, 13.1, 28.8, 14.4), (14, 13.1, 15.4, 24.9), (.8, 15.4, 15.4, 24.9), (15, 19.7, 17.25, 24.9)]), ("VIN", C3, [(.8, 11.7, 15.9, 26.5), (.8, 11.7, 27.6, 14.6)]),
                      ("SWA", C1, [(15.4, 25.3, 22.6, 29.5), (15.2, 29, 21.9, 35)]), ("SH", C1, [(17.6, 20.2, 20, 23.2), (19.6, 21, 28.5, 24.9), (28.3, 21.2, 30.75, 22.45)]), ("SWB", C1, [(27.4, 25.3, 34.6, 29.5), (27.4, 26.7, 39.6, 29.9), (27.4, 29, 33.8, 35)]),
                      ("VOUT", C1, [(41.6, 3, 45.4, 15.9), (30.9, 14.9, 33.9, 20.8), (31.2, 20.6, 33.9, 24.9), (32.4, 15.4, 36, 15.9), (30.9, 15.4, 50.4, 16.1), (39.2, 15.4, 50.4, 25.3), (36.2, 23, 50.4, 25.3)]), ("VOUT", C3, [(27.8, 12, 50.4, 26.5)])):
        zone(N+net, c, T(r), 5)
        if c == C1: reserve(N+net, T(r))
    for net, r, p in (("VIN", [(10, 16.4, 13, 24.4), (16.6, 13.7, 26.6, 13.8)], 1.1), ("VOUT", [(39.6, 16.6, 41.8, 24.6), (31.3, 15.2, 31.6, 16.4), (31.3, 19.8, 31.6, 20.5)], 1.1)):
        k = vias(N+net, T(r), p); bilan[N+net] = bilan.get(N+net, 0)+k
    bilan["GND"] = bilan.get("GND", 0)+vias("GND", T([(18.7, 15.6, 19.3, 19.2), (36.6, 17, 37.4, 22), (23.4, 14.8, 26.6, 15.6), (17.7, 10, 18.4, 12), (50.7, 11.6, 50.9, 14)]), .95)   # les deux derniers : écrêteurs D311 et D312
p = b.FindFootprintByReference("U1").FindPadByNumber("7").GetPosition()   # chaleur du régulateur vers les plans de masse
for dx, dy in ((-.7, -.4), (0, -.4), (.7, -.4), (-.7, .4), (0, .4), (.7, .4)):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(p.x+mm(dx), p.y+mm(dy))); v.SetWidth(mm(.5)); v.SetDrill(mm(.3)); v.SetNet(nets["GND"]); b.Add(v)
for f in b.GetFootprints():
    if f.GetReference() in ("C353", "C364"):   # masse des gros condensateurs, au milieu d'une zone de puissance
        x, y = (MM(v) for v in f.FindPadByNumber("2").GetPosition())
        r = (x-2.6, y-2.3, x+2.6, y+3.7); zone("GND", C1, [r], 6)   # rectangle plein, prioritaire sur la zone de puissance
        bilan["GND"] += vias("GND", [(x-2, y-1.7, x-1.4, y+2.2), (x+1.6, y-1.7, x+2.1, y+2.2), (x-2, y+3.1, x+2.1, y+3.2)], 1)
# Liaisons posées à la main, que l'autorouteur garde telles quelles : grilles, découplage, reset
P = lambda r, n: next((MM(q.GetPosition().x), MM(q.GetPosition().y)) for q in b.FindFootprintByReference(r).Pads() if q.GetNumber() == str(n))
def lien(net, w, pts, c=C1):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(mm(x0), mm(y0))); t.SetEnd(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetWidth(mm(w)); t.SetLayer(c); t.SetNet(nets[net]); b.Add(t); poses_.append((net, c, w, (x0, y0), (x1, y1)))
def trou(net, x, y, d=.5, t=.3): v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); v.SetWidth(mm(d)); v.SetDrill(mm(t)); v.SetNet(nets[net]); b.Add(v); via_pos.append((x, y))
poses_ = []; PASTILLES = [(q.GetNetname().rsplit("/", 1)[-1], *(MM(v) for v in (q.GetBoundingBox().GetLeft(), q.GetBoundingBox().GetTop(), q.GetBoundingBox().GetRight(), q.GetBoundingBox().GetBottom()))) for q in b.GetPads()]
def dist_seg(x, y, a, c): u = ((x-a[0])*(c[0]-a[0])+(y-a[1])*(c[1]-a[1]))/(((c[0]-a[0])**2+(c[1]-a[1])**2) or 1); u = min(1, max(0, u)); return math.hypot(x-a[0]-u*(c[0]-a[0]), y-a[1]-u*(c[1]-a[1]))
def via_pres(r, n):   # via au plus près d'une pastille, vers son plan
    x, y = P(r, n); net = next(q.GetNetname().rsplit("/", 1)[-1] for q in b.FindFootprintByReference(r).Pads() if q.GetNumber() == str(n)); o = [P(r, k) for k in "12" if k != str(n)][0]; ax = math.atan2(y-o[1], x-o[0])
    for d in (.85, .9, 1, 1.15, 1.3, 1.5, 1.7):
        for a in (0, .5, -.5, 1, -1, 1.57, -1.57):
            u, v = x+d*math.cos(ax+a), y+d*math.sin(ax+a)
            if all(math.hypot(max(x0-u, 0, u-x1), max(y0-v, 0, v-y1)) > .25+(.1 if m_ == net else .17) for m_, x0, y0, x1, y1 in PASTILLES) and all(math.hypot(u-p, v-q) > .75 for p, q in via_pos) and all(dist_seg(u, v, s, e) > .25+w/2+(0 if m_ == net else .17) for m_, _, w, s, e in poses_):
                lien(net, .4, [(x, y), (u, v)]); trou(net, u, v); return d
    print("pas de via possible près de", r, n)
G = P("Q302", 1); c = P("C303", 1); r = P("R303", 2); v1, v2 = ((G[0]+.3+c[0]-.4)/2, G[1]+.05), (r[0]-.92, r[1])
lien("BB1_GLA", .3, [G, v1, c]); trou("BB1_GLA", *v1); lien("BB1_GLA", .3, [r, v2]); trou("BB1_GLA", *v2); lien("BB1_GLA", .3, [v2, (v2[0], v2[1]+1), (v1[0], v1[1]), ], C4)
lien("BB1_GLB", .3, [P("Q304", 1), P("R310", 2)]); lien("BB1_GHA", .3, [P("C307", 2), P("Q301", 1)]); lien("BB1_GHB", .3, [P("C305", 2), P("Q303", 1)])
# quartz du G474 : tout sur le dessus, condensateurs entre le quartz et la puce
lien("G4_OSC_OUT", .15, [(41.7, 48.3), (42.9, 48.3), (43.17, 48.03), (44.6, 48.03), (45.13, 47.5), P("Y101", 3) if abs(P("Y101", 3)[0]-47) < .3 else P("Y101", 1)])
lien("G4_OSC_IN", .15, [(41.7, 48.8), (43, 48.8), (43.17, 48.97), (44.6, 48.97), (44.97, 48.6), (47.9, 48.6), P("Y101", 1) if abs(P("Y101", 3)[0]-47) < .3 else P("Y101", 3)])
# USB du G474 : les deux côtés de la prise réunis, traversée de l'écrêteur, puis paire à 0,2 mm d'écart dessous. D+ arrive par l'intérieur de la puce et D- par l'extérieur : c'est là que la paire se croise
lien("USB_G4_D-", .2, [(13.25, 56.25), (13.25, 55.35), (14.25, 55.35), (14.25, 56.25)]); lien("USB_G4_D-", .2, [(13.95, 55.35), (13.95, 50.4), (14.2, 50.15), (16.2, 50.15), (18.85, 52.8), (26.3, 52.8)])   # tout droit sur le dessus, sans via : D- arrive au-dessus de D+ des deux côtés
lien("USB_G4_D+", .2, [(13.75, 56.25), (13.75, 57.3), (14.75, 57.3), (14.75, 55.5), (15.86, 54.39), (15.86, 51.69), (17.37, 53.2), (24.4, 53.2), (24.5, 53.3), (26.3, 53.3)])
lien("GND", .3, [(14.91, 51.69), (14.91, 50.95)]); trou("GND", 14.91, 50.95); lien("VBUS_USR", .3, [(14.91, 53.99), (14.91, 52.85)]); trou("VBUS_USR", 14.91, 52.85)
lien("VBUS_USR", .6, [(11.6, 56.25), (11.6, 55.2), (11.17, 54.77), (11.17, 52.3), (10.2, 51.33), (9.14, 51.06)])   # tout le courant de la prise
# 5 V des deux prises jusqu'au régulateur et au connecteur d'extension : 0,6 mm, vias doublés
def saut(net, *p): [trou(net, x, y) for x, y in p]
lien("+5V", .6, [(8.19, 49.19), (8.19, 47.6), (7.75, 47.6), (8.6, 47.6)]); saut("+5V", (7.75, 47.6), (8.6, 47.6))   # descend tout de suite dans la couche de puissance
zone("+5V", C3, [(6.6, 27.2, 9.4, 48.6), (6.6, 27.2, 51.4, 29.2), (49.2, 27.2, 51.4, 31), (6.6, 45.4, 23.2, 47.4), (21.6, 45.4, 23.2, 60.4), (20.5, 58.2, 23.2, 60.4)], 5)   # îlot 5 V : prise USB du G474, régulateur, connecteur d'extension
zone("+5V", C3, [(56.6, 29.2, 58.4, 34.6), (56.6, 32.8, 64.6, 34.6), (63, 32.8, 64.6, 51.4), (63, 49.4, 66.2, 51.4)], 5)   # îlot 5 V : régulateur, prise USB de la sonde
zone("+3V3A", C3, [(32, 36.2, 51, 40.2)], 5)   # îlot 3,3 V analogique : un seul via par pastille
saut("+5V", (49.9, 30.1), (50.6, 30.1)); saut("+5V", (57.4, 29.9), (57.4, 30.6)); saut("+5V", (64.9, 50.1), (65.4, 50.6)); lien("+5V", .6, [(64.9, 50.1), (66.69, 51.69)])
lien("VBUS_DBG", .6, [(68.6, 56.25), (68.6, 54.51), (67.65, 53.56)]); lien("VBUS_DBG", .4, [(68.6, 56.25), (68.6, 56.85), (69.35, 57.65), (72.65, 57.65), (73.25, 57.05), (73.25, 56.4), (73.4, 56.25), (73.4, 55.6), (73.75, 55.25), (75.45, 55.25), (76.1, 55.9)])
lien("VBUS_DBG", .35, [(76.1, 55.9), (76.1, 56), (76.47, 56.38)]); lien("VBUS_DBG", .4, [(76.47, 56.38), (76.47, 56.68), (77.05, 57.25), (80.25, 57.25), (81.95, 58.95)]); trou("VBUS_DBG", 74.75, 55.25); lien("VBUS_DBG", .4, [(74.75, 55.25), (74.55, 55.25), (72.35, 53.05)], pcbnew.In2_Cu); trou("VBUS_DBG", 72.35, 53.05); lien("VBUS_DBG", .4, [(72.35, 53.05), (71.9, 53.5), (71.9, 54)])
# mesure du shunt : paire serrée au dos, loin des commandes, jusqu'aux résistances d'entrée collées au G474
trou("BB1_SH_N", 25, 19.05); trou("BB1_SH_P", 25, 19.95); lien("BB1_SH_N", .2, [P("NT302", 2), (25, 19.05)]); lien("BB1_SH_P", .2, [P("NT301", 2), (25, 19.95)])
a, c = P("R354", 1), P("R351", 1); a, c = (a[0]+.12, a[1]-.78), (c[0], c[1]-.85)
lien("BB1_SH_P", .2, [(25, 19.95), (24.5, 19.45), (24.5, 18.4), (25, 17.9), (34.9, 17.9), (35.9, 18.9), (35.9, 35.9), (36.2, 36.2), (c[0]-.55, 36.2), c], C4); trou("BB1_SH_P", *c); lien("BB1_SH_P", .2, [c, P("R351", 1)])
lien("BB1_SH_N", .2, [(25, 19.05), (25, 18.65), (25.35, 18.3), (34.73, 18.3), (35.5, 19.07), (35.5, 36.07), (36.03, 36.6), (a[0]-.2, 36.6), a], C4); trou("BB1_SH_N", *a); lien("BB1_SH_N", .2, [a, P("R354", 1)])
def masse(u, k, d=1.3):   # via au pied d'une broche de masse, vers le milieu de la puce
    x, y = P(u, k); c = b.FindFootprintByReference(u).GetPosition(); p_ = next(q for q in b.FindFootprintByReference(u).Pads() if q.GetNumber() == str(k)).GetBoundingBox(); u_ = (math.copysign(d, MM(c.x)-x), 0) if p_.GetWidth() > p_.GetHeight() else (0, math.copysign(d, MM(c.y)-y))
    lien("GND", .3, [(x, y), (x+u_[0], y+u_[1])]); trou("GND", x+u_[0], y+u_[1])
for u, k in (("U201", 8), ("U201", 23), ("U201", 35), ("U201", 47), ("U102", 4), ("U601", 4)): masse(u, k)
def broche(u, k, r, n, w=.25, net="+3V3"):   # sort droit de la puce, puis rejoint le condensateur
    x, y = P(u, k); cx, cy = P(r, n); h = min((abs(y-MM(b.FindFootprintByReference(u).GetPosition().y)), "x"), (abs(x-MM(b.FindFootprintByReference(u).GetPosition().x)), "y"))[1]
    s = 1.15; e = (x+math.copysign(s, x-MM(b.FindFootprintByReference(u).GetPosition().x)), y) if h == "x" else (x, y+math.copysign(s, y-MM(b.FindFootprintByReference(u).GetPosition().y))); k_ = abs(cx-e[0])-abs(cy-e[1])
    m_ = (cx-math.copysign(abs(cy-e[1]), cx-e[0]), e[1]) if k_ > 0 else (e[0], cy-math.copysign(abs(cx-e[0]), cy-e[1])); lien(net, w, [(x, y), e, m_, (cx, cy)])
for u, k, r in (("U101", 6, "C101"), ("U101", 24, "C102"), ("U101", 49, "C103"), ("U101", 64, "C104"), ("U101", 75, "C105"), ("U201", 24, "C203"), ("U201", 36, "C204"), ("U201", 48, "C201")): broche(u, k, r, 1)
broche("U101", 14, "C116", 1, .15, "NRST"); broche("U101", 37, "C109", 1, .25, "+3V3A"); broche("U101", 36, "C111", 1, .25, "VREF")
# connecteur d'extension : 13 liaisons directes (PB6, de trop dans le canal, passe dessous) sur le dessus, sans via. Rang du haut en face, rang du bord entre deux pastilles
L_ = [(q.GetNetname(), int(q.GetNumber())) for q in b.FindFootprintByReference("J102").Pads() if 5 <= int(q.GetNumber()) <= 17]; L_ = [(n, k, next(MM(q.GetPosition().x) for q in b.FindFootprintByReference("U101").Pads() if q.GetNetname() == n), *P("J102", k)) for n, k in L_]
L_ = [(n, k, xp, xt-(1.27 if k % 2 else 0), xt, yt) for n, k, xp, xt, yt in L_]; faits = []
droit = lambda l: abs(l[2]-l[3]) < (.1 if l[1] % 2 else .87)   # la broche tombe déjà sur sa pastille ou entre les deux bonnes
for n, k, xp, xc, xt, yt in filter(droit, L_): lien(n, .15, [(xp, 56.0), (xp, 58.2), (xc, 58.3), (xc, yt-1.27), (xt, yt)] if k % 2 else [(xp, 56.0), (xp, yt-.4), (xt, yt)])
L_ = [l for l in L_ if not droit(l)]
for n, k, xp, xc, xt, yt in sorted((l for l in L_ if l[3] > l[2]), key=lambda l: -l[2])+sorted((l for l in L_ if l[3] <= l[2]), key=lambda l: l[2]):
    u, w = min(xp, xc)-.29, max(xp, xc)+.29; niv = max([e+1 for a_, c_, e in faits if a_ < w and c_ > u], default=0); faits.append((min(xp, xc), max(xp, xc), niv)); y = 57.01+.3*niv
    lien(n, .15, [(xp, 56.0), (xp, y), (xc, y)]+([(xc, yt-1.27), (xt, yt)] if k % 2 else [(xt, yt)]))
lien("+3V3", .25, [(40, 56.0), (40, 56.5), P("C106", 1)])
print("extension : niveaux utilisés", max(f_[2] for f_ in faits)+1)
# bloc signaux : borne, résistance, condensateur, diode, dans l'ordre et sans via
for n_, *p_ in (("AIN2_EXT", (73.3, 2.4), (73.18, 5.43)), ("AIN2", (72.17, 5.43), (72.17, 9.14), (71.6, 9.14), (70.58, 10.16), (69.93, 10.16)), ("AIN1_EXT", (68.22, 2.4), (67.68, 2.94), (67.68, 5.67)), ("AIN1", (67.68, 6.69), (67.68, 9.2), (68.25, 9.2), (68.64, 9.59), (68.64, 12.69)),
                ("GEN1", (60.6, 2.4), (60.42, 2.58), (60.42, 5.67)), ("GEN1_R", (60.42, 6.69), (60.42, 10.91), (60.17, 11.16)), ("GEN1_B", (60.13, 12.19), (60.13, 15.56)), ("GEN2", (65.68, 2.4), (64.67, 3.41), (64.67, 5.67)), ("GEN2_R", (64.67, 6.69), (64.67, 9.91), (63.42, 11.16)),
                ("GEN2_B", (63.42, 12.19), (63.42, 14.55), (64.43, 15.56), (65.55, 15.56), (65.55, 16.82))): lien(n_, .2, p_)
# ampli audio
lien("HP_SW", .4, [(84.39, 15.69), (84.39, 15.2), (83.13, 13.94), (83.13, 9.54), (82.63, 9.04)]); lien("HP_RC", .3, [(88.19, 15.67), (88.19, 16.3), (88.69, 16.8), (89.8, 16.8), (90.85, 17.85)]); lien("HP_GL", .25, [(81.5, 17.92), (83.1, 17.92), (83.45, 17.57), (83.45, 17.9), (84.3, 18.75), (86.6, 18.75), (87.67, 17.68)])
lien("HP_GH", .25, [(80.17, 15.68), (80.09, 15.6), (77.92, 15.6), (77.1, 14.78), (77.1, 8.49), (77.89, 7.7), (78.19, 7.7)]); lien("MIC_SD", .15, [(86.94, 5), (86.94, 7.9)]); lien("+3V3", .6, [(78.19, 9.6), (78.19, 11.69)]); via_pres("C503", 1)
for r in "C101 C102 C103 C105 C106 C201 C202 C203 C204 C209 C4".split(): via_pres(r, 1); via_pres(r, 2)
for r, k in (("C109", 1), ("C110", 1), ("C108", 1)): via_pres(r, k)
via_pres("FB101", next(q.GetNumber() for q in b.FindFootprintByReference("FB101").Pads() if q.GetNetname().endswith("+3V3A"))); via_pres("FB101", next(q.GetNumber() for q in b.FindFootprintByReference("FB101").Pads() if q.GetNetname().endswith("+3V3")))
for r in "C107 C108 C109 C110 C112 C113 C116 C114 C115 C206 C207 C301 C503 C601 C350 C360 C3 C1 C5 C205 C208".split(): via_pres(r, 2)
for f in b.GetFootprints():
    if f.GetReference()[0] in "QH" or f.GetReference()[:2] == "NT" or f.GetReference() == "U1" or f.GetValue() in ("10u/50V", "10m 1%"):
        for p in f.Pads(): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
for f in b.GetFootprints():
    if f.GetValue() == "220u/35V":   # contour JLC invalide : corps + pastilles
        for g in list(f.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_CrtYd: f.Delete(g)
        x, y = MM(f.GetPosition().x), MM(f.GetPosition().y); s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_POLY); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(mm(.05)); s.SetFilled(False)
        s.SetPolyPoints([pcbnew.VECTOR2I(mm(x+a), mm(y+c)) for a, c in ((-4.3, -4.4), (-1, -4.4), (-1, -6.1), (1, -6.1), (1, -4.4), (4.3, -4.4), (4.3, 4.4), (1, 4.4), (1, 6.1), (-1, 6.1), (-1, 4.4), (-4.3, 4.4))]); f.Add(s)
ou = lambda x, l: "("+" || ".join(f"{x}.NetName == '*{n}'" for n in l)+")"
MESURES = ('BB1_I?', 'BB1_VIN_S', 'BB1_VOUT_S', 'AIN1', 'AIN2', 'VREF'); COMMUTE = ('BB1_G??', 'BB1_HI?', 'BB1_LI?', 'BB1_SW?', 'HP_H', 'HP_L', 'HP_SW', 'MIC_SCK', 'QSPI_CLK')
# deuxième couche intérieure réservée à la puissance : 3,3 V, 5 V, entrée et sortie du convertisseur, aucun signal
regles.append('(rule "couche de puissance" (layer "In2.Cu") (constraint disallow track) (condition "'+" && ".join(f"A.NetName != '{n}'" for n in ("GND", "+3V3", "+3V3A", "+5V", "BB1_VIN", "BB1_VOUT", "VBUS_DBG", "/usb/VBUS_DBG"))+'"))')
regles.append("""(rule "pastilles des prises au bord" (constraint edge_clearance (min 0.3mm)) (condition "A.Type == 'Pad'"))""")
regles.append(f"""(rule "mesures loin des commandes" (constraint clearance (min 0.5mm)) (condition "A.Type == 'track' && B.Type == 'track' && {ou('A', MESURES)} && {ou('B', COMMUTE)}"))""")
open(F+".kicad_dru", "w", encoding="utf-8").write("(version 1)\n"+"\n".join(regles)+"\n")
centre = pcbnew.VECTOR2I(mm(98.5), mm(73))   # carte de 100 x 64 au milieu de la page A4 (297 x 210) ; tout le reste du script compte depuis le coin de la carte
for o in list(b.GetFootprints())+list(b.GetDrawings())+list(b.GetTracks())+list(b.Zones()): o.Move(centre)
b.GetDesignSettings().SetCopperLayerCount(4); b.Save(F+".kicad_pcb"); json.dump(pro, open(F+".kicad_pro", "w", encoding="utf-8"), indent=2)
b2 = pcbnew.LoadBoard(F+".kicad_pcb"); assert pcbnew.ZONE_FILLER(b2).Fill(b2.Zones()), "remplissage des zones"; b2.Save(F+".kicad_pcb"); json.dump(pro, open(F+".kicad_pro", "w", encoding="utf-8"), indent=2)   # zones remplies : KiCad montre le vrai cuivre
print("vias de puissance :", bilan)
