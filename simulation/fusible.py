"""Fusible électronique de l'entrée : AO3401A coupé par un verrou SS8550 + MMBT3904 quand le courant dépasse environ 3 A (2 shunts R100). Réarmement : débrancher l'entrée.
Variables d'environnement pour les tolérances : VTO (-0.5 à -1.3), IS (4e-14 à 1.6e-13)."""
import sys, os, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buckboost as b
ng, log, C = b.ng, b.log, b.C
CGS, CGD, RG, CB, RL, RFB, RVDS, VTO, IS, RPC, DGF, RLK, RGS = (os.environ.get(k, d) for k, d in (("CGS", "4.7u"), ("CGD", "100n"), ("RG", "100k"), ("CB", "10n"), ("RL", "10k"), ("RFB", "2.2k"), ("RVDS", "68k"), ("VTO", "-0.9"), ("IS", "8.2e-14"), ("RPC", "4.7k"), ("DGF", "d4148"), ("RLK", "50meg"), ("RGS", "1meg")))
def cas(a):
    nom, v, temp, charge, fin, mesures = a; pas = fin/20000
    net = f"""* fusible
Vs src 0 pwl(0 0 1m 0 1.01m {v})
Ls src l1 2u
{"" if "Vcs" in charge else "Vcs cs 0 5"}
Ssrc l1 ext cs 0 swsrc
.model swsrc sw(vt=2.5 vh=0.5 ron=0.1 roff=100meg)
Dls ext l1 dt
Mr ext gr extp mp
Rgr gr 0 100k
Dzr gr extp dz
Dt 0 extp dt
Rsh extp s 0.2
Mf vin g s mp
Dzf g s dz5
Rvds qb vin {RVDS}
Cgs g extp {CGS}
Cgd g gd {CGD}
Rgd gd vin 10k
Bth 0 t1 I=max(0,(v(s)-v(vin))*(v(extp)-v(s))/0.2)
Rt1 t1 t2 2
Ct1 t1 t2 100u
Rt2 t2 t3 10
Ct2 t2 t3 1m
Rt3 t3 t4 35
Ct3 t3 t4 6m
Rt4 t4 0 50
Ct4 t4 0 200m
Rg g ga {RG}
Qa ga ba 0 q3904
Ra1 vin ba 47k
Ra2 ba 0 20k
Rpc s vin {RPC}
Rb s qb 1k
Cb extp qb {CB}
Qp c qb extp q8550
Dg c g {DGF}
Rlk c g {RLK}
Rgs s g {RGS}
Rfb c l {RFB}
Rl l 0 {RL}
Cl l 0 10n
Qn k l 0 q3904
Rk k qb 4.7k
Cv vin vx 220u ic=0
Rv vx 0 0.15
Cc vin 0 12u ic=0
Rd vin 0 78k
{charge}
{b.modeles(VTO, IS)}.model dz5 d(is=1e-12 bv=5.6 ibv=1m rs=40)
.model dz d(is=1e-12 bv=12 ibv=1m rs=20)
.model dt d(is=1e-10 bv=23.4 ibv=1m rs=0.5)
.options reltol=3e-3 abstol=1e-9 vntol=1e-5 method=gear itl4=100 temp={temp}
.tran {pas} {fin} 0 {pas} uic
.end""".splitlines()
    ng.ngSpice_Circ((C.c_char_p*(len(net)+1))(*[l.encode() for l in net], None)); ng.ngSpice_Command(b"run"); r = {}
    for c in ("let i=(v(extp)-v(s))/0.2", "let pm=(v(s)-v(vin))*i", "let vgs=v(s)-v(g)", "let vds=v(extp)-v(vin)"): ng.ngSpice_Command(c.encode())
    for k, e in dict(chauffe="max v(t1)", ipic="max i", ppic="max pm", vgsmax="max vgs", vdsmax="max vds", extmax="max v(extp)", **mesures).items():
        log.clear(); ng.ngSpice_Command(f"meas tran {k} {e}".encode()); t = [l for l in log if "=" in l and k in l.lower()]
        r[k] = float(t[-1].split("=")[1].split()[0]) if t else None
    return nom, r
f = lambda a, z: f"from={a} to={z}"
def liste():
    L = []
    for v, t in ((20, 25), (20, 60), (12, 25), (5, 25), (3.3, 0)):
        L.append((f"branchement {v} V, {t} °C", v, t, "", 3 if v < 6 else 1, dict(e="integ pm", vfin=f"find v(vin) at={2.99 if v<6 else .99}")))
    P = lambda v: 2.7 if v < 6 else .9
    for v, t in ((20, 25), (20, 60), (5, 25), (3.3, 60)):   # rampe de charge 0 -> 5 A
        d = P(v); L.append((f"rampe de courant {v} V, {t} °C", v, t, f"Bl vin 0 I=(time>{d} ? min(5,(time-{d})*50) : 0)*tanh(max(v(vin),0)*2)", d+.2, dict(seuil=f"max i {f(d,d+.2)}", ifin=f"avg i {f(d+.15,d+.2)}", perte=f"find vds at={d+.02}")))
    for v, t in ((20, 25), (20, 60), (5, 25), (3.3, 0)):   # court-circuit franc (5 mohms) derrière le fusible
        d = P(v); L.append((f"court-circuit {v} V, {t} °C", v, t, f"Vc cc 0 pwl(0 0 {d} 0 {d+1e-6} 5)\nS1 vin 0 cc 0 sw\n.model sw sw(vt=2.5 vh=0.5 ron=5m roff=10meg)", d+.02, dict(tcoupe=f"when i=0.5 fall=last", e=f"integ pm {f(d,d+.02)}", ifin=f"avg i {f(d+.015,d+.02)}", isc=f"max i {f(d,d+.02)}")))
    L.append(("appels de 1,5 A pendant 5 ms, 20 V, 60 °C", 20, 60, "Vp cp 0 pulse(0 1.5 0.9 10u 10u 5m 10m)\nBp vin 0 I=v(cp)*tanh(max(v(vin),0)*2)", 1, dict(ifin=f"avg i {f(.95,1)}")))
    L.append(("branchement en court-circuit, 20 V", 20, 25, "Rcc vin 0 0.05", .5, dict(e="integ pm", ifin=f"avg i {f(.45,.5)}")))
    for v in (20, 12, 5):   # court-circuit au pire moment : transistor en train de s'ouvrir
        for d in ((.06, .1, .15, .2, .3) if v > 6 else (.4, .5, .6, .8)): L.append((f"court-circuit pendant l'ouverture, {v} V, {d} s", v, 25, f"Vc cc 0 pwl(0 0 {d} 0 {d+1e-6} 5)\nS1 vin 0 cc 0 sw\n.model sw sw(vt=2.5 vh=0.5 ron=50m roff=10meg)", d+.4, dict(ifin=f"avg i {f(d+.35,d+.4)}")))
    for v, q in ((20, .02), (20, .2), (20, 2), (20, 5), (12, .02), (12, 5), (5, .2)):   # entrée débranchée puis rebranchée q secondes plus tard, 0,3 A en sortie
        d = P(v); L.append((f"rebranchement après {q:g} s, {v} V", v, 25, f"Vcs cs 0 pwl(0 5 {d} 5 {d+1e-6} 0 {d+q} 0 {d+q+1e-6} 5)\nBl vin 0 I=(time>{d-.1} ? 0.15 : 0)*(1+tanh((v(vin)-3)*5))", d+q+1, dict(vavant=f"find v(vin) at={d+q-1e-4}", ireb=f"max i {f(d+q-1e-4,d+q+1)}", treb=f"max v(t1) {f(d+q-1e-4,d+q+1)}", ifin=f"avg i {f(d+q+.9,d+q+1)}", vfin=f"find v(vin) at={d+q+.99}")))
    return L
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(6) as e:
        for n, r in e.map(cas, liste()+[("branchement %s V sur court-circuit, %s °C" % (v, t), v, t, "Rcc vin 0 0.05", .5, dict(e="integ pm", ifin=f"avg i {f(.45,.5)}")) for v, t in ((20, 60), (12, 25), (5, 25))]): print(f"{n:42}", " ".join(f"{k}={v:.3g}" if v is not None else f"{k}=?" for k, v in r.items()), flush=True)
