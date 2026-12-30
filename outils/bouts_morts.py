"""Retire les bouts de piste sans issue signalés par KiCad (Python de KiCad) : bouts_morts.py carte.kicad_pcb ; à lancer sur la carte routée, avant installe.sh."""
import json, os, pcbnew, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8"); F = sys.argv[1]; J = os.path.join(tempfile.mkdtemp(), "drc.json"); n = 0
for _ in range(10):   # un bout retiré peut en découvrir un autre
    subprocess.run(["C:/Program Files/KiCad/10.0/bin/kicad-cli.exe", "pcb", "drc", "--severity-all", "--format", "json", "-o", J, F], check=True, capture_output=True)
    d = json.load(open(J, encoding="utf-8")); u = {i["uuid"] for v in d["violations"] if v["type"] == "track_dangling" for i in v["items"]}
    if not u: break
    b = pcbnew.LoadBoard(F); T = [t for t in b.GetTracks() if t.m_Uuid.AsString() in u]
    for t in T: print("retiré :", t.GetNetname(), round(t.GetLength()/1e6, 2), "mm"); b.Delete(t); n += 1
    b.Save(F)
assert not d["unconnected_items"], "liaison ouverte"; print("bouts retirés :", n)
