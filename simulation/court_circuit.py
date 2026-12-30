"""Accidents en sortie, au transistor près, derrière le vrai fusible électronique (fusible.py) : court-circuit franc (30 mohms) selon les alarmes réglées, arrêt brutal du G474 en pleine découpe.
Le shunt commun voit i(Q304) - i(Q302), donc rien quand les deux conduisent. Une mesure par période de 5 us, puis 0,7 us de conversion et de coupure. Instant de mesure :
- abaisseur et mixte : 220 ns avant la fin de la période, dans le temps mort où la diode de Q302 conduit encore ;
- élévateur : 220 ns avant l'arrêt de Q304.
Alarmes :
- courant : ampli interne (0,25 us de constante de temps), seuil 3 A ;
- tension : diviseur de sortie (2 us), seuil à la moitié de la consigne.
Le rapport cyclique reste figé : le programme est supposé ne rien faire. Bobine FXL1040 : 22 uH jusqu'à 5,5 A, puis 6 uH une fois saturée (estimation).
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
T, FIN = 5e-6, 6e-3
def etage(d, mode, vo, rap, io, court, alarme, stop=0):   # d : début de la découpe ; court-circuit ou arrêt 2 ms plus tard
    t0 = d+2e-3; pa = f"PULSE(0 1 {d} 20n 20n {rap*T} {T})"; na = f"PULSE(0 1 {d+rap*T+.5e-6} 20n 20n {max(.05e-6, (1-rap)*T-(1e-6 if mode == 'boost' else 1.3e-6))} {T})"; DB = .55
    marche = f"(time>{d} && V(lt)<0.7 && time<{t0 if stop else 1e9})"; ha, la, hb, lb = {"buck": ("V(pa)>0.5", "V(na)>0.5", "1", "0"), "boost": ("1", "0", "V(pa)>0.5", "V(na)>0.5"), "mixte": ("V(pa)>0.5", "V(na)>0.5", "V(pb)>0.5", "V(nb)>0.5")}[mode]
    vu = {"aucune": "0", "courant": "(abs(V(am))>3)", "courant et tension": f"(abs(V(am))>3 || V(vf)<{vo/2})"}[alarme]
    return f"""Vpa pa 0 {pa}
Vna na 0 {na}
Vpb pb 0 PULSE(0 1 {d} 20n 20n {DB*T} {T})
Vnb nb 0 PULSE(0 1 {d+DB*T+.5e-6} 20n 20n {(1-DB)*T-1e-6} {T})
Bam ama 0 V=i(Vi4)-i(Vi2)
Ram ama am 1k
Cam am 0 250p
Bvf vfa 0 V=V(vo)
Rvf vfa vf 1k
Cvf vf 0 2n
Vsm sm 0 PULSE(0 1 {d+(1-(.144 if mode == "boost" else .044))*T} 10n 10n 60n {T})
Bl 0 lt I=(time>{t0-1e-5} ? (V(lt)>0.1 ? 1m : V(sm)>0.5 && {vu} ? 5m : 0) : 0)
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
M304 swz gnb 0 mn
Vi4 swb swz 0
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
CONV = (("12 vers 5 V, 1 A", 12, "buck", 5, .44, 1), ("20 vers 12 V, 1 A", 20, "buck", 12, .63, 1), ("20 vers 14,5 V, 1 A", 20, "buck", 14.5, .73, 1), ("5 vers 9 V, 0,5 A", 5, "boost", 9, .37, .5), ("12 vers 18 V, 0,7 A", 12, "boost", 18, .47, .7), ("18 vers 20 V, 0,7 A", 18, "boost", 20, .72, .7), ("20 vers 16 V, 0,9 A", 20, "mixte", 16, .62, .9), ("20 vers 20 V, 0,7 A", 20, "mixte", 20, .77, .7), ("5 vers 5 V, 0,7 A", 5, "mixte", 5, .77, .7))
def liste():
    L = []
    for nom, v, mode, vo, rap, io in CONV:
        d = 2.7 if v < 6 else .9; t0 = d+2e-3; de = f"from={t0} to={t0+FIN}"
        for quoi, court, al, stop in (("courant et tension", 1, "courant et tension", 0), ("courant seul", 1, "courant", 0), ("aucune alarme", 1, "aucune", 0), ("reset du G474", 0, "aucune", 1)):
            L.append((f"{nom} ; {quoi}", v, 25, etage(d, mode, vo, rap, io, court, al, stop), t0+FIN, dict(avant=f"find v(vo) at={t0-1e-5}", bobine=f"max i(vil) {de}", q301=f"max i(vi1) {de}", t301=f"max v(q1) {de}", t302=f"max v(r1) {de}", vomax=f"max v(vo) {de}", swamax=f"max v(swa) {de}", swbmax=f"max v(swb) {de}", vinfin=f"find v(vin) at={t0+FIN-1e-4}", coupe=f"trig at={t0} targ v(lt) val=0.69 rise=1")))
    return L
def trace(a):   # courant de bobine et tension de sortie autour du court-circuit, pour figures.py
    r = f.cas(a); p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees", "_cc%d.txt" % os.getpid()); f.ng.ngSpice_Command(f"wrdata {p} i(vil) v(vo)".replace(chr(92), "/").encode()); L = [l.split() for l in open(p)]; os.remove(p)
    return a[0], [(float(x[0])-a[4]+FIN, float(x[1]), float(x[3])) for x in L if -2e-5 < float(x[0])-a[4]+FIN < 1.5e-4]
if __name__ == "__main__":
    L = liste(); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees")
    if sys.argv[1:] == ["trace"]:
        with cf.ProcessPoolExecutor(3) as e, open(D+"/court_circuit.csv", "w", newline="", encoding="utf-8") as g:
            w = csv.writer(g); w.writerow(["cas", "t_us", "bobine_a", "sortie_v"]); [w.writerow([n, "%.2f" % (t*1e6), "%.2f" % i, "%.2f" % v]) for n, p in e.map(trace, L[20:23]) for k, (t, i, v) in enumerate(p) if k == 0 or int(t*4e6) != int(p[k-1][0]*4e6)]
        raise SystemExit
    L = [L[int(i)] for i in sys.argv[1:]] or L; R = []
    with cf.ProcessPoolExecutor(int(os.environ.get("N", 5))) as e:
        for n, r in e.map(f.cas, L):
            t = r["coupe"] and r["coupe"]*1e6; R.append((n, r))
            print(f"{n:42} sortie {r['avant']:.1f} V, bobine {r['bobine']:.1f} A, Q301 {r['q301']:.1f} A, échauffement Q301 {r['t301']:.0f} et Q302 {r['t302']:.0f} °C, pointes A {r['swamax']:.1f} et B {r['swbmax']:.1f} V, {'pas de coupure' if not t or t > 6e3 else 'coupé en %.1f us' % t}", flush=True)
    assert all(r["q301"] < 27 and r["swbmax"] < 30 for n, r in R if "aucune" not in n), "la fiche du AO3401A (27 A, 30 V) est dépassée malgré les alarmes"
