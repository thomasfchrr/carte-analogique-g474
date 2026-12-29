"""Boucle de régulation que le firmware devra appliquer : courant de bobine (8 kHz) dans tension de sortie, modèle moyen avec retard de calcul.
Démarrage progressif en 10 ms, puis échelons de charge 10 % -> 100 % -> 10 %. Variables : FV (Hz), ESR (ohm), CO (F), RETARD (s)."""
import sys, os, re, concurrent.futures as cf, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buckboost as b
ng, log, C = b.ng, b.log, b.C
E = lambda k, d: float(os.environ.get(k, d)); FV, ESR, CO, RET, FI = E("FV", 1200), E("ESR", .15), E("CO", 220e-6), E("RETARD", 7.5e-6), E("FI", 8000)
IMAX = E("IMAX", 2.0); KPI = 2*math.pi*FI*22e-6; KII = KPI*2*math.pi*FI/8; KPV = 2*math.pi*FV*(CO+15e-6); KIV = KPV*2*math.pi*FV/6
def cas(a):
    vin, vo, io = a; d = f"(v(cmd)/max(1,v(vin)))"
    # rapports cycliques moyens : abaisseur, mixte (bras B à 75 % effectifs), élévateur. shortcut: passage continu entre modes ; le firmware saute avec 3 % d'hystérésis, à mesurer sur la carte
    net = f"""* regulation
Vs s0 0 {vin}
Rs s0 s1 0.45
Ls s1 vin 2u
C1 vin c1 220u ic={vin}
R1 c1 0 0.15
C2 vin 0 12u ic={vin}
Bm m 0 V=max(0.01,{d})
Bdb db 0 V=max(0.15,min(0.875-0.125*tanh((v(m)-0.74)/0.02),1/v(m)))
Bda da 0 V=min(1,v(db)*v(m))
Bin vin 0 I=v(da)*i(L1)
Ba sa 0 V=v(da)*v(vin)
L1 sa sb 22u ic=0
Rl sb sc 0.17
Bb sc 0 V=v(db)*v(vo)
Bo 0 vo I=v(db)*i(L1)
C3 vo c3 {CO} ic=0
R3 c3 0 {ESR}
C4 vo 0 15u ic=0
Vref ref 0 pwl(0 0 1m 0 11m {vo})
Vio cio 0 pwl(0 {io*.1} 20m {io*.1} 20.01m {io} 28m {io} 28.01m {io*.1})
Bch vo 0 I=v(cio)*tanh(2*max(0,v(vo)))
* mesures filtrees, puis regulateurs a saturation
Rm vo vm 1k
Cm vm 0 3n
Be ev 0 V=v(ref)-v(vm)
Biv 0 iv I=(v(ev)>0 && v(iref)>={IMAX}) || (v(ev)<0 && v(iref)<=-0.2) ? 0 : {KIV}*v(ev)*1m
Civ iv 0 1m ic=0
Riv iv 0 1meg
Bir iref 0 V=min({IMAX},max(-0.2,{KPV}*v(ev)+v(iv)))
Bei ei 0 V=v(iref)-i(L1)
Bii 0 ii I={KII}*v(ei)*1m
Cii ii 0 1m ic=0
Rii ii 0 1meg
Bcm c0 0 V=min({min(5*vin, 26)},max(0,{KPI}*v(ei)+v(ii)+v(vm)*{'1' if vo else '0'}))
Rd1 c0 cd1 1k
Cd1 cd1 0 {RET/2/1e3}
Bd2 cd2 0 V=v(cd1)
Rd2 cd2 cmd 1k
Cd2 cmd 0 {RET/2/1e3}
Rcm cmd 0 1g
.options reltol=1e-3 abstol=1e-9 vntol=1e-5 method=gear itl4=200
.tran 1u 38m 0 1u uic
.end"""
    l = net.splitlines(); ng.ngSpice_Circ((C.c_char_p*(len(l)+1))(*[s.encode() for s in l], None)); log.clear(); ng.ngSpice_Command(b"run"); fin = log[-6:]; r = {}
    ng.ngSpice_Command(b"let iin=-i(vs)")
    for n, e in dict(dep="max v(vo) from=0 to=19.9m", final="find v(vo) at=19.9m", creux="min v(vo) from=20m to=28m", pic="max v(vo) from=28m to=38m", fin="find v(vo) at=27.9m", ilmax="max i(l1)", iemax="max iin", osc="pp v(vo) from=26m to=27.9m").items():
        log.clear(); ng.ngSpice_Command(f"meas tran {n} {e}".encode()); t = re.findall(r"=\s*([-+.\de]+)", " ".join(s for s in log if s.lower().startswith("stdout "+n) or s.lower().startswith(n))); r[n] = float(t[0]) if t else float("nan")
    if r["osc"] != r["osc"]: print(a, fin, log[-3:])
    return a, r
CAS = [(5, 3.3, 1), (12, 5, 1), (20, 5, 1), (20, 12, 1), (4.3, 9, .5), (12, 18, .7), (12, 12, .8), (20, 1.8, 1), (3.3, 1.8, .5), (3.3, 5, .3), (4, 5, .5), (20, 18, .8), (18, 20, .7), (5, 20, .2)]
if __name__ == "__main__":
    ok = True
    with cf.ProcessPoolExecutor(6, max_tasks_per_child=1) as e:
        for (vi, vo, io), r in e.map(cas, CAS):
            bon = abs(r["final"]/vo-1) < .01 and abs(r["fin"]/vo-1) < .02 and r["osc"] < .02*vo and r["dep"] < vo*1.05 and r["pic"] < 22.6; ok &= bon
            print(f"{vi:>4} -> {vo:>4} V, {io*.1:.2f} -> {io:.2f} A : démarrage max {r['dep']:5.2f} V | creux {(r['creux']-vo)*1e3:+5.0f} mV ({(r['creux']/vo-1)*100:+.0f} %) | pic {(r['pic']-vo)*1e3:+5.0f} mV | oscillation {r['osc']*1e3:.0f} mV | bobine {r['ilmax']:.1f} A, entrée {r['iemax']:.1f} A {'ok' if bon else 'À REVOIR'}")
    print("régulation stable partout" if ok else "RÉGULATION À REVOIR"); raise SystemExit(not ok)
