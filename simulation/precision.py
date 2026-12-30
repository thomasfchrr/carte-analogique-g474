"""Précision des mesures de la carte : tirage au sort de 20 000 cartes dans les tolérances des fiches, avant et après étalonnage (Python système : numpy).
Sources : résistances 0603WAF 1 %, 100 ppm/°C ; VREFBUF 2,896 à 2,904 V ; ADC 7 LSB d'erreur totale ; ampli interne 1,5 mV à 25 °C et 10 µV/°C ; BAT54S 2 µA de fuite au plus."""
import sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); h = np.random.default_rng(1); N = 20000; LSB = 2.9/4096
u = lambda a: h.uniform(-a, a, N)
def carte():   # une carte par tirage, puis sa dérive quand elle chauffe de 30 °C
    d = dict(vref=u(.004)/2.9, dvref=u(50e-6*30), off=u(1.5e-3), doff=u(10e-6*30), fuite=u(1e-6), dfuite=u(2e-6))   # fuite : les deux diodes se compensent en partie ; estimée à chaud
    return d | {r: u(.01) for r in ("rh", "rb", "r1", "r2", "sh")} | {"d"+r: u(100e-6*30) for r in ("rh", "rb", "r1", "r2", "sh")}
def tension(v, d, chaud):   # diviseur 68k / 10k
    k = lambda r: 1+d[r]+d["d"+r]*chaud
    return v*7.8*10*k("rb")/(68*k("rh")+10*k("rb"))/(1+d["vref"]+d["dvref"]*chaud)
def courant(i, d, chaud):   # shunt de 10 mΩ, gain 20, zéro à 1,49 V
    k = lambda r: 1+d[r]+d["d"+r]*chaud
    return (i*k("sh")*k("r2")/k("r1")+(d["off"]+d["doff"]*chaud)*21/.2)/(1+d["vref"]+d["dvref"]*chaud)
def entree(v, d, chaud): return (v+10e3*(d["fuite"]+d["dfuite"]*chaud))/(1+d["vref"]+d["dvref"]*chaud)   # entrée AIN : 10 kΩ en série
p95 = lambda e: np.percentile(abs(e), 95)
print("| Mesure | Valeur | Sans réglage | Après étalonnage |\n|---|---|---|---|"); R = {}
for nom, f, points, ref, bruit, unite, zero in (("Tension d'entrée ou de sortie", tension, (3.3, 5, 12, 20), (4, 18), 7*LSB*7.8, "V", False), ("Courant de bobine", courant, (.1, .5, 1, 2), (0, 1), 7*LSB/.2, "A", True), ("Entrée AIN", entree, (.1, 1, 2.8), (.2, 2.6), 7*LSB, "V", False)):
    d = carte()
    for v in points:
        brut = f(v, d, 1)+u(bruit)-v-(f(0, d, 0) if zero else 0)   # le zéro du courant est relevé à chaque démarrage
        a, b = (f(x, d, 0) for x in ref); cal = ref[0]+(f(v, d, 1)-a)*(ref[1]-ref[0])/(b-a)+u(bruit/2)-v   # deux points à froid, puis la carte chauffe
        R[nom, v] = p95(brut), p95(cal); t = lambda e: (f"{e*1e3:.0f} m{unite}, soit {e/v*100:.1f} %").replace(".", ",")
        print(f"| {nom} | {v:g} {unite} | ± ".replace(".", ",")+f"{t(p95(brut))} | ± {t(p95(cal))} |")
assert all(c <= b*1.02 for b, c in R.values()), "l'étalonnage devrait toujours aider"
