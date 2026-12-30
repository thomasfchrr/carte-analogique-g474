"""Démarrages et entrées trop faibles, avec la régulation de regulation_g4.py : consigne qui monte de 0,5 V/ms depuis une sortie vide ou déjà chargée, puis alimentation de laboratoire limitée en courant face à une charge trop gourmande.
Règle d'arrêt : entrée sous 2,4 V -> quatre transistors ouverts, attente, puis nouvelle montée. Attente de 10 à 30 ms ici, 1 s dans le programme."""
import concurrent.futures as cf, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import regulation_g4 as r
V = r.VIDE; ARRET = dict(vmin=2.4, relance=.01)
DEPARTS = [((v, v, c, i, 1e-5), dict(v0=0, duree=.05+(.04 if c > 12 else 0), **ARRET)) for v, c in ((3.3, 5), (5, 5), (12, 5), (20, 5), (20, 1.8), (12, 12), (20, 12), (5, 20), (12, 20)) for i in (V, .2)]+[((v, v, c, V, 1e-5), dict(v0=v0, duree=.05, **ARRET)) for v, c, v0 in ((12, 5, 3), (5, 12, 8), (12, 12, 6))]
FAIBLES = [((5, 5, 5, V, 1e-5), .2), ((5, 5, 5, .1, 1e-5), .2), ((5, 5, 5, .1, 1e-5, .8), .5), ((5, 5, 12, .05, 1e-5, .3), .4), ((12, 12, 5, .2, 1e-5, 1), .3), ((12, 12, 18, .1, 1e-5, .7), .6), ((20, 20, 5, .2, 1e-5, 1), .2), ((12, 2, 5, .5, 2e-3), 99)]
def ouverte(a):   # premier essai du guide : bras A à d sans régulation, Q303 passant ; rend la tension de sortie, la bobine au plus et au moins
    vin, d, io = a; il = vo = haut = bas = 0.; NP = 200; DT = r.T/NP
    for k in range(16000):
        dd = d*min(1, k*r.T/.05)
        for j in range(NP):
            x = (j+.5)/NP; ha = x < dd; ba = dd+r.TD < x < 1-r.TDB; sa = vin-.06*il if ha else -.04*il if ba else vo if il == 0 else -.8 if il > 0 else vin+.8
            avant = il; il += (sa-vo-.14*il)*DT/r.L; il = 0. if not (ha or ba) and avant*il < 0 else il; vo += (il-min(io, 10*vo*io)-vo/8860)*DT/(r.CV+15e-6); haut = max(haut, il); bas = min(bas, il)
    return a, vo, haut, bas
RETOURS = [(a, dict(limite=l, duree=.12, retrait=.03, **dict(ARRET, relance=.03))) for a, l in FAIBLES if len(a) > 5]   # surcharge retirée après 18 ms : la carte doit repartir seule
def un(x): return x, r.cas(*x)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ok = True; f = lambda i: "à vide" if i == V else f"{i:g} A"
    L = [(a, o) for a, o in DEPARTS]+[(a, dict(limite=l, duree=.14, **(s and dict(s, relance=.03)))) for a, l in FAIBLES for s in ({}, ARRET)]
    with cf.ProcessPoolExecutor(5) as e:
        for (a, o), (_, h, en, m) in e.map(un, L):
            c, fin = a[2], h[-1][1]; haut = max(v for _, v, _ in h); d = o["duree"]; fe = en[int((d-.07)/r.T):]; fs = [v for t, v, _ in h if t > d-.07]; im = max(i for *_, i in h)
            if "v0" in o:
                bon = haut < 1.04*c+.05 and abs(fin/c-1) < .035; ok &= bon; print(f"départ {a[0]:>3} V vers {c:>3} V, {f(a[3])}, sortie déjà à {o['v0']} V : au plus {haut:.2f} V, finit à {fin:.2f} V, bobine {im:.1f} A au plus {'ok' if bon else 'À REVOIR'}")
            else:
                bon = "vmin" not in o or haut < 1.04*c+.05 and (a[1] < 3 or max(fe) > .9*a[1]); ok &= bon
                print(f"entrée {a[0]} V{f' puis {a[1]} V' if a[0] != a[1] else ''}{'' if o['limite'] == 99 else ', limitée à '+str(o['limite'])+' A'}, sortie {c} V {f(a[3])}{' puis '+f(a[5]) if len(a) > 5 else ''}, {'avec' if 'vmin' in o else 'sans'} arrêt : entrée {min(fe):.1f} à {max(fe):.1f} V, sortie {min(fs):.1f} à {max(fs):.1f} V, bobine {im:.1f} A au plus {'ok' if bon else 'À REVOIR'}")
        for (a, o), (_, h, en, _) in e.map(un, RETOURS):
            fin, haut = h[-1][1], max(v for _, v, _ in h); creux = min(v for t, v, _ in h if t > .012); bon = abs(fin/a[2]-1) < .035 and haut < 1.04*a[2]+.05 and en[-1] > .9*a[1]; ok &= bon
            print(f"surcharge retirée : entrée {a[0]} V limitée à {o['limite']} A, sortie {a[2]} V, {a[5]:g} A pendant 18 ms puis {a[3]:g} A : tombe à {creux:.1f} V, repart seule et finit à {fin:.2f} V, au plus {haut:.2f} V {'ok' if bon else 'À REVOIR'}")
        for (v, d, i), vo, haut, bas in e.map(ouverte, [(v, .4, i) for v in (5, 12, 20) for i in (0, .5)]): print(f"sans régulation, entrée {v} V, bras A à {d*100:.0f} %, {i:g} A : sortie {vo:.1f} V, bobine {bas:.1f} à {haut:.1f} A")
    print("tout est bon" if ok else "À REVOIR"); raise SystemExit(not ok)
