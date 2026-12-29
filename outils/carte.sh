#!/bin/bash
# Placement -> cuivre -> routage -> contrôle. KiCad est refermé puis rouvert.
set -o pipefail; cd "$(dirname "$0")"; PY="/c/Program Files/KiCad/10.0/bin/python.exe"; O="powershell -NoProfile -ExecutionPolicy Bypass -File ouvre.ps1 pcb"
$O -Ferme || exit 1
"$PY" placement.py 2>&1 | grep -v duplicate | cut -c1-700 || exit 1; "$PY" -X faulthandler cuivre.py 2>&1 | grep -v duplicate || { echo "ERREUR cuivre.py"; exit 1; }
[ "$1" = sans ] || pcb route ../kicad --applique --delai 560 2>&1 | cut -c1-230 | tail -${1:-45}
$O
