"""Qualité du plan de masse sous les signaux : part de chaque piste sensible qui a de la masse en face, et taille du plan d'un seul tenant. plan_de_masse.py carte [carte...] (Python de KiCad)"""
import pcbnew, sys
sys.stdout.reconfigure(encoding="utf-8"); m = pcbnew.ToMM
NETS = "USB_G4_D+ USB_G4_D- USB_F1_D+ USB_F1_D- BB1_IP BB1_IM BB1_IL BB1_VIN_S BB1_VOUT_S AIN1 AIN2 VREF DAC1 DAC2 QSPI_CLK MIC_SCK SWCLK BB1_HIA BB1_LIA BB1_HIB BB1_LIB HP_H HP_L I2C_SCL".split()
def juge(p):
    b = pcbnew.LoadBoard(p); n = b.GetCopperLayerCount(); L = {}
    for z in b.Zones():
        if z.GetNetname() == "GND" and not z.GetIsRuleArea():
            for l in z.GetLayerSet().Seq():
                if z.HasFilledPolysForLayer(l): L.setdefault(l, []).append(z.GetFilledPolysList(l))
    ref = {pcbnew.F_Cu: pcbnew.In1_Cu, pcbnew.B_Cu: pcbnew.In2_Cu, pcbnew.In2_Cu: pcbnew.In1_Cu} if n > 2 else {pcbnew.F_Cu: pcbnew.B_Cu, pcbnew.B_Cu: pcbnew.F_Cu}
    plan = pcbnew.In1_Cu if n > 2 else pcbnew.B_Cu; A = sorted((abs(s.Outline(i).Area()) for s in L.get(plan, []) for i in range(s.OutlineCount())), reverse=True)
    print(f"== {n} couches : plan de masse {A[0]/1e12:.0f} mm² d'un seul tenant, {len(A)} morceaux, vias {sum(t.GetClass() == 'PCB_VIA' for t in b.GetTracks())}, pistes sur la couche du plan {sum(m(t.GetLength()) for t in b.GetTracks() if t.GetClass() != 'PCB_VIA' and t.GetLayer() == plan and t.GetNetname() != 'GND'):.0f} mm")
    r = {}
    for t in b.GetTracks():
        k = t.GetNetname().rsplit("/", 1)[-1]
        if k not in NETS or t.GetClass() == "PCB_VIA": continue
        l = t.GetLength(); q = max(1, int(m(l)/.25)); a, c = t.GetStart(), t.GetEnd(); v = r.setdefault(k, [0, 0]); v[0] += m(l); R = ref.get(t.GetLayer())
        if n > 2 and t.GetLayer() == pcbnew.B_Cu: v[1] += m(l); continue   # en 4 couches, B.Cu a pour référence la couche d'alimentation In2, découplée
        for i in range(q):
            pt = pcbnew.VECTOR2I(int(a.x+(c.x-a.x)*(i+.5)/q), int(a.y+(c.y-a.y)*(i+.5)/q)); v[1] += m(l)/q*any(s.Contains(pt) for s in L.get(R, []))
    print("  part de la piste avec un plan en face :", ", ".join(f"{k} {100*r[k][1]/r[k][0]:.0f} % de {r[k][0]:.0f} mm" for k in NETS if k in r)); T = [sum(x) for x in zip(*r.values())]; print(f"  ensemble : {100*T[1]/T[0]:.0f} % de {T[0]:.0f} mm")
for p in sys.argv[1:]: juge(p)
