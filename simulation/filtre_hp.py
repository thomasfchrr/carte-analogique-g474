"""Filtre haute fréquence du haut-parleur : ferrite C1017 (600 ohms à 100 MHz) puis condensateur + résistance vers la masse.
Compare la tension envoyée dans les fils du haut-parleur, avec et sans filtre. Ferrite : modèle simple R // L, à vérifier sur la carte."""
import sys, os, math, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buckboost as b
F = 100e3
def cas(a):
    n, c, r, lf = a; f = f"fhp_{os.getpid()}.txt"
    filtre = f"Lf sw f1 {lf}\nRf sw f1 600\nRd f1 f 0.3\nCf f f2 {c}\nRa f2 0 {r}\n" if c else "Rd sw f 1m\n"
    net = f"""* filtre
Vcc vcc 0 3.3
Vh lh 0 PULSE(0 3.3 0 3n 3n 5.2u 10u)
Vl ll 0 PULSE(0 3.3 0.2u 3n 3n 4.8u 10u)
Rh lh gh 47
Rl ll gl 47
Mh sw gh vcc mp
Ml sw gl 0 mn
{filtre}Cc f spk 66u ic=1.65
Rc spk hp 0.3
Lhp hp x 50u
Rhp x 0 8
Ihp 0 x 0
{b.modeles()}.options reltol=1e-3 abstol=1e-8 vntol=1e-5 method=gear
.tran 1n 60u 40u 1n uic
.end""".splitlines()
    b.ng.ngSpice_Circ((b.C.c_char_p*(len(net)+1))(*[l.encode() for l in net], None))
    for k in ("run", "linearize v(f) i(Vcc)", f"wrdata {f} v(f) i(Vcc)"): b.ng.ngSpice_Command(k.encode())
    d = [list(map(float, l.split())) for l in open(f)]; os.remove(f); t = [x[0] for x in d]; v = [x[1] for x in d]; i = [x[3] for x in d]; N = len(v)
    def bande(f1, f2):   # valeur efficace des harmoniques entre f1 et f2
        s = 0
        for h in range(round(f1/F), round(f2/F)+1):
            w = 2*math.pi*h*F; re = sum(y*math.cos(w*x) for x, y in zip(t, v))*2/N; im = sum(y*math.sin(w*x) for x, y in zip(t, v))*2/N; s += (re*re+im*im)/2
        return math.sqrt(s)*1e3
    return n, bande(1e6, 5e6), bande(5e6, 20e6), bande(30e6, 60e6), max(v), min(v), -sum(i)/N*1e3
if __name__ == "__main__":
    L = [("sans filtre", 0, 0, 0)]+[(f"C {c}, R {r}, L {lf}", c, r, lf) for lf in ("0.8u", "2u") for c, r in (("10n", .05), ("10n", 10), ("4.7n", 10), ("10n", 22))]
    with cf.ProcessPoolExecutor(4) as e:
        for r in e.map(cas, L): print("%-24s 1-5 MHz %6.1f mV | 5-20 MHz %6.1f mV | 30-60 MHz %6.2f mV | crêtes %.2f / %.2f V | alim %.1f mA" % r, flush=True)
