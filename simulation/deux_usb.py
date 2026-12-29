"""Deux prises USB vers le 5 V sans diode : par prise, un AO3401A commandé par deux SS8550 et deux résistances (10k, 47k)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buckboost as b
ng, log, C = b.ng, b.log, b.C
P = """M{k} v5 g{k} s{k} mp
.model x{k} d
Q{k}1 r{k} r{k} v{k} q8550
Q{k}2 g{k} r{k} v5 {m}
R{k}1 r{k} 0 10k
R{k}2 g{k} 0 47k
"""
def cas(nom, va, vb, i, desaccord=0):   # None = câble débranché ; desaccord : écart de Vbe en mV entre les deux SS8550
    m = "q8550b"; k = 2.718281828**(desaccord/25.85)
    net = "* usb\n"+"".join((f"V{x} e{x} 0 {v}\nRc{x} e{x} v{x} 0.15\n" if v else "")+f"Rf{x} v{x} 0 1meg\n"+P.format(k=x, m=m).replace(f"M{x} v5 g{x} s{x} mp\n.model x{x} d\n", f"M{x} v{x} g{x} v5 mp\n") for x, v in (("a", va), ("b", vb)))
    MB = b.modeles(is8550=8.2e-14*k).splitlines()[4].replace("q8550", "q8550b")
    net += f"Il v5 0 {i}\nRl v5 0 100k\n{b.modeles()}{MB}\n.options gmin=1e-12 itl1=500\n.op\n.end"
    l = net.splitlines(); ng.ngSpice_Circ((C.c_char_p*(len(l)+1))(*[s.encode() for s in l], None)); ng.ngSpice_Command(b"run"); r = {}
    for n in ("v(v5)", "v(va)", "v(vb)")+tuple(f"i(v{x})" for x, v in (("a", va), ("b", vb)) if v):
        log.clear(); ng.ngSpice_Command(f"print {n}".encode()); t = [s for s in log if "=" in s]; assert t, (nom, log[-3:]); r[n] = float(t[-1].split("=")[1])
    print(f"{nom:34} écart {desaccord:+} mV : 5 V = {r['v(v5)']:.2f} V, prise A {r['v(va)']:.2f} V {-r.get('i(va)', 0)*1e3:+.0f} mA, prise B {r['v(vb)']:.2f} V {-r.get('i(vb)', 0)*1e3:+.0f} mA")
    return r
for d in (0, 10, -10):
    r = cas("A seule, 0,5 A", 5, None, .5, d); assert r["v(v5)"] > 4.75 and r["v(vb)"] < .8, "la prise débranchée est alimentée"
    r = cas("A seule, à vide", 5, None, .001, d); assert r["v(vb)"] < .8, "la prise débranchée est alimentée"
    r = cas("A à 5,2 V, B à 4,8 V, 0,5 A", 5.2, 4.8, .5, d); assert r["i(vb)"] < .005, "retour de courant dans B"
    r = cas("A à 5,2 V, B à 4,8 V, à vide", 5.2, 4.8, .001, d); assert r["i(vb)"] < .005, "retour de courant dans B"
    cas("A et B à 5 V, 0,5 A", 5, 5, .5, d)
print("tout est bon")
