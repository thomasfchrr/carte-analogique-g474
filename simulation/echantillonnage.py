"""Diaphonie entre voies d'un même ADC : le condensateur d'échantillonnage (5 pF, fiche G474 table 66) garde la tension de la voie précédente et la partage avec les 220 pF de la voie suivante.
Convertisseur en marche : IN7 (tension de sortie, 8,7 kohms) est lue toutes les 5 us sur l'ADC2, IN4 (AIN2, 10 kohms) peut s'intercaler. Horloge de l'ADC : 42,5 MHz."""
import math, sys
CS, F = 5e-12, 42.5e6; TC = 12.5/F
class Voie:
    def __init__(s, v, r, c): s.v, s.r, s.c, s.n, s.t = v, r, c, v, 0.
    def repos(s, t): s.n = s.v+(s.n-s.v)*math.exp(-(t-s.t)/(s.r*s.c)); s.t = t   # le circuit extérieur recharge les 220 pF
class Adc:
    def __init__(s, v=0.): s.sh = v
    def lit(s, x, t, cycles):   # rend la valeur lue et l'instant de fin
        x.repos(t); x.n = (x.n*x.c+s.sh*CS)/(x.c+CS); d = cycles/F; x.n = x.v+(x.n-x.v)*math.exp(-d/(x.r*(x.c+CS))); x.t = t+d; s.sh = x.n; return x.n, t+d+TC
def sortie(vs, ain, regle, c7=220e-12, tous=1, n=40):   # erreurs de lecture de la sortie (V, ramenées au bornier) à chaque période ; AIN2 lue une période sur « tous »
    a = Adc(vs/7.8); s = Voie(vs/7.8, 8.72e3, c7); e = Voie(ain, 10e3, 220e-12); L = []
    for k in range(n):
        v, t = a.lit(s, k*5e-6, 12.5); L.append((v-s.v)*7.8)
        if k % tous == 0:
            _, t = a.lit(e, t, 2.5 if regle == "aucune" else 92.5)
            if regle == "relecture": a.lit(s, t, 2.5)   # rend tout de suite au condensateur interne la tension de sortie
    return L[1:]
def entree(v, cycles, marche):   # erreur sur AIN1 ; convertisseur en marche : IN3 (ampli interne, 1,49 V, basse impédance) passe deux fois avant chaque lecture
    a = Adc(1.49); e = Voie(v, 10e3, 220e-12); i = Voie(1.49, 1, 1e-9); t = 0
    for k in range(60):
        if marche: t = k*5e-6; a.lit(i, t, 12.5); _, t = a.lit(i, t+.59e-6, 12.5)
        x, t = a.lit(e, t, cycles)
    return x-v
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); p = lambda x: max(map(abs, x))
    for vs in (1.8, 5, 12, 20):
        for ain in (0, 2.9):
            n = p(sortie(vs, ain, "aucune")); r = sortie(vs, ain, "relecture", tous=200); q = p(sortie(vs, ain, "relecture")); print(f"sortie {vs:>4} V, AIN2 à {ain} V : lue à chaque période {n*1e3:4.0f} mV d'erreur ({n/vs*100:4.1f} %), avec relecture {q*1e3:4.0f} mV ({q/vs*100:.1f} %) ; lecture isolée puis relecture : 1re période {abs(r[0])*1e3:3.0f} mV, 2e {abs(r[1])*1e3:4.1f} mV, 3e {abs(r[2])*1e3:4.2f} mV")
    for c in (2.5, 12.5, 47.5, 92.5, 247.5, 640.5): print(f"AIN à 2,9 V, échantillonnage {c:>5} cycles ({c/F*1e6:5.2f} us) : erreur {entree(2.9, c, True)*1e3:6.1f} mV convertisseur en marche{'' if (c+12.5)/F < 3.6e-6 else ' (trop long : interrompue à chaque période)'}, {entree(2.9, c, False)*1e3:5.2f} mV à l'arrêt")
    assert p(sortie(5, 2.9, "aucune")) > .2 and abs(sortie(5, 2.9, "relecture", tous=200)[2]) < .01
