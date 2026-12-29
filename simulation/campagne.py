"""Campagne de mesures simulées du buck-boost : rendement et pertes sur une grille, puis formes d'onde. Écrit donnees/rendement.csv et donnees/ondes_*.csv (Python de KiCad).
Inductances de la carte routée dans LPA, LPB, LSH, LG (simulation/pistes.py). Usage : campagne.py [grille] [ondes] [limites]"""
import concurrent.futures as cf, csv, os, sys
import buckboost as b
D = os.path.dirname(os.path.abspath(__file__))+"/donnees/"; os.makedirs(D, exist_ok=True)
PAIRES = [(5, 3.3), (12, 3.3), (12, 5), (20, 5), (20, 12), (12, 12), (5, 12), (12, 18), (18, 20), (5, 20)]; COURANTS = (.1, .2, .35, .5, .75, 1.)
IE = 2.2   # courant d'entrée soutenu admis par le fusible électronique
soutenu = lambda v, o: min(1, .85*v*1.8/o)   # courant de sortie permis : 1,8 A à l'entrée, soit 0,3 A sous le seuil le plus bas du fusible (2,1 A à 60 °C)
def un(a):
    try: return a, b.point(a)
    except SystemExit as e: return a, None
def ondes(a):
    f = D+"_o%g_%g.txt" % a[:2]; r = b.point(a, f); l = [x.split() for x in open(f)]; os.remove(f); T = 1/b.F*1e6; t0 = float(l[-1][0])*1e6-2*T
    with open(D+"ondes_%g_%g.csv" % a[:2], "w", newline="") as g:
        w = csv.writer(g); w.writerow(["t_us", "swa_v", "swb_v", "bobine_a"]); av = -1
        for x in l:
            t = float(x[0])*1e6-t0
            if t >= 0 and t-av > .004: w.writerow(["%.3f" % t, "%.2f" % float(x[1]), "%.2f" % float(x[3]), "%.3f" % float(x[5])]); av = t
    return a, r
if __name__ == "__main__":
    q = sys.argv[1:] or ["grille", "ondes"]
    with cf.ProcessPoolExecutor(int(os.environ.get("N", 6))) as e:
        if "ondes" in q: [print("ondes", a, "%.0f %%" % r["eta"], flush=True) for a, r in e.map(ondes, [(12, 5, 1), (12, 12, .8), (12, 18, .7)])]
        if "limites" in q:   # points au bord du domaine d'utilisation
            with open(D+"limites.csv", "w", newline="") as g:
                w = csv.writer(g); w.writerow(["entree_v", "sortie_v", "courant_a", "rendement_pct", "pire_transistor_w", "crete_bobine_a"])
                for a, r in e.map(un, [(v, o, round(soutenu(v, o), 2)) for v, o in ((3.3, 5), (3.3, 9), (3.3, 12), (5, 9), (5, 12), (5, 20), (9, 12), (9, 20), (12, 20), (20, 20))]):
                    ok = r and abs(r["io"]/a[2]-1) < .15; print(a, "%.0f %%, pire transistor %.2f W, bobine %.1f A" % (r["eta"], max(r["qha"], r["qba"], r["qhb"], r["qbb"]), r["ipk"]) if ok else "non réglé "+str(r and r["io"]), flush=True)
                    if ok: w.writerow([*a, "%.4g" % r["eta"], "%.3g" % max(r["qha"], r["qba"], r["qhb"], r["qbb"]), "%.3g" % r["ipk"]])
        if "grille" in q:
            L = [(v, o, i) for v, o in PAIRES for i in COURANTS if o*i/v/.85 <= IE]; k = ("eta", "qha", "qba", "qhb", "qbb", "ipk", "io", "d")
            with open(D+"rendement.csv", "w", newline="") as g:
                w = csv.writer(g); w.writerow(["entree_v", "sortie_v", "courant_a", "mode", "rendement_pct", "haut_a_w", "bas_a_w", "haut_b_w", "bas_b_w", "crete_bobine_a", "courant_obtenu_a", "rapport"])
                for a, r in e.map(un, L):
                    ok = r and abs(r["io"]/a[2]-1) < .15; print(a, "%.0f %%" % r["eta"] if ok else "non réglé", flush=True)
                    if ok: w.writerow([*a, r["mode"], *("%.4g" % r[x] for x in k)]); g.flush()
