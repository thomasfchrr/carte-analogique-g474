"""Un transistor qui chauffe voit son seuil baisser, se bloque moins bien, donc chauffe davantage. La carte trouve-t-elle un équilibre ?
Deux tirages à 25 °C : le pire de la fiche (P à -0,5 V, N à 0,65 V) et le typique (-0,9 et 1,05 V). Seuils réduits de 2 mV par °C, 125 °C/W (maximum de la fiche de l'AO3401A), air à 25 puis 40 °C.
Chaque transistor a son équilibre, les autres étant supposés à la même température. Q303 et D313 sont comptés comme une seule puce : résultat prudent. La chaleur des pièces voisines n'est pas comptée.
Écrit donnees/emballement.csv et .txt ; Python de KiCad. Code de sortie 1 si une conversion n'a pas d'équilibre sous 150 °C en version 1.1, air à 25 °C.
shortcut: seuls les seuils des MOSFET suivent la température ; la hausse de leur résistance (+30 % à 100 °C) n'est pas comptée, à mesurer sur la carte."""
import concurrent.futures as cf, csv, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8"); ICI = os.path.dirname(os.path.abspath(__file__)); D = ICI+"/donnees/"; TEMPS = (25, 50, 75, 100, 125, 150); RTH = 125; NOMS = ("Q301", "Q302", "Q303 + D313", "Q304")
MONTAGES = {"0 ohm": {}, "100 nF et BAT54WS": dict(LIAISON="100n", DG="bat")}; TIRAGES = dict(bas=(-.5, .65), typique=(-.9, 1.05))
L = ((20, 5, 1), (20, 12, 1), (12, 18, .5), (12, 18, .7), (20, 18, .6), (20, 18, .8), (18, 20, .7)); DUR = ((12, 18, 1), (12, 20, .9), (20, 18, .8), (20, 20, 1), (5, 20, .3), (5, 20, .35))
def un(a):   # un processus par point : modeles.py lit les seuils à l'import
    n, s, c, t = a; q = subprocess.run([sys.executable, "-X", "utf8", "-c", f"import buckboost as b; r = b.point({c}); print('=', r['io'], r['eta'], *(r[k] for k in ('qha', 'qba', 'qhb', 'qbb')))"], cwd=ICI, capture_output=True, text=True, env=dict(os.environ, VTP=f"{TIRAGES[s][0]+.002*(t-25):.3f}", VTN=f"{TIRAGES[s][1]-.002*(t-25):.3f}", **MONTAGES[n])).stdout
    x = [float(k) for k in q.split("=")[-1].split()] if "=" in q else []; return a, x[1:] if x and abs(x[0]/c[2]-1) < .12 else None
def equilibre(p, air):   # premier point où la chaleur évacuée dépasse la chaleur produite
    for (a, pa), (b, pb) in zip(p, p[1:]):
        ea, eb = pa-(a-air)/RTH, pb-(b-air)/RTH
        if ea >= 0 >= eb: return a+(b-a)*ea/(ea-eb)
    return 0 if p[0][1] < (p[0][0]-air)/RTH else 999
def pire(p, air): return max((equilibre([(t, w[k]) for t, _, *w in p], air), NOMS[k]) for k in range(4))
if __name__ == "__main__":
    G = [(n, "bas", c) for n in MONTAGES for c in L]+[("0 ohm", "typique", c) for c in DUR]; faux = 0
    with cf.ThreadPoolExecutor(int(os.environ.get("N", 7))) as e: r = dict(e.map(un, [(*g, t) for g in G for t in TEMPS]))
    with open(D+"emballement.csv", "w", newline="") as g, open(D+"emballement.txt", "w", encoding="utf-8") as h:
        w = csv.writer(g); w.writerow(["montage", "seuils", "entree_v", "sortie_v", "courant_a", "puce_c", "rendement_pct", "q301_w", "q302_w", "q303_d313_w", "q304_w", "pire_transistor_w"])
        for n, s, c in G:
            p = [(t, *r[n, s, c, t]) for t in TEMPS if r[n, s, c, t]]; [w.writerow([n, s, *c, t, f"{e:.4g}", *(f"{x:.3g}" for x in q), f"{max(q):.3g}"]) for t, e, *q in p]
            v = {air: pire(p, air) for air in (25, 40)}; faux |= n == "0 ohm" and v[25][0] == 999
            l = f"{n:18} seuils {s:8} {c[0]:>2} -> {c[1]:>2} V, {c[2]:<4} A : "+" ; ".join(f"air à {k} °C : "+(f"{x[0]:.0f} °C" if x[0] < 999 else "EMBALLEMENT")+f" ({x[1]})" for k, x in v.items())+f" ; {len(p)} points"; print(l, flush=True); print(l, file=h)
    sys.exit(faux)
