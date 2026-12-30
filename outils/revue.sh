#!/bin/bash
# Dossier de revue PDF dans docs/revue (lancer images.sh avant). Demande KiCad, MiKTeX et Python avec PIL.
cd "$(dirname "$0")/.."; T="${REVUE:-$(cygpath -m "$(mktemp -d)")}"; mkdir -p "$T" docs/revue; K="/c/Program Files/KiCad/10.0/bin"; B=kicad/carte_analogique.kicad_pcb
ex() { "$K/kicad-cli.exe" pcb export pdf --mode-single --drill-shape-opt 2 $3 -l "$2,Edge.Cuts" -o "$T/$1.pdf" $B >/dev/null 2>&1 || echo "ERREUR : $1"; }
ex c1 F.Cu & ex c2 In1.Cu & ex c3 In2.Cu & ex c4 B.Cu & ex pads F.Mask,F.Fab & ex pads0 F.Mask & ex seri F.SilkS --black-and-white & "$K/python.exe" -X utf8 outils/revue.py "$T" 2>&1 | grep -E "Error|écrits" & python -X utf8 outils/revue.py "$T" eclate & wait
cd "$T"; for f in revue_complete revue_carte; do (for i in 1 2 3; do pdflatex -disable-installer -interaction=nonstopmode $f.tex >/dev/null 2>&1; done; grep -E "^!|undefined" $f.log | head -5) & done; wait
cd - >/dev/null; cp "$T"/revue_{complete,carte}.pdf docs/revue/; ls -l docs/revue | awk 'NR>1{print $5, $9}'
