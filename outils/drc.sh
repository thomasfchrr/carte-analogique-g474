#!/bin/bash
# DRC résumé par type (zones recalculées, fichier non modifié). drc.sh [fichier] [exemples]
cd "$(dirname "$0")"; F=${1:-../kicad/carte_analogique.kicad_pcb}
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb drc --refill-zones --schematic-parity --severity-all --format json -o drc.json "$F" >/dev/null 2>&1
python -X utf8 - ${2:-4} <<'PY'
import json,collections,sys
d=json.load(open('drc.json',encoding='utf-8')); c=collections.defaultdict(list)
for k in ('violations','unconnected_items','schematic_parity'):
    for v in d.get(k,[]): c[k,v['severity'],v['type']].append(v['description'][:90]+' | '+' ; '.join(f"{i['description'][:60]} @{i['pos']['x']:.1f},{i['pos']['y']:.1f}" for i in v['items'][:2]))
for k,l in sorted(c.items(),key=lambda t:(t[0][1],-len(t[1]))): print(*k,len(l)); [print('    ',x) for x in l[:int(sys.argv[1])]]
PY
