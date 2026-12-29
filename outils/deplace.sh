#!/bin/bash
# Re-route un net en lui interdisant un rectangle de la face avant (mm, repère de la carte) : deplace.sh NET x0 y0 x1 y1. Travaille sur D:/carte_route/krt/r.kicad_pcb, garde l'original en r_avant.
cd /d/carte_route/krt; cp r.kicad_pcb r_avant.kicad_pcb; rm -f r_neuf.kicad_pcb; for x in pro dru; do cp carte_analogique.kicad_$x r_tmp.kicad_$x; cp carte_analogique.kicad_$x r_neuf.kicad_$x; done
"/c/Program Files/KiCad/10.0/bin/python.exe" -X utf8 - "$@" <<'PY' 2>&1 | grep -v duplicate
import pcbnew, sys
b = pcbnew.LoadBoard("r.kicad_pcb"); n = sys.argv[1]; x0, y0, x1, y1 = map(float, sys.argv[2:6]); t = [q for q in b.GetTracks() if q.GetNetname() == n]
assert t, "net inconnu"; [b.Delete(q) for q in t]
z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False); z.SetLayer(pcbnew.F_Cu); z.SetZoneName("TEMPORAIRE"); o = z.Outline(); o.NewOutline()
for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): o.Append(pcbnew.FromMM(x+98.5), pcbnew.FromMM(y+73))
b.Add(z)
b.Save("r_tmp.kicad_pcb"); print(len(t), "segments retirés")
PY
PYTHONUTF8=1 timeout 100 D:/Tools/mcp/venv-krt/Scripts/python.exe D:/Tools/mcp/KiCadRoutingTools/py_router/route.py r_tmp.kicad_pcb r_neuf.kicad_pcb --nets "$1"  --escalation board --clearance 0.15 --track-width 0.15 --via-size 0.5 --via-drill 0.3 --grid-step 0.05 --layers F.Cu In1.Cu In2.Cu B.Cu --layer-costs 1.0 -1.0 2.5 1.0 > deplace.log 2>&1; grep -oE '"(routed_single|failed_single|open_single)": \[[^]]*\]' deplace.log
"/c/Program Files/KiCad/10.0/bin/python.exe" -X utf8 -c "
import pcbnew; b=pcbnew.LoadBoard('r_neuf.kicad_pcb'); [b.Delete(z) for z in list(b.Zones()) if z.GetZoneName()=='TEMPORAIRE']; b.Save('r_neuf.kicad_pcb')" 2>/dev/null
