#!/bin/bash
# Installe la carte routée (D:/carte_route/krt/r.kicad_pcb, ou le fichier donné) dans le projet : gouttes d'eau, zones remplies, bilan, puis rouvre KiCad
cd "$(dirname "$0")"; O="powershell -NoProfile -ExecutionPolicy Bypass -File ouvre.ps1"; P="/c/Program Files/KiCad/10.0/bin/python.exe"; $O pcb -Ferme || exit 1
cp ../kicad/carte_analogique.kicad_pcb /d/carte_route/avant_routage.kicad_pcb
"$P" -X utf8 - "${1:-D:/carte_route/krt/r.kicad_pcb}" <<'PY' 2>&1 | grep -v duplicate
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for t in list(b.GetPads())+[v for v in b.GetTracks() if v.GetClass() == "PCB_VIA"]:
    t.SetTeardropsEnabled(True); t.SetTeardropCurved(True); t.SetTeardropPreferZoneConnections(True); t.SetTeardropAllowSpanTwoTracks(True)
b.Save("../kicad/carte_analogique.kicad_pcb")
PY
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb drc --refill-zones --save-board -o "$(mktemp)" ../kicad/carte_analogique.kicad_pcb | tail -1   # KiCad dessine lui-même les gouttes en remplissant les zones
"$P" -X utf8 bilan_routage.py 2>/dev/null; $O pcb
