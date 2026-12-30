"""Marges de stabilité de la régulation du G474 (diagramme de Bode), retard, mesures et changement de mode compris.
On ajoute une petite sinusoïde à une mesure de regulation_g4.py, puis on compare le signal avant (y) et après (x) : gain de boucle = -y/x. C'est la méthode de l'analyseur de réponse en fréquence.
Marge de phase : ce qui reste avant 180° quand le gain vaut 1. Marge de gain : combien de fois le gain peut monter. Viser 45° et 6 dB. Distance : plus petite valeur de |1 + gain| ; 0,5 garantit déjà 29° et 6 dB.
Écrit donnees/stabilite.csv et .txt. Code 1 si cette distance passe sous 0,5 avec les pièces prévues. Mode du convertisseur figé et arrondi de l'ADC retiré pendant la mesure.
shortcut: modèle idéal du pont, à confirmer sur la carte en injectant un signal par le firmware."""
import cmath, concurrent.futures as cf, csv, math, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); D = ICI+"/donnees/"; T = 5e-6
CAS = [(20, 5, 1), (12, 5, 1), (12, 5, .1), (5, 3.3, 1), (12, 12, .8), (12, 18, .8), (18, 20, .7), (5, 12, .4), (5, 20, .3), (3.3, 12, .2)]
FT = [300, 500, 800, 1200, 1800, 2700, 4000, 6000, 9000, 14000, 22000]; FC = [3000, 5000, 7500, 11000, 16000, 23000, 33000, 50000]; COURT = (0, 2, 5, 8)   # cas repris pour chaque variante
VAR = {"prévu": {}, "bobine 23 µH": dict(LB="23"), "bobine -30 %": dict(LB="15.4"), "bobine +20 %": dict(LB="26.4"), "C364 0,5 ohm": dict(ESR="0.5"), "C364 30 mohm": dict(ESR="0.03"), "retard 2 périodes": dict(RETARD="2")}
def gain(vin, vout, io, boucle, f):
    import regulation_g4 as g
    m = max(1, round(max(12*f*T, 2400*T*f))); n = round(m/f/T); f = m/(n*T)   # nombre entier de périodes dans la fenêtre d'analyse
    j = []; amp = .008*vout if boucle == "tension" else .06; g.cas((vin, vin, vout, io, 1e-5), dict(injecte=(boucle, f, amp), journal=j, duree=.006+n*T, gele=.004))
    j = j[-n:]; my, mx = sum(y for _, y, _ in j)/n, sum(x for *_, x in j)/n; e = [cmath.exp(-2j*math.pi*f*t) for t, *_ in j]
    return f, -sum((y-my)*k for (_, y, _), k in zip(j, e))/sum((x-mx)*k for (*_, x), k in zip(j, e))
def marges(p):   # p : [(f, gain complexe)], interpolé. La boucle fermée est stable (regulation_g4.py) : la distance à -1 suffit donc.
    q = []
    for (f1, a), (f2, b) in zip(p, p[1:]):
        r = cmath.log(b/a); q += [(f1*(f2/f1)**(k/40), a*cmath.exp(r*k/40)) for k in range(40)]
    fc = pm = gm = None
    for (f1, a), (_, b) in zip(q, q[1:]):
        if (abs(a) >= 1) != (abs(b) >= 1):
            v = 180-abs(math.degrees(cmath.phase(a)))
            if pm is None or v < pm: fc, pm = f1, v
        if a.real < 0 and b.real < 0 and a.imag*b.imag < 0 and abs(a) < 1: g = -20*math.log10(abs(a)); gm = g if gm is None else min(gm, g)
    return fc, pm, gm, min(abs(1+h) for _, h in q)
def tache(a): return gain(*a)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1:   # un processus par variante : regulation_g4 lit ses réglages à l'import
        P = [(*c, b, f) for c in (CAS if sys.argv[1] == 'tout' else [CAS[k] for k in COURT]) for b, F in (("tension", FT), ("courant", FC)) for f in F]
        with cf.ProcessPoolExecutor(int(os.environ.get("N", 8))) as e: r = list(e.map(tache, P))
        for a, (f, h) in zip(P, r): print(*a, f, h.real, h.imag)
        sys.exit()
    faux = 0
    with open(D+"stabilite.csv", "w", newline="", encoding="utf-8") as g, open(D+"stabilite.txt", "w", encoding="utf-8") as h:
        w = csv.writer(g); w.writerow(["variante", "entree_v", "sortie_v", "courant_a", "boucle", "frequence_hz", "gain_db", "phase_deg"])
        for nom, env in VAR.items():
            s = subprocess.run([sys.executable, "-X", "utf8", __file__, "tout" if nom == "prévu" else "court"], cwd=ICI, capture_output=True, text=True, env=dict(os.environ, BRUIT="0", PASV="1e-5", **env)); assert s.returncode == 0, s.stderr[-800:]
            L = {}; [L.setdefault((*map(float, l.split()[:3]), l.split()[3]), []).append((float(l.split()[5]), complex(*map(float, l.split()[6:])))) for l in s.stdout.splitlines()]
            for (vi, vo, i, b), p in L.items():
                fc, pm, gm, mm = marges(p); [w.writerow([nom, vi, vo, i, b, round(f), f"{20*math.log10(abs(x)):.2f}", f"{math.degrees(cmath.phase(x)):.1f}"]) for f, x in p]
                if nom == "prévu": faux |= mm < .5
                l = f"{nom:18} {vi:>4g} -> {vo:>4g} V, {i:g} A, {b:8}: "+(f"coupure {fc/1e3:.1f} kHz, phase {pm:.0f}°" if fc else "gain jamais à 1")+(f", gain {gm:.1f} dB" if gm is not None else "")+f", distance {mm:.2f}"; print(l, flush=True); print(l, file=h)
    sys.exit(faux)
