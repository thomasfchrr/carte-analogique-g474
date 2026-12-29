"""Températures, chutes de tension et densités de courant de la carte, pour plusieurs points de fonctionnement (KiPI) : images et tableau.
  D:/Tools/mcp/venv-kipi/Scripts/python.exe -X utf8 outils/thermique.py [carte.kicad_pcb] [n° de cas ...]
Les pertes des transistors viennent de simulation/buckboost.py avec les pistes de la carte. Jonction = pastille + pertes x 80 °C/W (RthJL maximal des fiches AO3400A et AO3401A).
shortcut: air immobile à 25 °C, pertes de commutation posées sur la pastille de drain ; à confirmer à la caméra thermique."""
import sys, os, csv, copy
from kipi.sources.registry import open_board
from kipi.dc.pi.model import PISetup
from kipi.dc.pi.report import layer_temps, via_rows, pin_rows
from kipi.dc.thermal.cosim import solve_electrothermal
import kipi.dc.thermal.cosim as cosim, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
sys.stdout.reconfigure(encoding="utf-8"); ICI = os.path.dirname(os.path.abspath(__file__)); OX, OY = 98.5, 73
# nom, entrée V, sortie V, sortie A, entrée A, bobine A, pertes mW (haut A, bas A, haut B + diode, bas B), 3,3 V : G474, F103, extension en A
R = [{k: float(v or 0) for k, v in l.items() if k != "mode"} for l in csv.DictReader(open(ICI+"/../simulation/donnees/rendement.csv", encoding="utf-8"))]
def cas(v, o, i):
    r = next(r for r in R if (r["entree_v"], r["sortie_v"], r["courant_a"]) == (v, o, i)); w = lambda k: r[k]*1e3
    return dict(cas=f"{v:g} V vers {o:g} V, {i:g} A", vin=v, vout=o, iout=i, iin=o*i/v/r["rendement_pct"]*100, il=i*max(1, o/v)*(1.35 if .74 < o/v < 1.15 else 1), ha=w("haut_a_w"), ba=w("bas_a_w"), hb=w("haut_b_w"), bb=w("bas_b_w"), g474=.12, f103=.04, ext=0)
CAS = [cas(12, 5, 1), cas(20, 5, 1), cas(18, 20, .75), cas(5, 20, .35)]
def reglage(c):
    f = {k: float(v) for k, v in c.items() if k != "cas"}; N = lambda s: {"SWA": "/buckboost1/BB1_SWA", "SWB": "/buckboost1/BB1_SWB", "VOUT": "/buckboost1/BB1_VOUT", "SH": "/buckboost1/BB1_SH", "VIN": "BB1_VIN"}.get(s, s if s in ("GND", "+5V", "+3V3") else "/usb/"+s if s[:4] == "VBUS" else "/buckboost_entree/"+s)
    pt = lambda r, n: dict(ref=r, net=N(n), pins=[]); lien = lambda r, a, b, o: dict(name=r, side_a=pt(r, a), side_b=pt(r, b), resistance=o)
    iin, iout, il = f["iin"], f["iout"], f["il"]; q = {k: f[k]/1e3 for k in ("ha", "ba", "hb", "bb")}
    va, vb = f["vin"], f["vout"]
    # Schéma continu équivalent : l'entrée débite iin, la sortie iout ; les pertes de chaque transistor sont posées sur ses pastilles
    return dict(format_version=2, nets=[N(n) for n in ("+3V3", "+5V", "SWA", "SWB", "VOUT", "BB1_EXT", "BB1_EXT_P", "BB1_EXT_S", "BB1_FM", "VBUS_DBG", "VIN", "GND")],
        vrms=[dict(name="Entree", kind="source", voltage=va, output=pt("J301", "BB1_EXT"), ground=pt("J301", "GND")), dict(name="Bobine", kind="source", voltage=vb+.2, output=pt("L301", "SWB"), ground=pt("R350", "GND")),
              dict(name="USB", kind="source", voltage=4.9, output=pt("J201", "VBUS_DBG"), ground=pt("J201", "GND")), dict(name="U1", kind="ldo", voltage=3.3, dropout_v=.4, quiescent_a=.001, output=pt("U1", "+3V3"), input=pt("U1", "+5V"), ground=pt("U1", "GND"))],
        links=[lien("Q306", "BB1_EXT", "BB1_EXT_P", .055), lien("R341", "BB1_EXT_P", "BB1_FM", .1), lien("R342", "BB1_FM", "BB1_EXT_S", .1), lien("Q307", "BB1_EXT_S", "VIN", .055), lien("Q301", "VIN", "SWA", max(.001, q["ha"]/iin**2)), lien("Q303", "SWB", "VOUT", max(.001, q["hb"]/iout**2)), lien("Q201", "VBUS_DBG", "+5V", .06)],
        loads=[dict(name="Bobine côté A", supply=pt("L301", "SWA"), ground=pt("R350", "GND"), current=iin), dict(name="Sortie", supply=pt("J302", "VOUT"), ground=pt("J302", "GND"), current=iout),
               dict(name="Q302", supply=pt("Q302", "SWA"), ground=pt("R350", "GND"), current=max(1e-4, q["ba"]/va)), dict(name="Q304", supply=pt("Q304", "SWB"), ground=pt("R350", "GND"), current=max(1e-4, q["bb"]/vb)),
               dict(name="G474", supply=pt("U101", "+3V3"), ground=pt("U101", "GND"), current=f["g474"]), dict(name="F103", supply=pt("U201", "+3V3"), ground=pt("U201", "GND"), current=f["f103"]), dict(name="Extension", supply=pt("J102", "+3V3"), ground=pt("J102", "GND"), current=max(1e-4, f["ext"]))],
        via_current_limit_a=1.0, thermal=dict(enabled=True, ambient_c=25.0, component_heat=True, max_temp_c=85))
def calcule(s, c):
    import yaml, tempfile
    p = os.path.join(tempfile.mkdtemp(), "r.yml"); open(p, "w", encoding="utf-8").write(yaml.safe_dump(reglage(c), allow_unicode=True)); st = PISetup.load(p); f = {k: float(v) for k, v in c.items() if k != "cas"}
    chaleur = {"Sortie": 0, "Extension": 0, "G474": 0, "F103": 0, "Bobine côté A": .066*f["il"]**2}; orig = cosim.load_powers.__wrapped__ if hasattr(cosim.load_powers, "__wrapped__") else cosim.load_powers
    def puissances(*a):   # la sortie et l'extension chauffent ailleurs ; la bobine ne chauffe que de ses pertes dans le cuivre
        r = {}
        for k, v in orig(*a).items():
            if k in ("Sortie", "Extension"): continue
            r[k] = (type(v)((chaleur[k], *v[1:])) if isinstance(v, tuple) else chaleur[k]) if k in chaleur else v
        return r
    puissances.__wrapped__ = orig; cosim.load_powers = puissances
    r = solve_electrothermal(s, st, st.thermal); return st, (r[0] if isinstance(r, tuple) else r)
def fond(ax, s, noms=()):
    for f in s.footprints:
        ps = [p for p in s.pads if p.footprint == f.reference]
    ax.set_aspect("equal"); ax.set_xlim(0, 100); ax.set_ylim(64, 0); ax.set_xticks([]); ax.set_yticks([]); [v.set_visible(False) for v in ax.spines.values()]
if __name__ == "__main__":
    a = sys.argv[1:]; carte = next((x for x in a if x.endswith(".kicad_pcb")), ICI+"/../kicad/carte_analogique.kicad_pcb"); ch = [int(x) for x in a if x.isdigit()] or range(len(CAS)); s = open_board(carte).load()
    pos = {}
    for p in s.pads: pos.setdefault(p.footprint, {}).setdefault(p.net.rsplit("/", 1)[-1], []).append(p)
    p0 = s.pads[0]; print([k for k in dir(p0) if k[0] != "_"][:30]) if "-v" in a else None
    for i in ch:
        c = CAS[i]; st, r = calcule(s, c); th = r.thermal; x, y = th.x-OX, th.y-OY; T = th.temps+3.3*(float(c["g474"])+float(c["f103"]))*np.nanmean(th.temps-25)/th.heat_w   # chaleur des processeurs étalée sur la carte : KiPI la mettrait sur trois broches
        print(f"== {c['cas']} : chaleur {th.heat_w:.2f} W"); [print(f"  couche {k+1} : {np.nanmax(t):.0f} °C en ({x[np.nanargmax(t)%len(x)]:.1f},{y[np.nanargmax(t)//len(x)]:.1f})") for k, t in enumerate(T)]
        pastille = {q: max(T[0][np.argmin(abs(y-(p.position[1]-OY))), np.argmin(abs(x-(p.position[0]-OX)))] for n in pos[q].values() for p in n) for q in ("Q301", "Q302", "Q303", "Q304", "D313")}
        jonction = {q: pastille[q]+80*c[k]/1e3 for q, k in (("Q301", "ha"), ("Q302", "ba"), ("Q303", "hb"), ("Q304", "bb"))}; print("  jonctions :", {q: f"{v:.0f} °C" for q, v in jonction.items()}, "| moyenne de la carte %.0f °C" % np.nanmean(T))
        v = via_rows(r, s, 1.0); print(f"  via la plus chargée {v[0].current:.2f} A en ({v[0].x-OX:.1f},{v[0].y-OY:.1f})") if v else None
        masse = {}; [masse.setdefault(q.part, []).append(q.v) for q in pin_rows(r, s) if q.group.endswith("GND") or q.kind == "ground"]; masse = {k: sum(x)/len(x)*1e3 for k, x in masse.items()}
        print("  masse (mV, par rapport au G474) :", {k: round(x-masse["U101"], 2) for k, x in sorted(masse.items())} if "U101" in masse else masse)
        np.savez_compressed(f"{ICI}/../simulation/donnees/_therm_{i}{"" if len(s.stackup.copper) > 2 else "_2c"}.npz", x=x, y=y, T=T, cas=c["cas"], jonction=max(jonction.values()), pire=max(jonction, key=jonction.get), pads=np.array([(min(a for a, _ in o.outline)-OX, min(b for _, b in o.outline)-OY, max(a for a, _ in o.outline)-OX, max(b for _, b in o.outline)-OY) for p in s.pads for k, v in list(p.shapes.items())[:1] for o in v]))
