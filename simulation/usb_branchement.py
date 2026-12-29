"""Branchement et débranchement à chaud des deux prises USB, câbles et rebonds compris : le 3,3 V ne doit jamais tomber assez bas pour remettre le G474 à zéro.
Charge 0,35 A sur le 3,3 V. Régulateur LD39050 : chute maximale de la fiche, 0,4 V à 0,5 A. Variables : IS (écart des SS8550), VTP (seuil du AO3401A)."""
import sys, os, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buckboost as b
ng, log, C = b.ng, b.log, b.C
C5, C3 = os.environ.get("C5", "8u"), os.environ.get("C3", "18u"); I = float(os.environ.get("I", .35)); MIN = 3.0   # 3,0 V : bas de la plage du F103 en USB ; le G474 se remet à zéro bien plus bas
def prise(k, v, ev, ecart):   # ev : [(temps, branché 1 / débranché 0)] ; 3 rebonds de 0,3 ms à chaque branchement
    pts = [(0, ev[0][1])]
    for t, e in ev[1:]:
        for d, x in (((0, 1), (.2e-3, 0), (.5e-3, 1), (.7e-3, 0), (1e-3, 1)) if e else ((0, 0),)): pts += [(t+d, pts[-1][1]), (t+d+1e-6, x)]
    pwl = " ".join(f"{t:.9g} {x}" for t, x in pts)
    return f"""V{k} e{k} 0 {v}
R{k}s e{k} f{k} 0.12
L{k} f{k} h{k} 0.8u
R{k}l f{k} h{k} 5
Vc{k} c{k} 0 pwl({pwl})
S{k} h{k} v{k} c{k} 0 sw
M{k} v{k} g{k} v5 mp
Q{k}1 r{k} r{k} v{k} q8550
Q{k}2 g{k} r{k} v5 q8550x
R{k}1 r{k} 0 10k
R{k}2 g{k} 0 47k
R{k}f v{k} 0 1meg
C{k}v v{k} 0 20p
"""
def cas(a):
    nom, va, ea, vb, eb, ec = a; k = 2.718281828**(ec/25.85)
    mx = b.modeles(is8550=8.2e-14*k).split(".model q8550")[1].split("\n")[0]
    net = f"* usb\n{prise('a', va, ea, ec)}{prise('b', vb, eb, ec)}" + f"""C5 v5 x5 {C5}
Rx5 x5 0 5m
B3 v3 0 I=-min(1,max(0,min((3.3-v(v3))*50,(v(v5)-v(v3))/0.8)))
B5 v5 0 I=min(1,max(0,min((3.3-v(v3))*50,(v(v5)-v(v3))/0.8)))
C3 v3 x3 {C3}
Rx3 x3 0 5m
Bl v3 0 I={I}*tanh(max(0,v(v3)))
.model sw sw(vt=0.5 vh=0.1 ron=30m roff=50meg)
{b.modeles()}.model q8550x{mx}
.options reltol=3e-3 abstol=1e-9 vntol=1e-5 method=gear itl4=100
.tran 1u 60m 0 1u uic
.end"""
    l = net.splitlines(); ng.ngSpice_Circ((C.c_char_p*(len(l)+1))(*[s.encode() for s in l], None)); ng.ngSpice_Command(b"run"); r = {}
    for n, e in dict(v5min="min v(v5) from=15m to=60m", v3min="min v(v3) from=15m to=60m", v5max="max v(v5)", ina="min i(va)", ra="max i(va) from=15m to=60m", rb="max i(vb) from=15m to=60m", vafin="find v(va) at=59.9m", vbfin="find v(vb) at=59.9m").items():
        log.clear(); ng.ngSpice_Command(f"meas tran {n} {e}".encode()); t = [s for s in log if "=" in s and n in s]; r[n] = float(t[-1].split("=")[1].split()[0]) if t else None
    return nom, ec, r
def liste():
    L = []
    for va, vb in ((5, 5), (5.25, 4.6), (4.6, 5.25)):
        for ec in (0, 10, -10):
            t = f"A {va} V, B {vb} V : "
            L += [(t+"B se branche", va, [(0, 1)], vb, [(0, 0), (.02, 1)], ec), (t+"B se débranche", va, [(0, 1)], vb, [(0, 1), (.03, 0)], ec), (t+"A se débranche", va, [(0, 1), (.03, 0)], vb, [(0, 1)], ec)]
    return L
if __name__ == "__main__":
    ok = True
    with cf.ProcessPoolExecutor(6) as e:
        for n, ec, r in e.map(cas, liste()):
            bon = r["v3min"] is not None and r["v3min"] >= MIN; ok &= bon
            print(f"{n:40} {ec:+3d} mV : 5 V min {r['v5min']:.2f} max {r['v5max']:.2f} | 3,3 V min {r['v3min']:.2f} | retour vers A {max(0, r['ra'])*1e3:.0f} mA, B {max(0, r['rb'])*1e3:.0f} mA | fin A {r['vafin']:.2f} V, B {r['vbfin']:.2f} V {'ok' if bon else 'COUPURE'}", flush=True)
    print("aucune remise à zéro" if ok else "REMISE À ZÉRO POSSIBLE"); raise SystemExit(not ok)
