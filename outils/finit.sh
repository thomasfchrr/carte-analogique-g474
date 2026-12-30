#!/bin/bash
# Après l'autorouteur : finit.sh carte_routee.kicad_pcb. Retire les bouts morts et les pistes doublant un plan, élargit, arrondit, remplit les zones et contrôle. Sortie : <carte>_fini.kicad_pcb
cd "$(dirname "$0")"; P="/c/Program Files/KiCad/10.0/bin/python.exe"; O="${1%.kicad_pcb}_fini.kicad_pcb"; cp "$1" "$O"; for x in pro dru; do cp ../kicad/carte_analogique.kicad_$x "${O%.kicad_pcb}.kicad_$x"; done
"$P" -X utf8 bouts_morts.py "$O" 2>&1 | grep -v duplicate; "$P" -X utf8 nettoie_puissance.py ../kicad/carte_analogique.kicad_pcb "$O" 2>&1 | grep -v duplicate; "$P" -X utf8 bouts_morts.py "$O" 2>&1 | grep -v duplicate
"$P" -X utf8 finition.py "$O" 2>&1 | grep -v duplicate; bash drc.sh "$O" 30
