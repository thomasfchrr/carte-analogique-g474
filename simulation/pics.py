"""Pics de tension sur les quatre MOSFET avec l'inductance du cuivre routé (pistes.py), calculés par pas de 0,3 ns au plus. Fiche : 30 V. Python de KiCad.
LPA, LPB, LSH, LG et LHF en nH donnent l'inductance ; RDA son amortissement. Code 1 au-dessus de 27 V (10 % de marge).
shortcut: capacités de sortie des modèles VDMOS calées sur les fiches, cuivre estimé par formules ; à vérifier à l'oscilloscope sur SWA et SWB."""
import concurrent.futures as cf, os, sys
import buckboost as b
CAS = [(20, 5, 1), (20, 12, 1), (20, 18, .8), (18, 20, .7), (12, 20, .8), (5, 20, .3)]
def un(c):
    r = b.point(c); d = r["d"]; m = r["mode"].split()[0]; f = (d, 1) if m == "buck" else (1, d) if m == "boost" else (d, b.DB); il = c[2]*max(1, c[1]/c[0])/(1 if m != "mixte" else b.DB+.2)
    b.METH, b.PASMAX = "trap", "0.3n"; q = b.simule(c[0], c[1], *f, il, n=5, m=2); return c, m, q, r
if __name__ == "__main__":
    pire = 0
    L = [CAS[int(i)] for i in os.environ["CAS"].split()] if "CAS" in os.environ else CAS
    with cf.ProcessPoolExecutor(int(os.environ.get("N", 3))) as e:
        for c, m, q, r in e.map(un, L):
            v = [q[k] for k in ("vha", "vla", "vhb", "vlb")]; pire = max(pire, *v); print(f"{sys.argv[1] if len(sys.argv) > 1 else '':22} {c[0]:>2} -> {c[1]:>2} V, {c[2]} A ({m}) : Q301 {v[0]:.1f}  Q302 {v[1]:.1f}  Q303 {v[2]:.1f}  Q304 {v[3]:.1f} V (pas de 2 ns : {max(r[k] for k in ('vha','vla','vhb','vlb')):.1f})", flush=True)
    print(f"{sys.argv[1] if len(sys.argv) > 1 else ''} : pire {pire:.1f} V pour 30"); sys.exit(pire > 27)
