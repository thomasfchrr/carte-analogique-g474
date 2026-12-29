"""Ampli classe D fait par le G474 : demi-pont AO3401A (haut) / AO3400A (bas) sous 3,3 V, commandé en direct par deux sorties de timer, filtre ferrite + 10 nF + 10 ohms, condensateurs 3 x 22 uF, haut-parleur 8 ohms."""
import sys, os, re, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buckboost as b
ng = b.ng; log = b.log; C = b.C
def cas(a):
    m, tm = a; fp, fa, T, N = 100e3, 1e3, 10e-6, 8; Vm = 3.3
    # porteuse triangulaire comparée au sinus ; temps mort tm obtenu par deux seuils, comme deux registres du timer
    e = tm/(T/2)/2
    net = f"""* classe D
Vcc vcc 0 3.3
Btri tri 0 V=abs(2*(time/{T}-floor(time/{T}))-1)
Bsin s 0 V=0.5+{m/2}*sin(2*3.14159265*{fa}*time)
Bh lh 0 V=3.3*(1-0.5*(1+tanh((v(s)-{e}-v(tri))*400)))
Bl ll 0 V=3.3*(1-0.5*(1+tanh((v(s)+{e}-v(tri))*400)))
Rh lh gh 47
Rl ll gl 47
Mh sw gh vcc mp
Ml sw gl 0 mn
Lf sw f1 1.5u
Rf sw f1 600
Rd f1 f 0.3
Cf f f2 10n
Ra f2 0 10
Cc f spk 66u ic=1.65
Rc spk hp 0.3
Lhp hp x 50u
Rhp x 0 8
{b.modeles()}.options reltol=3e-3 abstol=1e-8 vntol=1e-4 method=gear itl4=60
.tran 50n {N/fa} {(N-2)/fa} 50n uic
.end""".splitlines()
    ng.ngSpice_Circ((C.c_char_p*(len(net)+1))(*[l.encode() for l in net], None)); ng.ngSpice_Command(b"run")
    r = {}
    ng.ngSpice_Command(b"let ps=v(x)*v(x)/8"); ng.ngSpice_Command(b"let pa=-v(vcc)*i(vcc)")
    for k, e_ in (("phi", "avg ps"), ("alim", "avg pa"), ("ipk", "max i(lhp)")):
        log.clear(); ng.ngSpice_Command(f"meas tran {k} {e_}".encode()); t = [l for l in log if "=" in l and k in l]
        if not t: return f"modulation {m} : échec "+" | ".join(log[-3:])
        r[k] = float(t[-1].split("=")[1].split()[0])
    log.clear(); ng.ngSpice_Command(f"fourier {fa} v(x)".encode()); h = [l.split() for l in log]; h1 = next(float(l[-4]) for l in h if len(l) > 5 and l[-6:][0] == "1"); thd = next(re.search(r"THD: ([\d.e+-]+)", l)[1] for l in log if "THD" in l)
    return f"modulation {m:.0%}, temps mort {tm*1e9:.0f} ns : signal {h1*h1/16*1e3:.0f} mW dans 8 ohms, distorsion {float(thd):.1f} %, alimentation {r['alim']/3.3*1e3:.0f} mA, crête {r['ipk']*1e3:.0f} mA"
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as e:
        for l in e.map(cas, [(.9, 100e-9), (.5, 100e-9), (.1, 100e-9), (.9, 200e-9)]): print(l, flush=True)
