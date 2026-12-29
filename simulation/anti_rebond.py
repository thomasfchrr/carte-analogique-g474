"""Anti-rebond des boutons et de l'encodeur : filtre RC de la carte puis entrée du G474 (hystérésis), avec les rebonds des fiches (bouton 5 ms, encodeur EC11 3 ms).
Vérifie qu'un appui ne donne qu'un seul front, et que l'encodeur suit encore une rotation rapide. Écrit donnees/anti_rebond.csv."""
import csv, math, os, random, sys
sys.stdout.reconfigure(encoding="utf-8"); ICI = os.path.dirname(os.path.abspath(__file__)); VCC, VIL, VIH, DT = 3.3, .3*3.3, .7*3.3, 2e-6   # DS12288 : 0,3 et 0,7 VDD
def contact(t, dur, rebond, graine):   # contact fermé entre 0 et dur, avec des rebonds de 20 à 400 us au début et à la fin
    r = random.Random(graine); e = []; x = 0.; etat = 1
    for t0 in (0, dur):
        x = t0; etat = t0 == 0; e.append((x, etat))
        while x < t0+rebond: x += r.uniform(20e-6, 400e-6); etat = not etat; e.append((x, etat))
        e.append((t0+rebond, t0 == 0))
    return e
def fronts(r_haut, r_serie, c, ev, fin):
    v = VCC; n = 0; niv = 1; i = 0; ferme = False; tr = []; t = -1e-3
    while t < fin:
        while i < len(ev) and ev[i][0] <= t: ferme = ev[i][1]; i += 1
        g = 1/r_haut+(1/r_serie if ferme else 0); cible = VCC/r_haut/g; v = v+(cible-v)*(1-math.exp(-DT*g/c)) if c else cible
        if niv and v < VIL or not niv and v > VIH: niv = 1-niv; n += 1
        tr.append((t, 0 if ferme else VCC, v, niv)); t += DT
    return n, tr
def position(c, vitesse, graine):   # 20 crans par seconde ou plus : quatre fronts par cran, chacun avec ses rebonds ; le compteur du TIM4 additionne les pas
    T = 1/vitesse; evA, evB = [], []; r = random.Random(graine); reb = min(2e-3, T/4*.8)
    for k in range(10):
        for ev, d in ((evA, 0), (evB, T/4)):
            for t0, ferme in ((k*T+d, True), (k*T+d+T/2, False)):
                x = t0; e = ferme; ev.append((x, e))
                while True:
                    x += r.uniform(20e-6, 400e-6); e = not e
                    if x > t0+reb: break
                    ev.append((x, e))
                ev.append((t0+reb, ferme))
    fin = 10*T+5e-3; A = fronts(10e3, .1, c, evA, fin)[1]; B = fronts(10e3, .1, c, evB, fin)[1]; q = {(1, 1): 0, (0, 1): 1, (0, 0): 2, (1, 0): 3}; n = 0; av = 0; ratees = 0
    for a, b in zip(A, B):
        x = q[a[3], b[3]]; d = (x-av) % 4
        if d == 2: ratees += 1
        n += {0: 0, 1: 1, 2: 0, 3: -1}[d]; av = x
    return n/4, ratees
if __name__ == "__main__":
    os.makedirs(ICI+"/donnees", exist_ok=True); L = []
    for nom, rh, c, reb, dur in (("USER, 40 k interne et 100 nF", 40e3, 100e-9, 5e-3, 60e-3), ("USER, sans condensateur", 40e3, 0, 5e-3, 60e-3), ("Poussoir encodeur, 10 k et 100 nF", 10e3, 100e-9, 5e-3, 60e-3), ("Poussoir encodeur, 10 k et 10 nF", 10e3, 10e-9, 5e-3, 60e-3)):
        N = [fronts(rh, .1, c, contact(0, dur, reb, g), dur+reb+20e-3)[0] for g in range(20)]; L.append((nom, min(N), max(N))); print(f"{nom:36} fronts vus par appui : {min(N)} à {max(N)} (2 attendus)")
    for v in (10, 50, 100):
        P = [position(10e-9, v, g) for g in range(5)]; print(f"encodeur, {v} crans/s : position après 10 crans {min(p for p, _ in P):g} à {max(p for p, _ in P):g}, transitions doubles {max(r for _, r in P)}")
    csv.writer(open(ICI+"/donnees/anti_rebond.csv", "w", newline="", encoding="utf-8")).writerows([("montage", "fronts_min", "fronts_max")]+L)
    assert L[0][2] == 2 and L[2][2] == 2, "un appui doit donner exactement deux fronts"
