"""Reporte les pistes et vias d'une carte routée sur la carte du projet, quand seuls la sérigraphie ou un détail d'empreinte ont changé depuis (Python de KiCad) : transfere.py routee.kicad_pcb sortie.kicad_pcb"""
import os, pcbnew, sys
sys.stdout.reconfigure(encoding="utf-8"); K = os.path.dirname(os.path.abspath(__file__))+"/../kicad/carte_analogique.kicad_pcb"
b, r = pcbnew.LoadBoard(K), pcbnew.LoadBoard(sys.argv[1]); N = b.GetNetsByName(); lieu = lambda c: {f.GetReference(): (f.GetPosition().x, f.GetPosition().y, f.GetOrientationDegrees()) for f in c.GetFootprints()}
bouge = [k for k, v in lieu(b).items() if lieu(r).get(k) != v]; assert not bouge, "pièces déplacées, il faut rerouter : "+" ".join(bouge)
for t in list(b.GetTracks()): b.Delete(t)
for t in r.GetTracks(): n = t.GetNetname(); assert N.has_key(n), "net disparu : "+n; q = t.Duplicate(); q.SetParent(b); q.SetNet(N[n]); b.Add(q)
b.Save(sys.argv[2]); print("pistes et vias reportés :", len(b.GetTracks()))
