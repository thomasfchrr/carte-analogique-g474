#!/bin/bash
# Fichiers à envoyer à JLCPCB, dans fabrication/ ; travaille sur une copie du projet. Refuse une carte avec une erreur de règle ou un écart avec le schéma.
set -e; cd "$(dirname "$0")/.."; C=${COPIE:-/d/carte_route/fab}; J="$(cygpath -m "$C")/drc.json"
rm -rf "$C"; cp -r kicad "$C"; rm -f "$C"/*.lck
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb drc --schematic-parity --format json -o "$J" "$(cygpath -m "$C")/carte_analogique.kicad_pcb" >/dev/null
python -X utf8 - "$J" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); e = [v for v in d["violations"] if v["severity"] == "error"]+d["unconnected_items"]+d["schematic_parity"]
sys.exit(f"refusé : {len(e)} erreurs, dont {e[0]['description']}" if e else 0)
PY
pcb fab "$(cygpath -m "$C")" --force | tail -3
mkdir -p fabrication; cp "$C"/fabrication/carte_analogique-{bom.csv,cpl.csv,gerbers.zip} fabrication/; ls -l fabrication | awk 'NR>1{print $5, $9}'
