#!/bin/bash
# vue.sh sortie.png couches [dpi] [carte]
T=$(mktemp -d); "/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb export pdf --mode-single --drill-shape-opt 1 -l "$2" -o "$(cygpath -m $T/a.pdf)" "${4:-$(dirname "$0")/../kicad/carte_analogique.kicad_pcb}" >/dev/null 2>&1
pdftoppm -r ${3:-300} -x $((97*${3:-300}*10/254)) -y $((72*${3:-300}*10/254)) -W $((103*${3:-300}*10/254)) -H $((76*${3:-300}*10/254)) -png -singlefile $T/a.pdf "${1%.png}"
