"""Règle de pause (regulation_g4.py) au transistor près : le pont découpe 100 périodes, s'arrête 1 ms, puis repart. La reprise fait-elle passer plus de courant dans les transistors que la marche normale ?
Usage : pause.py, avec le Python de KiCad ; VTP et VTN choisissent les seuils (modeles.py). Code de sortie 1 si une pointe de la reprise dépasse la fiche de l'AO3400A et de l'AO3401A (27 A au plus en impulsion) ou 1,5 fois la marche normale."""
import concurrent.futures as cf, os, sys
SEUILS = dict(bas=("-0.5", "0.65"), typique=("-0.9", "1.05"), haut=("-1.3", "1.45"))
def un(a):
    s, (vin, vout, da, db) = a; os.environ.update(VTP=SEUILS[s][0], VTN=SEUILS[s][1]); import buckboost as b
    T = 5e-6; M = [(f"{n}{j}", f"max {e} from={t0*T} to={t1*T}") for j, (t0, t1) in enumerate(((80, 100), (299, 320))) for n, e in (("ma", "i(vsa)"), ("mb", "i(vna)"), ("mc", "i(vnb)"), ("md", "i(la)"))]
    r = b.simule(vin, vout, da, db, 0, n=320, m=241, pause=(100, 300), mesures=M); return s, (vin, vout), [[r[n+j] for n in ("ma", "mb", "mc", "md")] for j in "01"]
CAS = [(20, 5, .22, 1), (12, 5, .4, 1), (5, 9, 1, .37), (12, 12, .57, .55)]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ok = True
    with cf.ProcessPoolExecutor(4, max_tasks_per_child=1) as e:
        for s, (vi, vo), (n, r) in e.map(un, [(s, c) for s in SEUILS for c in CAS]):
            bon = all(y < 27 and y < 1.5*max(x, 3) for x, y in zip(n, r)); ok &= bon
            print(f"seuils {s:8} {vi:>3} -> {vo:>2} V : crêtes Q301 / Q302 / Q304 / bobine, en marche "+" / ".join(f"{x:.1f}" for x in n)+" A, à la reprise "+" / ".join(f"{x:.1f}" for x in r)+f" A {'ok' if bon else 'À REVOIR'}", flush=True)
    raise SystemExit(not ok)
