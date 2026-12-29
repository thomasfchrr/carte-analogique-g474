#!/bin/bash
# Régénère le schéma puis contrôle électrique (ERC), résumé par type
cd "$(dirname "$0")"; export PYTHONUTF8=1
python schema.py || exit 1
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch erc --severity-all --format json -o erc.json ../kicad/carte_analogique.kicad_sch 2>&1 | tail -2
python - <<'PY'
import json,collections
d=json.load(open('erc.json',encoding='utf-8')); c=collections.defaultdict(list)
for s in d['sheets']:
    for v in s['violations']: c[v['severity'],v['type']].append(s['path']+' '+v['description'][:70]+' | '+' ; '.join(i['description'][:75] for i in v['items'][:2]))
for k,l in c.items(): print(k,len(l)); [print('   ',x) for x in l[:6]]
PY
# la fenêtre KiCad ne relit pas le fichier seule
for a in -Ferme ""; do powershell -NoProfile -ExecutionPolicy Bypass -File ouvre.ps1 sch $a; done
