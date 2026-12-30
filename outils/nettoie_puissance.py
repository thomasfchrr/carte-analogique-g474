"""Retire les pistes et vias que l'autorouteur ajoute sur des liaisons déjà faites par un plan de cuivre (Python de KiCad) : nettoie_puissance.py avant.kicad_pcb routee.kicad_pcb. Garde ce qui était posé à la main et tout ce dont une pastille dépend."""
import pcbnew, sys, collections
sys.stdout.reconfigure(encoding="utf-8"); a, b = map(pcbnew.LoadBoard, sys.argv[1:3])
cle = lambda t: (t.GetNetname(), t.GetClass(), t.GetLayer(), *sorted(((t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y))))
main = {cle(t) for t in a.GetTracks()}; nets = {z.GetNetname() for z in b.Zones() if z.GetNetname()}-{"GND"}
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
def ouverts(): b.BuildConnectivity(); return b.GetConnectivity().GetUnconnectedCount(False)
base = ouverts(); n = collections.Counter(); l = [t for t in b.GetTracks() if t.GetNetname() in nets and cle(t) not in main]
for t in sorted(l, key=lambda t: (t.GetClass() == "PCB_VIA", -t.GetLength())):   # les plus longues d'abord : il reste le chemin le plus court
    b.Remove(t)
    if ouverts() > base: b.Add(t)
    else: n[t.GetNetname().rsplit("/", 1)[-1]] += 1
assert ouverts() <= base; b.Save(sys.argv[2]); print("liaisons ouvertes :", base, "| ajoutés par le routeur :", len(l), "| retirés :", dict(n))
