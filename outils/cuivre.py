"""Ajoute classes de pistes, zones de puissance, plans de masse et vias (Python de KiCad), après placement.py."""
import pcbnew, json, math, os, sys
sys.stdout.reconfigure(encoding="utf-8")
F = os.path.dirname(os.path.abspath(__file__))+"/../kicad/carte_analogique"; mm = pcbnew.FromMM; MM = pcbnew.ToMM
bbn = lambda *l: [f"BB{n}_{x}" for n in (1,) for x in l]
CLASSES = {"Alim": (.4, .15, ["+5V", "+3V3", "+3V3A", "VBUS_DBG", "VBUS_USR", "VREF", "SPK", "HP_SW", "HP_F"]),
           "Puissance": (.4, .15, bbn("EXT", "EXT_P", "FM", "EXT_S", "VIN", "SWA", "SWB", "SH", "VOUT")),
           "Grille": (.3, .15, bbn("GHA", "GHB", "GLA", "GLB")),
           "USB": (.2, .15, ["USB_G4_D+", "USB_G4_D-", "USB_F1_D+", "USB_F1_D-"])}
base = dict(name="Default", clearance=.15, track_width=.15, via_diameter=.5, via_drill=.3, microvia_diameter=.3, microvia_drill=.1, diff_pair_width=.2, diff_pair_gap=.15, diff_pair_via_gap=.25, wire_width=6, bus_width=12, line_style=0, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", priority=2147483647)
pro = json.load(open(F+".kicad_pro", encoding="utf-8")); pro.setdefault("board", {}).setdefault("design_settings", {})["rules"] = dict(min_clearance=.127, min_track_width=.127, min_via_diameter=.45, min_through_hole_diameter=.3, min_via_annular_width=.1, min_copper_edge_clearance=.5, min_hole_to_hole=.25, min_hole_clearance=.15, min_text_height=.6, min_text_thickness=.08, min_resolved_spokes=1)
pro["net_settings"] = dict(classes=[base]+[dict(base, name=n, track_width=w, clearance=c, priority=i) for i, (n, (w, c, _)) in enumerate(CLASSES.items())], netclass_patterns=[dict(netclass=n, pattern=p_)  for n, (_, _, l) in CLASSES.items() for x in l for p_ in (x, "/*/"+x)], meta=dict(version=4))
pro["kicad_routing_tools"] = dict(same_net_pad_clearance=.1)   # pas de via dans les pastilles : la soudure y coulerait
json.dump(pro, open(F+".kicad_pro", "w", encoding="utf-8"), indent=2)
b = pcbnew.LoadBoard(F+".kicad_pcb"); nets = {str(n).rsplit("/", 1)[-1]: i for n, i in b.GetNetsByName().items()}   # nom court, sans la feuille
for z in list(b.Zones()): b.Delete(z)
for t in list(b.GetTracks()): b.Delete(t)
C1, C2, C3, C4 = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
CARTE = pcbnew.SHAPE_POLY_SET(); CARTE.NewOutline()   # contour de la carte rentré de 0,8 mm, coins arrondis
for cx, cy, a0 in ((4, 4, 180), (96, 4, 270), (96, 60, 0), (4, 60, 90)):
    for a in range(a0, a0+91, 6): CARTE.Append(mm(cx+3.2*math.cos(math.radians(a))), mm(cy+3.2*math.sin(math.radians(a))))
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
z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(C2); z.SetZoneName("PLAN_DE_MASSE")   # aucune piste sur la couche de masse
for x, y in ((0, 0), (100, 0), (100, 64), (0, 64)): z.AppendCorner(pcbnew.VECTOR2I(mm(x), mm(y)), -1)
z.SetDoNotAllowTracks(True); [f(False) for f in (z.SetDoNotAllowVias, z.SetDoNotAllowPads, z.SetDoNotAllowFootprints, z.SetDoNotAllowZoneFills)]; b.Add(z)
for n in (1,):
    d = 50*(n-1); T = lambda l: [(x0+d, y0, x1+d, y1) for x0, y0, x1, y1 in l]; N = f"BB{n}_"
    for net, c, r in (("EXT", C1, [(14.6, 1.8, 19.2, 7.4), (14.6, 1.8, 22.6, 4)]), ("EXT_P", C1, [(21.4, 4.7, 22.7, 8.9), (21.4, 7, 26.3, 8.9), (23.3, 7, 26, 12.2)]), ("FM", C1, [(22.9, 1.2, 30.1, 2.9)]), ("EXT_S", C1, [(26.7, 7, 30.2, 8.9), (26.4, 7.6, 27.7, 10.9)]),
                      ("VIN", C1, [(27.3, 11.8, 28.8, 14.4), (14, 13.1, 28.8, 14.4), (14, 13.1, 15.4, 24.9), (.8, 15.4, 15.4, 24.9), (15, 19.7, 17.25, 24.9)]), ("VIN", C3, [(.8, 11.7, 15.9, 26.5), (.8, 11.7, 27.6, 14.6)]),
                      ("SWA", C1, [(15.4, 25.3, 22.6, 29.5), (15.2, 29, 21.9, 35)]), ("SH", C1, [(17.6, 20.2, 20, 23.2), (19.6, 21, 28.5, 24.9), (28.3, 21.2, 30.75, 22.45)]), ("SWB", C1, [(27.4, 25.3, 34.6, 29.5), (27.4, 26.7, 39.6, 29.9), (27.4, 29, 33.8, 35)]),
                      ("VOUT", C1, [(31.4, 3, 35.4, 15.9), (31.4, 11.8, 37.5, 15.9), (30.9, 14.6, 33.9, 20.8), (31.2, 20.6, 33.9, 24.9), (30.9, 14.7, 50.4, 16), (37.9, 14.7, 50.4, 25.3), (36.2, 23, 50.4, 25.3)]), ("VOUT", C3, [(27.8, 12, 50.4, 26.5)])):
        zone(N+net, c, T(r), 5)
        if c == C1: reserve(N+net, T(r))
    for net, r, p in (("VIN", [(10, 16.4, 13, 24.4), (16.6, 13.7, 26.6, 13.8)], 1.1), ("VOUT", [(38.4, 16.6, 41.4, 24.6), (31.3, 15.2, 31.6, 20.5)], 1.1)):
        k = vias(N+net, T(r), p); bilan[N+net] = bilan.get(N+net, 0)+k
    bilan["GND"] = bilan.get("GND", 0)+vias("GND", T([(18.7, 15.6, 19.3, 19.2), (36.6, 17, 37.4, 22), (23.4, 14.8, 26.6, 15.6), (17.7, 10, 18.4, 12), (41.2, 12.2, 42.2, 13.9)]), .95)   # les deux derniers : écrêteurs D311 et D312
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
    for d in (.85, .9, 1, 1.15, 1.3):
        for a in (0, .5, -.5, 1, -1, 1.57, -1.57):
            u, v = x+d*math.cos(ax+a), y+d*math.sin(ax+a)
            if all(math.hypot(max(x0-u, 0, u-x1), max(y0-v, 0, v-y1)) > .25+(.1 if m_ == net else .17) for m_, x0, y0, x1, y1 in PASTILLES) and all(math.hypot(u-p, v-q) > .75 for p, q in via_pos) and all(dist_seg(u, v, s, e) > .25+w/2+(0 if m_ == net else .17) for m_, _, w, s, e in poses_):
                lien(net, .4, [(x, y), (u, v)]); trou(net, u, v); return d
    print("pas de via possible près de", r, n)
G = P("Q302", 1); c = P("C303", 1); r = P("R303", 2); v1, v2 = ((G[0]+.3+c[0]-.4)/2, G[1]+.05), (r[0]-.92, r[1])
lien("BB1_GLA", .3, [G, v1, c]); trou("BB1_GLA", *v1); lien("BB1_GLA", .3, [r, v2]); trou("BB1_GLA", *v2); lien("BB1_GLA", .3, [v2, (v2[0], v2[1]+1), (v1[0], v1[1]), ], C4)
lien("BB1_GLB", .3, [P("Q304", 1), P("R310", 2)]); lien("BB1_GHA", .3, [P("C307", 2), P("Q301", 1)]); lien("BB1_GHB", .3, [P("C305", 2), P("Q303", 1)])
# quartz du G474 : tout sur le dessus, condensateurs entre le quartz et la puce
lien("G4_OSC_IN", .15, [(29.5, 56.68), (29.5, 57.4), (28.2, 58.7), (27.85, 58.7), (28.45, 59.3), (28.45, 61.3), (27.5, 62.25)]); lien("G4_OSC_OUT", .15, [(30, 56.68), (30, 57.85), (29.42, 58.43), (29.42, 60.28), (29.7, 60.55)])
# USB du G474 : les deux côtés de la prise réunis, traversée de l'écrêteur, puis paire à 0,2 mm d'écart dessous. D+ arrive par l'intérieur de la puce et D- par l'extérieur : c'est là que la paire se croise
lien("USB_G4_D-", .2, [(13.25, 56.25), (13.25, 55.35), (14.25, 55.35), (14.25, 56.25)]); lien("USB_G4_D-", .2, [(13.95, 55.35), (13.95, 51.69), (13.95, 50.7), (14.2, 50.45)])
lien("USB_G4_D+", .2, [(13.75, 56.25), (13.75, 57.3), (14.75, 57.3), (14.75, 55.5), (15.86, 54.39), (15.86, 50.79), (15.62, 50.55)])
trou("USB_G4_D-", 14.2, 50.45); trou("USB_G4_D+", 15.62, 50.55); lien("GND", .3, [(14.91, 51.69), (14.91, 50.6)]); trou("GND", 14.91, 50.6); lien("VBUS_USR", .3, [(14.91, 53.99), (14.91, 52.85)]); trou("VBUS_USR", 14.91, 52.85)
lien("USB_G4_D-", .2, [(14.2, 50.45), (14.2, 49.95), (17.23, 49.95), (24.4, 42.78), (24.4, 41.1), (25.5, 40)], C4); trou("USB_G4_D-", 25.5, 40); lien("USB_G4_D-", .2, [(25.5, 40), (25.5, 41.33)])
lien("USB_G4_D+", .2, [(15.62, 50.55), (17.2, 50.55), (25, 42.75)], C4); trou("USB_G4_D+", 25, 42.75); lien("USB_G4_D+", .2, [(25, 42.75), (25, 41.33)])
lien("VBUS_USR", .6, [(11.6, 56.25), (11.6, 55.2), (11.17, 54.77), (11.17, 52.3), (10.2, 51.33), (9.14, 51.06)])   # tout le courant de la prise
# 5 V des deux prises jusqu'au régulateur et au connecteur d'extension : 0,6 mm, vias doublés
def saut(net, *p): [trou(net, x, y) for x, y in p]
lien("+5V", .6, [(8.19, 49.19), (9.68, 47.7), (9.68, 45.47), (10.21, 44.94), (12.81, 44.94), (12.81, 44.69), (15.3, 42.2), (17.4, 42.2), (18.4, 41.2), (18.4, 40.25), (22.45, 36.2), (30.4, 36.2)])
saut("+5V", (29.7, 36.2), (30.4, 36.2)); lien("+5V", .6, [(29.7, 36.2), (34.4, 36.2), (39.55, 31.05), (48.95, 31.05), (49.9, 30.1), (50.6, 30.1)], C4); saut("+5V", (49.9, 30.1), (50.6, 30.1)); lien("+5V", .6, [(49.9, 30.1), (50.6, 30.1), (50.68, 28.95), (52.2, 28.95)]); lien("+5V", .4, [(52.2, 28.95), (52.92, 29.05)]); lien("+5V", .6, [(50.68, 28.95), (51.4, 28.2), (52.93, 27.09)])
lien("+5V", .4, [(55.88, 29.05), (55.93, 27.2)]); lien("+5V", .6, [(55.93, 27.2), (57.4, 28.67), (57.4, 30.6)]); saut("+5V", (57.4, 29.9), (57.4, 30.6)); lien("+5V", .6, [(57.4, 29.9), (57.4, 30.6), (63.1, 36.3), (63.1, 48.3), (64.9, 50.1), (65.4, 50.6)], C4); saut("+5V", (64.9, 50.1), (65.4, 50.6)); lien("+5V", .6, [(64.9, 50.1), (66.69, 51.69)])
lien("+5V", .6, [(66.69, 51.69), (65.5, 52.88), (65.5, 58.6), (62.8, 61.3), (60.9, 61.5), (60.2, 61.5)]); saut("+5V", (60.9, 61.5), (60.2, 61.5)); lien("+5V", .6, [(60.9, 61.5), (60.2, 61.5), (38, 61.5), (37.5, 61), (37.5, 59.01), (39.1, 57.41)], C4)
lien("VBUS_DBG", .6, [(68.6, 56.25), (68.6, 54.51), (67.65, 53.56)]); lien("VBUS_DBG", .4, [(68.6, 56.25), (68.6, 56.85), (69.35, 57.65), (72.65, 57.65), (73.25, 57.05), (73.25, 56.4), (73.4, 56.25), (73.4, 55.6), (73.75, 55.25), (75.45, 55.25), (76.1, 55.9)])
lien("VBUS_DBG", .35, [(76.1, 55.9), (76.1, 56), (76.47, 56.38)]); lien("VBUS_DBG", .4, [(76.47, 56.38), (76.47, 56.68), (77.05, 57.25), (80.25, 57.25), (81.95, 58.95)]); trou("VBUS_DBG", 74.75, 55.25); lien("VBUS_DBG", .4, [(74.75, 55.25), (74.55, 55.25), (72.35, 53.05)], pcbnew.In2_Cu); trou("VBUS_DBG", 72.35, 53.05); lien("VBUS_DBG", .4, [(72.35, 53.05), (71.9, 53.5), (71.9, 54)])
# entrées de l'ampli de courant du G474 : un seul passage dessous, sous la puce
lien("BB1_IM", .2, [(37.68, 52.5), (39.68, 52.5), (39.82, 54.1)]); lien("BB1_IM", .2, [(39.78, 52.4), (39.05, 51.75), (39.3, 51.5), (45.4, 51.5), (46.35, 52.45), (46.57, 52.45)])
lien("GND", .3, [(41.38, 49), (41.38, 50.6)]); trou("GND", 41.38, 49.8); lien("GND", .3, [(34.05, 60.18), (34.82, 60.85)]); trou("GND", 34.82, 60.87)   # C109, C111 et C306 : la place d'un seul via
lien("BB1_IP", .2, [(34, 56.68), (34, 55.1)]); trou("BB1_IP", 34, 55.1); lien("BB1_IP", .2, [(34, 55.1), (41.33, 55.1), (41.38, 55.15)], C4); trou("BB1_IP", 41.38, 55.15); lien("BB1_IP", .2, [(41.38, 55.15), (41.38, 54.1), (43.18, 54.1), (43.18, 53.25), (44.82, 53.25), (46.2, 53.25), (46.57, 53.62), (46.57, 54.1)]); lien("BB1_IP", .2, [(44.82, 53.25), (44.82, 52.4)])
def masse(u, k, d=1.3):   # via au pied d'une broche de masse, vers le milieu de la puce
    x, y = P(u, k); c = b.FindFootprintByReference(u).GetPosition(); p_ = next(q for q in b.FindFootprintByReference(u).Pads() if q.GetNumber() == str(k)).GetBoundingBox(); u_ = (math.copysign(d, MM(c.x)-x), 0) if p_.GetWidth() > p_.GetHeight() else (0, math.copysign(d, MM(c.y)-y))
    lien("GND", .3, [(x, y), (x+u_[0], y+u_[1])]); trou("GND", x+u_[0], y+u_[1])
for u, k in (("U201", 8), ("U201", 23), ("U201", 35), ("U201", 47), ("U102", 4), ("U601", 4)): masse(u, k)
def broche(u, k, r, n, w=.25, net="+3V3"):   # sort droit de la puce, puis rejoint le condensateur
    x, y = P(u, k); cx, cy = P(r, n); h = min((abs(y-MM(b.FindFootprintByReference(u).GetPosition().y)), "x"), (abs(x-MM(b.FindFootprintByReference(u).GetPosition().x)), "y"))[1]
    s = 1.15; e = (x+math.copysign(s, x-MM(b.FindFootprintByReference(u).GetPosition().x)), y) if h == "x" else (x, y+math.copysign(s, y-MM(b.FindFootprintByReference(u).GetPosition().y))); k_ = abs(cx-e[0])-abs(cy-e[1])
    m_ = (cx-math.copysign(abs(cy-e[1]), cx-e[0]), e[1]) if k_ > 0 else (e[0], cy-math.copysign(abs(cx-e[0]), cy-e[1])); lien(net, w, [(x, y), e, m_, (cx, cy)])
for u, k, r in (("U101", 6, "C101"), ("U101", 24, "C102"), ("U101", 49, "C103"), ("U101", 64, "C104"), ("U101", 75, "C105"), ("U101", 100, "C106"), ("U201", 24, "C203"), ("U201", 36, "C204"), ("U201", 48, "C201")): broche(u, k, r, 1)
broche("U101", 14, "C116", 1, .15, "NRST"); broche("U101", 37, "C109", 1, .25, "+3V3A"); broche("U101", 36, "C111", 1, .25, "VREF")
trou("+3V3", 29.5, 40.2); via_pres("C104", 2)   # le via de C104 se glisse entre le condensateur et la broche : à côté, il barrait la route aux commandes du bras B
lien("BB1_LIB", .15, [(27.5, 41.33), (27.5, 38.75), (28.95, 37.3), (30.05, 37.3), (31.1, 36.25), (31.1, 36.1), (30.3, 35.3), (30.1, 35.3)]); trou("BB1_LIB", 30.1, 35.3); lien("BB1_LIB", .15, [(30.1, 35.3), (30.1, 24.6), (30.65, 24.05)], C4); trou("BB1_LIB", 30.65, 24.05); lien("BB1_LIB", .15, [(30.65, 24.05), (31, 23.7), (31, 23.22)])
lien("BB1_HIB", .15, [(28, 41.33), (28, 38.75), (29, 37.75), (34.18, 37.75), (35.18, 36.75)])
lien("BB1_LIA", .15, [(26.5, 41.33), (26.5, 39.25), (26.15, 38.9), (25.6, 38.9)]); trou("BB1_LIA", 25.6, 38.9); lien("BB1_LIA", .15, [(25.6, 38.9), (25.5, 39), (24.6, 39), (24.15, 38.55), (19.1, 38.55)], C4); trou("BB1_LIA", 19.1, 38.55); lien("BB1_LIA", .15, [(19.1, 38.55), (22.85, 34.8), (22.85, 25.15)]); trou("BB1_LIA", 22.85, 25.15); lien("BB1_LIA", .15, [(22.85, 25.15), (23.65, 24.35), (23.65, 21.25), (23.15, 20.75)], C4); trou("BB1_LIA", 23.15, 20.75); lien("BB1_LIA", .15, [(23.15, 20.75), (22.3, 19.9)])
lien("BB1_HIA", .15, [(27, 41.33), (27, 39.4), (26.85, 39.25), (26.85, 39.15), (25.65, 37.95), (22.1, 37.95), (20.3, 39.75)]); trou("BB1_HIA", 20.3, 39.75); lien("BB1_HIA", .15, [(20.3, 39.75), (19.4, 39.75), (18.55, 38.9)], C4); trou("BB1_HIA", 18.55, 38.9); lien("BB1_HIA", .15, [(18.55, 38.9), (16.2, 36.55), (8.22, 36.55), (6.92, 35.25)])
for r in "C101 C102 C103 C105 C106 C201 C202 C203 C204 C209 C4".split(): via_pres(r, 1); via_pres(r, 2)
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
# la couche du 3,3 V touche presque celle du dessous, sans plan entre les deux : ni mesure ni signal rapide dessus, donc aucun croisement entre eux (y interdire tous les signaux laisse 9 liaisons ouvertes)
regles.append(f"""(rule "plan 3V3 calme" (layer "In2.Cu") (constraint disallow track) (condition "{ou('A', MESURES+COMMUTE+('EXT_PWM1', 'EXT_PWM2', 'SYNC1', 'SYNC2', 'BB1_SH_?', '3V3A', 'USB_G4_D?', 'G4_OSC*'))}"))""")
regles.append(f"""(rule "mesures loin des commandes" (constraint clearance (min 0.5mm)) (condition "A.Type == 'track' && B.Type == 'track' && {ou('A', MESURES)} && {ou('B', COMMUTE)}"))""")
open(F+".kicad_dru", "w", encoding="utf-8").write("(version 1)\n"+"\n".join(regles)+"\n")
centre = pcbnew.VECTOR2I(mm(98.5), mm(73))   # carte de 100 x 64 au milieu de la page A4 (297 x 210) ; tout le reste du script compte depuis le coin de la carte
for o in list(b.GetFootprints())+list(b.GetDrawings())+list(b.GetTracks())+list(b.Zones()): o.Move(centre)
b.GetDesignSettings().SetCopperLayerCount(4); b.Save(F+".kicad_pcb"); json.dump(pro, open(F+".kicad_pro", "w", encoding="utf-8"), indent=2)
b2 = pcbnew.LoadBoard(F+".kicad_pcb"); assert pcbnew.ZONE_FILLER(b2).Fill(b2.Zones()), "remplissage des zones"; b2.Save(F+".kicad_pcb"); json.dump(pro, open(F+".kicad_pro", "w", encoding="utf-8"), indent=2)   # zones remplies : KiCad montre le vrai cuivre
print("vias de puissance :", bilan)
