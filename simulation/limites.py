"""Pires cas de la régulation : charge branchée ou débranchée d'un coup, zéro de courant faux de 0,3 A, entrée baissée volontairement avec la règle d'arrêt.
Vérifie que COMP3 (consigne + 15 %, au moins + 0,5 V, 22 V au plus) ne coupe jamais à tort, même avec 0,16 V de décalage, et que l'arrêt sous 2,4 V ne gêne ni une entrée de 3,3 V chargée ni une baisse voulue."""
import concurrent.futures as cf, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import regulation_g4 as r
V = r.VIDE; ARRET = dict(vmin=2.4, relance=.01); comp3 = lambda c: min(22, max(1.15*c, c+.5))-.16; fr = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")
imax = lambda v, c: min(1, round(1.5*v*.8/c, 1))   # charge permise : 1,5 A à l'entrée, 80 % de rendement
SAUTS = [(v, v, c, a, 1e-5, b) for v, c in ((3.3, 1.8), (12, 1.8), (20, 1.8), (3.3, 3.3), (5, 3.3), (20, 3.3), (3.3, 5), (5, 5), (12, 5), (20, 5), (5, 12), (12, 12), (20, 12), (5, 20), (12, 20), (20, 20)) for a, b in ((V, imax(v, c)), (imax(v, c), V))]
DECALES = [(x, d) for x in SAUTS if x[2] in (5, 12, 20) for d in (-.3, .3)]
ENTREES = [((a, b, c, i, f), dict(duree=.04, **ARRET)) for a, b, c, i in ((12, 5, 5, .5), (20, 12, 12, .5), (20, 5, 5, .5), (5, 3.3, 5, .3), (12, 3.3, 5, .3), (12, 5, 12, .2)) for f in (1e-5, 5e-3)]+[((3.3, 3.3, c, V, 1e-5, imax(3.3, c)), dict(duree=.04, **ARRET)) for c in (1.8, 3.3, 5, 12)]
def saut(x):
    a, d = x; r.DECAL = d; k = r.cas(a)[1]; return a, d, k["bas"], k["haut"], k["fin"]
def entree(x):
    a, o = x; r.DECAL = 0; _, h, en, _ = r.cas(a, o); return a, min(en[int(.012/r.T):]), min(v for t, v, _ in h if t > .012), h[-1][1]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ok = True; nom = lambda i: "à vide" if i == V else fr(i, 1)+" A"
    with cf.ProcessPoolExecutor(int(os.environ.get("P", 5))) as e:
        print("Charge changée d'un coup | Creux | Pointe | COMP3 coupe au plus tôt à"); pire = {}
        for a, d, bas, haut, fin in e.map(saut, [(x, 0) for x in SAUTS]):
            c = a[2]; bon = c+haut < comp3(c); ok &= bon; k = "branchée" if a[3] == V else "débranchée"
            pire[c, k] = min(pire.get((c, k), 0), bas) if k == "branchée" else max(pire.get((c, k), 0), haut)
            print(f"{fr(a[0], 1)} V vers {fr(c, 1)} V, {nom(a[3])} puis {nom(a[5])} | {fr(bas)} V ({bas/c*100:.0f} %) | {fr(haut)} V | {fr(comp3(c))} V {'' if bon else 'COUPE À TORT'}")
        print("\nPire par sortie :", " ; ".join(f"{fr(c, 1)} V {k} {fr(x)} V ({x/c*100:.0f} %)" for (c, k), x in sorted(pire.items())))
        print("\nZéro de courant faux de 0,3 A"); p = [0, 0]
        for a, d, bas, haut, fin in e.map(saut, DECALES):
            c = a[2]; p = [min(p[0], bas/c), max(p[1], haut/c)]; bon = c+haut < comp3(c) and abs(fin/c-1) < (.13 if a[0] == 3.3 else .06); ok &= bon
            if bas/c < -.07 or haut/c > .05 or not bon: print(f"{fr(a[0], 1)} V vers {c} V, {nom(a[3])} puis {nom(a[5])}, {'+' if d > 0 else '-'}0,3 A : creux {fr(bas)} V ({bas/c*100:.0f} %), pointe {fr(haut)} V, finit à {fr(fin)} V {'' if bon else 'À REVOIR'}")
        print(f"Au pire : {p[0]*100:.0f} % et +{p[1]*100:.0f} %\n\nEntrée baissée exprès, ou 3,3 V chargés, avec l'arrêt sous 2,4 V")
        for a, bas, creux, fin in e.map(entree, ENTREES):
            bon = bas > 2.4 and abs(fin/a[2]-1) < .06; ok &= bon; i = a[5] if len(a) > 5 else a[3]
            print(f"{fr(a[0], 1)} vers {fr(a[1], 1)} V en {a[4]*1e3:g} ms, sortie {fr(a[2], 1)} V {nom(i)} : entrée au plus bas {fr(bas)} V, creux {fr(creux)} V, finit à {fr(fin)} V {'ok' if bon else 'À REVOIR'}")
    print("tout est bon" if ok else "À REVOIR"); raise SystemExit(not ok)
