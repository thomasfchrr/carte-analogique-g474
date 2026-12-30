#!/bin/bash
# Routage complet dans D:/carte_route/krt (plusieurs minutes), sans toucher au projet
cd /d/carte_route/${DOSSIER:-krt}; export PYTHONUTF8=1 PYTHONUNBUFFERED=1
nice -n ${PRIO:-10} D:/Tools/mcp/venv-krt/Scripts/python.exe D:/Tools/mcp/KiCadRoutingTools/py_router/autoroute.py carte_analogique.kicad_pcb r.kicad_pcb --board-rules --keep-placement --net-priority "*OSC*:5" "*F1_D*:5" "*BB1_I[PML]:4" "*BB1_G*:4" "*BB1_SH*:5" "*VREF:3" "*3V3A:3" "*BB1_V*_S:2" "*AIN*:2" "*MIC*:1" "$@" > log.txt 2>&1; echo "code $?" >> log.txt; tail -25 log.txt
