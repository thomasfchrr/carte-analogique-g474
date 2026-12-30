"""Après placement.py : finit la carte sans aucun cuivre (raccord plein des pièces de puissance, contour des 220 µF, mise au milieu de la page)."""
import pcbnew, os
F = os.path.dirname(os.path.abspath(__file__))+"/../kicad/carte_analogique"; pro = open(F+".kicad_pro", encoding="utf-8").read(); mm, MM = pcbnew.FromMM, pcbnew.ToMM
b = pcbnew.LoadBoard(F+".kicad_pcb"); assert not len(b.GetTracks()) and not len(b.Zones()), "carte déjà routée"
assert min(p.GetPosition().x for p in b.GetFootprints()) < mm(20), "carte déjà mise en page"
for f in b.GetFootprints():
    if f.GetReference()[0] in "QH" or f.GetReference()[:2] == "NT" or f.GetReference() == "U1" or f.GetValue() in ("10u/50V", "10m 1%"):
        for p in f.Pads(): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    if f.GetValue() == "220u/35V":   # contour JLC invalide : corps + pastilles
        for g in list(f.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_CrtYd: f.Delete(g)
        x, y = MM(f.GetPosition().x), MM(f.GetPosition().y); s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_POLY); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(mm(.05)); s.SetFilled(False)
        s.SetPolyPoints([pcbnew.VECTOR2I(mm(x+a), mm(y+c)) for a, c in ((-4.3, -4.4), (-1, -4.4), (-1, -6.1), (1, -6.1), (1, -4.4), (4.3, -4.4), (4.3, 4.4), (1, 4.4), (1, 6.1), (-1, 6.1), (-1, 4.4), (-4.3, 4.4))]); f.Add(s)
for o in list(b.GetFootprints())+list(b.GetDrawings()): o.Move(pcbnew.VECTOR2I(mm(98.5), mm(73)))
b.GetDesignSettings().SetCopperLayerCount(4); b.Save(F+".kicad_pcb"); open(F+".kicad_pro", "w", encoding="utf-8").write(pro)
