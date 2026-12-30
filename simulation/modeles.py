"""Modèles SPICE communs à toutes les simulations, calés sur les fiches constructeur (AOS AO3400A/AO3401A, onsemi SS8050/SS8550).
2N3904, 1N4148 et BAT54 : modèles fournis avec LTspice. Lancer ce fichier compare les modèles aux fiches.
shortcut: aucun modèle constructeur trouvé pour les MOSFET et les SS8x50 ; pièces JLCPCB d'autres marques, à +/- la tolérance des fiches."""
import os
MOS = """.model mn vdmos(nchan vto={vton} kp=96 rd=14.5m rs=2m rg=3 cgs=950p cgdmax=580p cgdmin=40p a=0.5 cjo=60p vj=0.6 m=0.4 is=1.5e-12 rb=15m tt=5n)
.model mp vdmos(pchan vto={vtop} kp=27 rd=33m rs=4m rg=7.8 cgs=1000p cgdmax=900p cgdmin=45p a=0.5 cjo=70p vj=0.6 m=0.4 is=1.5e-12 rb=20m tt=6n)
"""
BJT = """.model q3904 npn(is=1e-14 vaf=100 bf=300 ikf=0.4 xtb=1.5 br=4 cjc=4p cje=8p rb=20 rc=0.1 re=0.1 tr=250n tf=350p itf=1 vtf=2 xtf=3)
.model q8050 npn(is=8e-14 bf=175 vaf=60 ikf=0.7 xtb=1.5 rb=2 rc=0.15 re=0.05 cje=60p cjc=22p tf=0.8n tr=30n)
.model q8550 pnp(is={is8550} bf=175 vaf=60 ikf=0.7 xtb=1.5 rb=2 rc=0.15 re=0.05 cje=60p cjc=36p tf=0.7n tr=30n)
"""
if os.environ.get("BJT") == "22": BJT = BJT.split(".model q8050")[0] + """.model q8050 npn(is=1e-14 vaf=100 bf=200 ikf=0.3 xtb=1.5 br=3 cjc=8p cje=25p tr=100n tf=400p itf=1 vtf=2 xtf=3 rb=10 rc=.3 re=.2)
.model q8550 pnp(is={is8550} vaf=120 bf=250 ikf=0.3 xtb=1.5 br=3 cjc=8p cje=30p tr=100n tf=400p itf=1 vtf=2 xtf=3 rb=10 rc=.3 re=.2)
"""   # 2N2222 et 2N2907 de LTspice ; is8550=1e-14
DIODES = """.model bat d(is=0.1u rs=2.2 n=1 cjo=12p m=0.3 eg=0.69 xti=2 bv=30)
.model d4148 d(is=2.52n rs=0.568 n=1.752 cjo=4p m=0.4 tt=20n)
.model ss34 d(is=3e-6 n=1.05 rs=40m cjo=300p)
"""
RDS = float(os.environ.get("RDS", 1))   # 1.3 : résistance d'une puce vers 100 °C, d'après les courbes des fiches
MOS = MOS.replace("rd=14.5m", f"rd={14.5*RDS}m").replace("rd=33m", f"rd={33*RDS}m")
def modeles(vtop=float(os.environ.get("VTP", -0.9)), is8550=1e-14 if os.environ.get("BJT") == "22" else 8.2e-14, vton=float(os.environ.get("VTN", 1.05))): return (MOS+BJT+DIODES).format(vtop=vtop, is8550=is8550, vton=vton)   # VTP -0,5 à -1,3 ; VTN 0,65 à 1,45 : limites des fiches
if __name__ == "__main__":
    import buckboost as b
    def op(net, *q):
        l = ("* t\n"+net+modeles()+".op\n.end").splitlines(); b.ng.ngSpice_Circ((b.C.c_char_p*(len(l)+1))(*[s.encode() for s in l], None)); b.ng.ngSpice_Command(b"run"); r = []
        for e in q: b.log.clear(); b.ng.ngSpice_Command(f"print {e}".encode()); r.append(float([s for s in b.log if "=" in s][-1].split("=")[1]))
        return r
    ok = True
    def note(n, v, f, tol):
        global ok; bon = abs(v/f-1) <= tol; ok &= bon; print(f"{n:34} modèle {v:8.3g}  fiche {f:8.3g}  {'ok' if bon else 'ÉCART'}")
    for m, s, l in (("mn", 1, ((10, 5.7, 18), (4.5, 5, 19), (2.5, 3, 24))), ("mp", -1, ((10, 4, 41), (4.5, 3.5, 47), (2.5, 2.5, 60)))):
        for vg, i, r in l: note(f"{m} Rds(on) à {vg} V (mOhm)", abs(op(f"M1 d g 0 {m}\nVg g 0 {s*vg}\nI1 0 d {s*i}\n", "v(d)")[0])/i*1e3, r, .08)
        note(f"{m} VSD à 1 A (V)", abs(op(f"M1 d 0 0 {m}\nI1 d 0 {s}\n", "v(d)")[0]), .7, .08)
    for i, h in ((.005, 170), (.1, 160), (.8, 80)):
        ib = abs(op(f"Q1 c b 0 q8550\nVc c 0 -1\nIb b 0 {i/h}\n", "i(vc)")[0]); note(f"SS8550 hFE à {i*1e3:.0f} mA", ib/(i/h), h, .3)
    note("SS8550 VBE à 10 mA (V)", abs(op("Q1 c b 0 q8550\nVc c 0 -1\nIb b 0 60u\n", "v(b)")[0]), .66, .03)
    for m, s, i, tot, gd in (("mn", 1, 5.7, 6, 1.8), ("mp", -1, 4, 7, 2.5)):   # charge de grille : courant constant de 1 mA
        l = (f"* q\nM1 d g 0 {m}\nIg 0 g pwl(0 0 1n {s*1e-3})\nRg g 0 1g\nId 0 d {s*i}\nDc {'d v' if s>0 else 'v d'} di\nVd v 0 {s*15}\n.model di d(n=0.05)\n"+modeles()+".tran 5n 12u 0 5n uic\n.end").splitlines()
        b.ng.ngSpice_Circ((b.C.c_char_p*(len(l)+1))(*[x.encode() for x in l], None)); b.ng.ngSpice_Command(b"run"); b.log.clear(); b.ng.ngSpice_Command(f"meas tran tq when v(g)={s*4.5}".encode()); t = [x for x in b.log if "tq" in x and "=" in x]
        note(f"{m} Qg à 4,5 V (nC)", float(t[-1].split("=")[1].split()[0])*1e6 if t else 1e9, tot, .25)
    print("modèles conformes" if ok else "MODÈLES À REVOIR"); raise SystemExit(not ok)
