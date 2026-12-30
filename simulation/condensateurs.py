"""C353 (entrée) et C364 (sortie) viennent du stock et sont soudés à la main : que se passe-t-il s'ils sont secs, trop petits ou oubliés ?
Rejoue les 12 sauts d'entrée de regulation_g4.py avec d'autres condensateurs ; le firmware, lui, croit toujours avoir 220 uF. Écrit donnees/condensateurs.csv et condensateurs_trace.csv."""
import concurrent.futures as cf, csv, importlib, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
ESSAIS = [("Prévu : 220 µF, 0,15 Ω", {}), ("Sortie 220 µF, 0,03 Ω", dict(ESR=.03)), ("Sortie 220 µF, 0,5 Ω", dict(ESR=.5)), ("Sortie 220 µF, 1 Ω", dict(ESR=1)), ("Sortie 220 µF, 2 Ω (sec)", dict(ESR=2)), ("Sortie 220 µF, 5 Ω (très sec)", dict(ESR=5)),
          ("Sortie oubliée", dict(ESR=1000)), ("Sortie 47 µF", dict(CS=47e-6)), ("Sortie 100 µF", dict(CS=100e-6)), ("Sortie 470 µF", dict(CS=470e-6)), ("Sortie 1000 µF", dict(CS=1e-3)),
          ("Entrée 220 µF, 5 Ω (très sec)", dict(ESRE=5)), ("Entrée oubliée", dict(ESRE=1000)), ("Les deux oubliés", dict(ESR=1000, ESRE=1000))]
TRACE = 6   # saut dessiné : 12 vers 5 V, sortie 5 V 0,8 A
def un(a):
    env, i = a
    for k in ("ESR", "ESRE", "CS", "CE"): os.environ.pop(k, None)
    os.environ.update({k: str(v) for k, v in env.items()}); import regulation_g4 as r; r = importlib.reload(r); c = r.CAS[i]; x = r.cas(c)[1]; v = c[2]
    return max(x["haut"], -x["bas"])/v, x["osc"]/v, abs(x["fin"]/v-1), x["trace"] if i == TRACE else None
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); n = 12
    with cf.ProcessPoolExecutor(5) as e: R = list(e.map(un, [(env, i) for _, env in ESSAIS for i in range(n)], chunksize=4))
    with open(D+"/donnees/condensateurs.csv", "w", newline="", encoding="utf-8") as f, open(D+"/donnees/condensateurs_trace.csv", "w", newline="", encoding="utf-8") as g:
        f, g = csv.writer(f), csv.writer(g); f.writerow(["condensateurs", "écart max %", "ondulation max %", "sauts hors limites sur 12"]); g.writerow(["condensateurs", "t_ms", "sortie_v"])
        for k, (nom, _) in enumerate(ESSAIS):
            L = R[k*n:k*n+n]; l = [nom, "%.1f" % (max(x[0] for x in L)*100), "%.1f" % (max(x[1] for x in L)*100), sum(x[0] > .1 or x[1] > .03 or x[2] > .01 for x in L)]; f.writerow(l); print(*l, sep=" | ")
            [g.writerow([nom, "%.3f" % ((t-.012)*1e3), "%.3f" % v]) for t, v, _ in L[TRACE][3]]
    assert max(x[0] for x in R[:n]) < .05 and max(x[0] for x in R[6*n:7*n]) > .2, "le cas prévu doit passer, la sortie oubliée doit se voir"
