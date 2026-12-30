"""Pistes d'alimentation plus fines que prévu (Python de KiCad). Usage : goulots.py carte.kicad_pcb ; code 1 s'il en reste.
shortcut: regarde les pistes, pas les zones remplies ; le courant dans les zones est vu par thermique.py."""
import pcbnew, sys
sys.stdout.reconfigure(encoding="utf-8")
MINI = {"+5V": .38, "VBUS_USR": .38, "VBUS_DBG": .38, "SPK": .3, "HP_SW": .3, "HP_F": .3}   # mm, pour 0,5 A au plus dans le cuivre de 35 µm
b = pcbnew.LoadBoard(sys.argv[1]); m = lambda v: v/1e6; pire = {}
for t in b.GetTracks():
    n = t.GetNetname().rsplit("/", 1)[-1]
    if t.GetClass() == "PCB_VIA" or n not in MINI or m(t.GetWidth()) >= MINI[n] or m(t.GetLength()) < .05: continue
    pire.setdefault(n, []).append((round(m(t.GetWidth()), 2), round(m(t.GetLength()), 2), t.GetLayerName(), tuple(round(m(v)-d, 2) for v, d in ((t.GetStart().x, 98.5), (t.GetStart().y, 73), (t.GetEnd().x, 98.5), (t.GetEnd().y, 73)))))
for n, l in pire.items(): print(n, "trop fine :", *sorted(l), sep="\n  ")
print("goulots :", sum(map(len, pire.values()))); sys.exit(bool(pire))
