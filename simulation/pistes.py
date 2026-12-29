"""Inductances estimées à partir de la carte routée (Python de KiCad). Boucle = segments droits entre pastilles au-dessus du plan de masse In1, plus boîtiers.
shortcut: formules de ligne au-dessus d'un plan (h = 0,21 mm, empilage JLC04161H-7628) et boîtiers à 1 nH ; un vrai solveur de champ si la mesure s'en écarte."""
import pcbnew, math, sys
sys.stdout.reconfigure(encoding="utf-8"); b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else "../kicad/carte_analogique.kicad_pcb"); m = pcbnew.ToMM; H = .21
def p(r, n): q = next(q for q in b.FindFootprintByReference(r).Pads() if q.GetNumber() == n).GetPosition(); return m(q.x), m(q.y)
plage = lambda l, w: .4*math.pi*H/w*l                                   # nH, plage large
piste = lambda l, w: .2*math.log(5.98*H/(.8*w+.035)+1)*l                 # nH, piste étroite
def boucle(nom, pts, w): l = sum(math.dist(p(*a), p(*c)) for a, c in pts); print(f"{nom} : {l:.0f} mm, largeur utile {w} mm, cuivre {plage(l, w):.1f} nH"); return plage(l, w)
# broches : AO340x 1=G 2=S 3=D ; C 1=+ 2=GND
A = boucle("boucle A (C350, Q301, Q302)", [(("C350", "1"), ("Q301", "2")), (("Q301", "3"), ("Q302", "3")), (("R350", "2"), ("C350", "2"))], 1.5)+2.5
B = boucle("boucle B (C360, Q303, Q304)", [(("C360", "1"), ("Q303", "2")), (("Q303", "3"), ("Q304", "3")), (("R350", "2"), ("C360", "2"))], 1.5)+2.5
SH = boucle("shunt", [(("Q302", "2"), ("R350", "1"))], 1.5)+1.0; G = {}
for t in b.GetTracks():
    n = t.GetNetname().rsplit("/", 1)[-1]
    if n in ("BB1_GHA", "BB1_GLA", "BB1_GHB", "BB1_GLB") and t.GetClass() != "PCB_VIA": G[n] = G.get(n, 0)+piste(m(t.GetLength()), m(t.GetWidth()))
print("grilles (nH, toute la piste) :", {k: round(v, 1) for k, v in G.items()}); print(f"LPA={A:.1f} LPB={B:.1f} LSH={SH:.1f} LG={max(G.values()):.1f}")
