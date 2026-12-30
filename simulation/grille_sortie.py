"""Sortie court-circuitée alors que le pont travaille : la source de Q303 tombe avec la sortie, sa grille suit-elle ? La fiche de l'AO3401A permet 12 V entre les deux.
Usage : grille_sortie.py, avec le Python de KiCad. Code de sortie 1 si la carte (diode d4148) dépasse 10 V sur la grille ou 1 A dans la diode (1N4148WS : 2 A pendant 1 us)."""
import concurrent.futures as cf, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buckboost as b
ETAGE = b.ETAGE
NOMS = dict(d4148="1N4148WS", bat="BAT54WS", rien="sans diode"); T = 5e-6
CAS = [(12, 20, 1, .47), (20, 12, .62, 1), (5, 20, 1, .13), (20, 20, .57, .5)]
def un(a):
    d, (vin, vout, da, db), chute, phase = a; b.DG = "bat" if d == "rien" else d; b.ETAGE = ETAGE.replace("D{k}6 g{k} {s} {DG}\n", "") if d == "rien" else ETAGE   # réglés à chaque appel : le processus sert à plusieurs diodes
    t0 = (60+phase)*T; sonde = "" if d == "rien" else "\n.save all @db6[id]"
    vo = f"PWL(0 {vout} {t0} {vout} {t0+chute} 0.05)\nBvg vgq 0 V=V(gb)-V(sb){sonde}"
    m = [("gmax", f"max v(vgq) from={50*T} to={t0+chute+4*T}"), ("gmin", f"min v(vgq) from={50*T} to={t0+chute+4*T}"), ("fin", f"max v(sb) from={t0+chute+2*T} to={t0+chute+4*T}")]+([] if d == "rien" else [("idio", f"max @db6[id] from={50*T} to={t0+chute+4*T}")])
    r = b.simule(vin, vo, da, db, .5, n=70, m=25, mesures=m); return d, a[1][:2], chute, phase, r["gmax"], r["gmin"], r.get("idio", 0), r["fin"]
if __name__ == "__main__":
    A = [(d, c, t, p) for d in NOMS for c in CAS for t in (1e-6, 5e-6, 50e-6) for p in (.1, .8)]; pire = {}
    with cf.ProcessPoolExecutor(int(os.environ.get("N", 7))) as e:
        for d, c, t, p, gx, gn, i, fin in e.map(un, A):
            print(f"{NOMS[d]:10} {c[0]:>2} -> {c[1]:>2} V, sortie à zéro en {t*1e6:>2.0f} us, phase {p} : grille {gn:5.1f} à {gx:5.1f} V, diode {i*1e3:4.0f} mA ; après la chute, source à {fin:.1f} V au plus", flush=True); x = pire.setdefault(d, [0, 0, 0]); pire[d] = [max(x[0], gx), min(x[1], gn), max(x[2], i)]
    for d, x in pire.items(): print(f"{NOMS[d]:10} au pire : grille {x[1]:.1f} à {x[0]:.1f} V pour 12 V permis, diode {x[2]:.2f} A")
    sys.exit(pire["d4148"][0] > 10 or pire["d4148"][1] < -12 or pire["d4148"][2] > 1)
