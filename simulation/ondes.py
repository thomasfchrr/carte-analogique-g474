"""Formes d'onde pour docs/figures : fusible électronique et branchement USB. Écrit donnees/ondes_*.csv (Python de KiCad)."""
import os, sys, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fusible as f, usb_branchement as u
ng, C = f.ng, f.C; D = os.path.dirname(os.path.abspath(__file__))+"/donnees/"
def trace(nom, cols, t0, t1, n=1500, brut=False):   # cols : {nom de colonne : vecteur ngspice}, n points entre t0 et t1
    t = f"_o{os.getpid()}.txt"; brut or ng.ngSpice_Command(f"linearize {' '.join(cols.values())}".encode()); ng.ngSpice_Command(f"wrdata {t} {' '.join(cols.values())}".encode())
    d = [list(map(float, l.split())) for l in open(t)]; os.remove(t); d = [x for x in d if t0 <= x[0] <= t1]; d = d[::max(1, len(d)//n)]
    with open(D+nom, "w", encoding="utf-8", newline="\n") as s: s.write("t_ms,"+",".join(cols)+"\n"); [s.write(",".join(f"{v:.7g}" for v in [(x[0]-t0)*1e3]+x[1::2])+"\n") for x in d]
    return f"{nom} {len(d)} points"
def fus(a):
    nom, cas, t0, t1 = a; f.cas(cas); return trace(nom, dict(entree_v="v(extp)", sortie_v="v(vin)", shunt_v="v(s)"), t0, t1, brut=t1-t0 < 1e-3)
def usb(a):
    nom, cas = a; u.cas(cas); return trace(nom, dict(prise_a_v="v(va)", prise_b_v="v(vb)", cinq_v="v(v5)", trois_v="v(v3)"), .015, .06)
def fait(x): return (fus if len(x) == 4 else usb)(x)
if __name__ == "__main__":
    cc = lambda d: f"Vc cc 0 pwl(0 0 {d} 0 {d+1e-6} 5)\nS1 vin 0 cc 0 sw\n.model sw sw(vt=2.5 vh=0.5 ron=5m roff=10meg)"; p = "find v(vin) at=0.1"
    L = [("ondes_fusible_branchement.csv", ("b", 20, 25, "", 1, dict(e=p)), 0, 1), ("ondes_fusible_court.csv", ("c", 20, 25, cc(.9), .9006, dict(e=p)), .89995, .9006), ("ondes_fusible_rampe.csv", ("r", 20, 25, "Bl vin 0 I=(time>0.3 ? min(5,(time-0.3)*50) : 0)*tanh(max(v(vin),0)*2)", .4, dict(e=p)), .29, .4),
         ("ondes_usb_branche.csv", ("A 5 V, B se branche", 5, [(0, 1)], 5, [(0, 0), (.02, 1)], 0)), ("ondes_usb_debranche.csv", ("A 5 V, A se débranche", 5, [(0, 1), (.03, 0)], 5, [(0, 1)], 0))]
    with cf.ProcessPoolExecutor(3) as e: [print(r, flush=True) for r in e.map(fait, L)]
