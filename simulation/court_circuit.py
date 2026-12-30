"""Accidents en sortie, au transistor près, derrière le vrai fusible électronique (fusible.py) : court-circuit avec et sans réaction du firmware, arrêt brutal du G474 en pleine découpe.
Bobine FXL1040 : 22 uH jusqu'à 5,5 A, puis 6 uH une fois saturée (estimation). Alarme du firmware : 3 A, puis 6 us (une période et la mesure).
Température : même réseau thermique SOT-23 que le fusible, à partir de 25 °C. shortcut: commandes de grille idéales, à remplacer par les vrais étages si une pointe dépasse la fiche."""
import concurrent.futures as cf, csv, os, sys
import fusible as f
THERM = lambda k, p: f"""Bth{k} 0 {k}1 I=max(0,{p})
Rt{k}1 {k}1 {k}2 2
Ct{k}1 {k}1 {k}2 100u
Rt{k}2 {k}2 {k}3 10
Ct{k}2 {k}2 {k}3 1m
Rt{k}3 {k}3 0 85
Ct{k}3 {k}3 0 6m
"""
def etage(d, mode, vo, rap, io, court, alarme, stop=None):   # d : début de la découpe ; court-circuit ou arrêt 2 ms plus tard
    T, t0 = 5e-6, d+2e-3; pa = f"PULSE(0 1 {d} 20n 20n {rap*T} {T})"; na = f"PULSE(0 1 {d+rap*T+.5e-6} 20n 20n {(1-rap)*T-1.3e-6} {T})"
    marche = f"(time>{d} && V(lt)<{6 if alarme else 1e9} && time<{t0 if stop else 1e9})"; ha, la, hb, lb = ("V(pa)>0.5", "V(na)>0.5", "1", "0") if mode == "buck" else ("1", "0", "V(pa)>0.5", "V(na)>0.5")
    return f"""Vpa pa 0 {pa}
Vna na 0 {na}
Bl 0 lt I=(time>{t0-1e-5} && (abs(i(Vil))>3 || V(lt)>0.1) ? 1m : 0)
Clt lt 0 1n
Rlt lt 0 1g
Bga vin gxa V=(({ha}) && {marche} ? min(5.2,V(vin)) : 0)
Rga gxa gpa 50
Bgna gxna 0 V=(({la}) && {marche} ? 3.3 : 0)
Rgna gxna gna 35
Bgb vo gxb V=(({hb}) && {marche} ? min(5.2,max(0,V(vo))) : 0)
Rgb gxb gpb 50
Bgnb gxnb 0 V=(({lb}) && {marche} ? 3.3 : 0)
Rgnb gxnb gnb 35
M301 swx gpa vin mp
Vi1 swx swa 0
M302 swy gna 0 mn
Vi2 swa swy 0
M304 swb gnb 0 mn
M303 swb gpb vo mp
D313 swb vo ss34
Rla swa la 0.066
Bphi 0 phi I=V(la)-V(lb)
Cphi phi 0 1u ic=0
Rphi phi 0 1g
Bcoil la lbx I=V(phi)/22+(abs(V(phi))>121 ? sgn(V(phi))*(abs(V(phi))-121)*(1/6-1/22) : 0)
Vil lbx lb 0
Rlb lb swb 1u
Co vo vox 220u ic={vo}
Rco vox 0 0.15
Coc vo 0 12u ic={vo}
Dz 0 vo dt
Vr rr 0 pwl(0 0 {d} 0 {d+1e-6} 1)
Bch vo 0 I=V(rr)*{io}*tanh(max(V(vo),0)*2)
{f"Vcc cc 0 pwl(0 0 {t0} 0 {t0+1e-6} 5)" if court else "Vcc cc 0 0"}
Scc vo 0 cc 0 swcc
.model swcc sw(vt=2.5 vh=0.5 ron=30m roff=100meg)
{THERM('q', 'V(vin,swx)*i(Vi1)')}{THERM('r', 'V(swy)*i(Vi2)')}"""
def liste():
    L = []
    for nom, v, mode, vo, rap, io in (("12 vers 5 V", 12, "buck", 5, .44, 1), ("20 vers 12 V", 20, "buck", 12, .63, 1), ("12 vers 18 V", 12, "boost", 18, .47, .7), ("5 vers 9 V", 5, "boost", 9, .37, .5)):
        d = 2.7 if v < 6 else .9; t0 = d+2e-3
        for quoi, court, al, stop in (("court-circuit, alarme réglée", 1, 1, 0), ("court-circuit, alarme absente", 1, 0, 0), ("arrêt du G474 en charge", 0, 0, 1)):
            de = f"from={t0} to={t0+6e-3}"
            L.append((f"{nom} : {quoi}", v, 25, etage(d, mode, vo, rap, io, court, al, stop), t0+6e-3, dict(avant=f"find v(vo) at={t0-1e-5}", q301avant=f"find v(q1) at={t0-1e-5}", iq301=f"max i(vi1) {de}", bobine=f"max i(vil) {de}", q301=f"max v(q1) {de}", q302=f"max v(r1) {de}", vomax=f"max v(vo) {de}", swamax=f"max v(swa) {de}", swbmax=f"max v(swb) {de}", ifin=f"avg i from={t0+5.5e-3} to={t0+6e-3}", vinfin=f"find v(vin) at={t0+5.9e-3}")))
    return L
def trace(a):   # courant de bobine et tension de sortie autour du court-circuit, pour figures.py
    r = f.cas(a); p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees", "_cc%d.txt" % os.getpid()); f.ng.ngSpice_Command(f"wrdata {p} i(vil) v(vo)".replace(chr(92), "/").encode()); L = [l.split() for l in open(p)]; os.remove(p)
    return a[0], [(float(x[0])-a[4]+6e-3, float(x[1]), float(x[3])) for x in L if -2e-5 < float(x[0])-a[4]+6e-3 < 1.5e-4]
if __name__ == "__main__":
    if sys.argv[1:] == ["trace"]:
        with cf.ProcessPoolExecutor(2) as e, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees", "court_circuit.csv"), "w", newline="", encoding="utf-8") as g:
            w = csv.writer(g); w.writerow(["cas", "t_us", "bobine_a", "sortie_v"]); [w.writerow([n, "%.2f" % (t*1e6), "%.2f" % i, "%.2f" % v]) for n, p in e.map(trace, liste()[3:5]) for k, (t, i, v) in enumerate(p) if k == 0 or int(t*4e6) != int(p[k-1][0]*4e6)]
        raise SystemExit
    L = liste(); L = [L[int(i)] for i in sys.argv[1:]] or L
    with cf.ProcessPoolExecutor(int(os.environ.get("N", 5))) as e:
        for n, r in e.map(f.cas, L): print(f"{n:52}", " ".join(f"{k}={v:.3g}" if v is not None else f"{k}=?" for k, v in r.items()), flush=True)
