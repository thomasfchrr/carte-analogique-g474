"""Buck-boost 4 transistors commandé par le G474 sans driver, au transistor près, avec le ngspice de KiCad (Python 64 bits de KiCad).
Haut : AO3401A (type P) + étage d'adaptation MMBT3904 / SS8050 / SS8550. Bas : AO3400A (type N) en direct sur la broche (40 ohms).
Entrée comprise : protection Q306, shunts du fusible R341 et R342, Q307, C350 à C353.
On cherche le rapport cyclique qui débite le courant voulu dans une sortie tenue, puis on relève rendement et pertes.
shortcut: modèles calés sur les fiches (modeles.py), pertes fer de la bobine non comptées ; à mesurer sur la carte."""
import concurrent.futures as cf, ctypes as C, os, sys
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from modeles import modeles
BIN = "C:/Program Files/KiCad/10.0/bin"; os.add_dll_directory(BIN); os.environ["PATH"] = BIN + ";" + os.environ["PATH"]
ng = C.CDLL(BIN + "/ngspice.dll"); log = []
P = C.CFUNCTYPE(C.c_int, C.c_char_p, C.c_int, C.c_void_p); X = C.CFUNCTYPE(C.c_int, C.c_int, C.c_bool, C.c_bool, C.c_int, C.c_void_p)
p = P(lambda s, i, u: log.append(s.decode(errors="replace")) or 0); x = X(lambda *a: 0); ng.ngSpice_Init(p, p, x, None, None, None, None)
F, L, RL = 200e3, float(os.environ.get("LB", 22))*1e-6, 66e-3   # LB : bobine réelle, en µH
RGB, CGB, DB = float(os.environ.get("RGB", 50)), float(os.environ.get("CGB", 10e-9)), float(os.environ.get("DB", .55))
TDH, TDB = float(os.environ.get("TDH", 500e-9)), dict(a=float(os.environ.get("TDB", 800e-9)), b=float(os.environ.get("TDBB", 500e-9))); TDBB = TDB["b"]   # temps morts : après l'arrêt du haut, après l'arrêt du bas (bras A, bras B)
CLA, CLB, RP = os.environ.get("CLA", "2.2n"), os.environ.get("CLB", "1p"), os.environ.get("RP", "0.1")
RGA, CGA, RS = float(os.environ.get("RGA", 50)), float(os.environ.get("CGA", 10e-9)), os.environ.get("RS", "10k")
DG, RBE = os.environ.get("DG", "d4148"), os.environ.get("RBE", "1e9")   # diode de sécurité D301, D302 ; résistance base-émetteur des suiveurs
LIAISON = "C{k}6 o{k} m{k} 100n" if os.environ.get("LIAISON") == "100n" else "R{k}9 o{k} m{k} 1m"   # R361, R362 : 0 ohm. LIAISON=100n et DG=bat : montage de la version 1.0, qui chauffe avec un transistor P à seuil bas
LPA, LPB, LSH, LG = (float(os.environ.get(k, d))*1e-9 or 1e-13 for k, d in (("LPA", 6.2), ("LPB", 4.8), ("LSH", 1.6), ("LG", 8.9)))   # inductances des pistes en nH, carte 1.2 routée (pistes.py, grille la plus longue) : boucles de puissance A et B, shunt, grilles
RPA, RPB, RSH = (os.environ.get(k, d) for k, d in (("RPA", "1u"), ("RPB", "1u"), ("RSH", "10m"))); RDA = os.environ.get("RDA", "10"); PISTES = LPA > 1e-12   # résistances des mêmes boucles en ohms ; RDA : amortissement du cuivre à haute fréquence (estimé)
CHA, CHB, LHF, RHF = os.environ.get("CHA", "100n"), os.environ.get("CHB", "100n"), os.environ.get("LHF", "4n"), os.environ.get("RHF", "20m")   # condensateurs collés entre les sources haut et bas de chaque bras : la commutation rapide évite le shunt
METH, PASMAX = "gear", None   # pics.py : calcul plus fin
DIODE = "DIODE" in os.environ   # haut B laissé éteint : le courant passe par la Schottky D313 ; fait aussi automatiquement sous 10 %, comme le firmware (point)
RX, RE = os.environ.get("RX", "470"), os.environ.get("RE", "47"); RCA, RCB = os.environ.get("RCA", "0.1"), os.environ.get("RCB", "0.1")   # RCA, RCB : ralentissent seulement l'allumage du transistor du haut
ETAGE = """R{k}1 hi{k} b{k} 2.2k
R{k}2 b{k} 0 1.5k
Q{k}1 x{k} b{k} e{k} q3904
R{k}3 e{k} 0 {RE}
R{k}4 {s} x{k} {RX}
Q{k}2 {s} x{k} o{k} q8050
Q{k}3 c{k} x{k} o{k} q8550
R{k}8 c{k} 0 {RC}
{LIAISON}
R{k}6 m{k} n{k} {RP}
L{k}6 n{k} g{k} {LG}
D{k}6 g{k} {s} {DG}
R{k}7 x{k} o{k} {RBE}
R{k}5 x{k} g{k} {RS}
""".replace("{LIAISON}", LIAISON)
def simule(vin, vout, da, db, il, n=160, m=8, trace=None, pause=None, mesures=()):   # pause : (début, fin) en périodes, quatre transistors ouverts entre les deux
    T = 1/F
    def cmd(k, d):
        if not pause: return cmd1(k, d)
        return cmd1(k, d).replace(f" hi{k} 0", f" hx{k} 0").replace(f" li{k} 0", f" lx{k} 0")+"".join(f"B{x}{k} {x}i{k} 0 V=(time<{pause[0]*T} || time>{pause[1]*T}) ? V({x}x{k}) : 0\n" for x in "hl")
    def cmd1(k, d):   # d = part du temps où le haut conduit ; None = toujours passant
        if d >= .999: return f"Vh{k} hi{k} 0 3.3\nVl{k} li{k} 0 0\n"
        if k == "b" and DIODE: return f"Vh{k} hi{k} 0 0\nVl{k} li{k} 0 PULSE(0 3.3 {d*T+TDH} 3n 3n {(1-d)*T-TDH-TDB[k]} {T})\n"
        return f"Vh{k} hi{k} 0 PULSE(0 3.3 0 3n 3n {d*T} {T})\nVl{k} li{k} 0 PULSE(0 3.3 {d*T+TDH} 3n 3n {(1-d)*T-TDH-TDB[k]} {T})\n"
    ii = il*da if db >= .999 else il; v0 = vin-.3*ii   # tension derrière la protection et le fusible, pour partir près du régime établi
    net = f"""* bb
Vext ext 0 {vin}
Mq6 ext gq6 ep mp
Vq6 gq6 ep {-min(vin, 12)}
Rfus ep es 0.2
Mq7 vin gq7 es mp
Vq7 gq7 es {-min(.9*vin, 5.6)}
Ce vin ce 220u ic={v0}
Re ce 0 0.15
Cec vin 0 12u ic={v0}
Rpa vin pa1 {RPA}
Lpa pa1 pa2 {LPA}
Rda pa1 pa2 {RDA}
Vsa pa2 sa 0
Rsh sh sh1 {RSH}
Lsh sh1 0 {LSH}
Ma1 swa ga sa mp
Vna swa dna 0
Ma2 dna gla sh mn
Rga lia gla1 {RGA}
Lga gla1 gla {LG}
Cgla gla sh {CLA}
Cglb glb 0 {CLB}
Cga ga sa {CGA}
La swa la {L} ic={il}
Rl la swb {RL}
Vnb swb dnb 0
Mb2 dnb glb sh mn
Rgb lib glb1 {RGB}
Lgb glb1 glb {LG}
Mb1 swb gb sb mp
Db swb sb ss34
Cgb gb sb {CGB}
Rpb sb pb1 {RPB}
Lpb pb1 pb2 {LPB}
Rdb pb1 pb2 {RDA}
Vsb pb2 vo 0
Cha sa ha1 {CHA}
Lha ha1 ha2 {LHF}
Rha ha2 sh {RHF}
Chb sb hb1 {CHB}
Lhb hb1 hb2 {LHF}
Rhb hb2 sh {RHF}
Vo vo 0 {vout}
{ETAGE.format(k='a', s='vin', RS=RS, RP=RP, RX=RX, RE=RE, DG=DG, RBE=RBE, LG=LG, RC=RCA)}{ETAGE.format(k='b', s='vo', RS=RS, RP=RP, RX=RX, RE=RE, DG=DG, RBE=RBE, LG=LG, RC=RCB)}{cmd('a', da)}{cmd('b', db)}{modeles()}.options reltol=3e-3 abstol=1e-8 vntol=1e-4 method={METH} itl4=50
.tran {"1n" if PISTES else "5n"} {n*T} {(n-m)*T} {PASMAX or ("2n" if PISTES else "8n")} uic
.end""".splitlines()
    ng.ngSpice_Circ((C.c_char_p*(len(net)+1))(*[l.encode() for l in net], None)); log.clear(); ng.ngSpice_Command(b"run"); suivi = log[-4:]
    for c in ("pin=-v(ext)*i(vext)", "pen=-(v(ext)-v(vin))*i(vext)", "pt=v(vo)*i(vo)", "pph=(v(vin)-v(swa))*i(vsa)", "pna=v(swa)*i(vna)", "pnb=v(swb)*i(vnb)", "ppb=(v(swb)-v(vo))*i(vsb)", "vgs=v(ga)-v(sa)", "vha=v(sa)-v(swa)", "vla=v(swa)-v(sh)", "vhb=v(sb)-v(swb)", "vlb=v(swb)-v(sh)", "vgl=v(gla)-v(sh)"): ng.ngSpice_Command(f"let {c}".encode())
    r = {}
    for k, e in (("io", "avg i(vo)"), ("zin", "avg pin"), ("qen", "avg pen"), ("zout", "avg pt"), ("qha", "avg pph"), ("qba", "avg pna"), ("qbb", "avg pnb"), ("qhb", "avg ppb"), ("ipk", "max i(la)"), ("vgmin", "min vgs"), ("croise", "max i(vna)"), ("vha", "max vha"), ("vla", "max vla"), ("vhb", "max vhb"), ("vlb", "max vlb"), ("vgl", "min vgl"), *mesures):
        log.clear(); ng.ngSpice_Command(f"meas tran {k} {e}".encode()); t = [l for l in log if "=" in l and k in l]
        if not t: raise SystemExit("ngspice : " + " | ".join(suivi+log[-3:]))
        r[k] = float(t[-1].split("=")[1].split()[0])
    if trace: ng.ngSpice_Command(f"wrdata {trace} v(swa) v(swb) i(la) i(vna) i(vnb)".encode())
    ng.ngSpice_Command(b"destroy all"); return r
def point(a, trace=None):   # cherche le rapport cyclique, renvoie les mesures
    global DB, DIODE   # mode mixte : bras B réduit pour que le bras A reste sous son maximum
    vin, vout, io = a; DB = min(float(os.environ.get("DB", .55)), round((1-(TDH+TDB["a"])*F-.08)*vin/vout-(TDH+TDBB)*F, 2)); mode = os.environ.get("MODE") or ("buck" if vout < .74*vin else "boost" if vout > 1.05*vin else "mixte")
    # il : part de temps utile de chaque bras ; dans le mode mixte, le bras B garde 80 %
    DIODE = "DIODE" in os.environ or (mode == "boost" and vin/vout-(TDH+TDBB)*F < .1)   # règle du firmware : Q303 éteint sous 10 %
    f = {"buck": lambda d: (d, 1), "boost": lambda d: (1, d), "mixte": lambda d: (d, DB)}[mode]
    d0 = {"buck": vout/vin, "boost": vin/vout-(TDH+TDBB)*F, "mixte": (DB+(TDH+TDBB)*F)*vout/vin+.02}[mode]; il = io if mode == "buck" else io*vout/vin if mode == "boost" else io/(DB+.2)
    s = 1 if mode != "boost" else -1; rt = .2; d = d0+s*il*rt/(vin if s > 0 else vout); pts = []
    for _ in range(14):
        r = simule(vin, vout, *f(d), il); pts.append((d, r["io"]))
        if abs(r["io"]-io) < .02*io+.002: break
        pente = (pts[-1][1]-pts[-2][1])/(pts[-1][0]-pts[-2][0]) if len(pts) > 1 and pts[-1][0] != pts[-2][0] else s*(vin if s > 0 else vout)/rt*.6
        dmax = 1-(TDH+TDB["a"])*F-.03 if mode != "boost" else 1-(TDH+TDBB)*F-.03   # le transistor du bas doit garder un créneau
        d = max(.01, min(dmax, d+max(-.04, min(.04, (io-r["io"])/pente))))
        bas, haut = [max(((i, q) for q, i in pts if i < io), default=None), min(((i, q) for q, i in pts if i >= io), default=None)]
        if bas and haut and not min(bas[1], haut[1]) < d < max(bas[1], haut[1]): d = (bas[1]+haut[1])/2   # la réponse est raide près de zéro : on coupe l'intervalle en deux
    if trace: r = simule(vin, vout, *f(d), il, trace=trace)
    return dict(r, vin=vin, vout=vout, mode=mode+(" diode" if DIODE else ""), d=d, eta=r["zout"]/r["zin"]*100)
def cas(a):
    r = point(a); vin, vout, mode, d, eta = (r[k] for k in ("vin", "vout", "mode", "d", "eta"))
    return f"{vin:>4} V -> {vout:>4} V, {r['io']:.2f} A ({mode}, d={d:.2f}) : rendement {eta:.0f} %, haut A {r['qha']*1e3:.0f} mW, bas A {r['qba']*1e3:.0f}, haut B + diode {r['qhb']*1e3:.0f}, bas B {r['qbb']*1e3:.0f}, entrée {r['qen']*1e3:.0f}, crête bobine {r['ipk']:.1f} A, grille P {r['vgmin']:.1f} V, pic bas A {r['croise']:.1f} A" + (f", tension max sur les transistors : {r['vha']:.1f} / {r['vla']:.1f} / {r['vhb']:.1f} / {r['vlb']:.1f} V" if PISTES else "")
CAS = [(5, 3.3, 1), (12, 5, 1), (20, 5, 1), (20, 12, 1), (4.3, 9, .5), (12, 18, .7), (12, 12, .8), (20, 1.8, 1), (3.3, 1.8, .5), (3.3, 5, .3), (4, 3.3, .5), (4, 5, .5), (20, 18, .8), (18, 20, .7), (5, 20, .2), (3.3, 12, .3), (9, 20, .5)]
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as e:
        for l in e.map(cas, CAS if len(sys.argv) < 2 else [CAS[int(i)] for i in sys.argv[1:]]): print(l, flush=True)
