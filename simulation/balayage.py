"""Balaye les valeurs de la commande des transistors sur les trois dispersions de seuil (bas, typique, haut). « chaud » : seuil bas de la fiche, moins 0,2 V, soit une puce vers 125 °C.
Usage : python balayage.py "nom:VAR=val,VAR=val" ... ; une ligne par réglage, rendements par cas puis le pire transistor."""
import concurrent.futures as cf, os, re, subprocess, sys
from buckboost import CAS as CAS_
sys.stdout.reconfigure(encoding="utf-8"); ICI = os.path.dirname(os.path.abspath(__file__))
SEUILS = dict(chaud=("-0.3", "0.65"), bas=("-0.5", "0.65"), typ=("-0.9", "1.05"), haut=("-1.3", "1.45")); CAS = os.environ.get("CAS", "2 5 6").split(); S = os.environ.get("S", "bas typ haut").split(); IO = {str(i): c[2] for i, c in enumerate(CAS_)}
def un(a):
    nom, reg, s, c = a; t = subprocess.run([sys.executable, "-X", "utf8", ICI+"/buckboost.py", c], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, VTP=SEUILS[s][0], VTN=SEUILS[s][1], **reg)).stdout
    m = re.search(r"([-\d.]+) A \(.*rendement ([-\d]+) %, haut A ([-\d]+) mW, bas A ([-\d]+), haut B \+ diode ([-\d]+), bas B ([-\d]+).*pic bas A ([-\d.]+)", t)
    return (nom, s, c), (m and (float(m[1]), int(m[2]), max(map(int, m.groups()[2:6])), float(m[7])))
if __name__ == "__main__":
    R = [(a.split(":")[0], dict(x.split("=") for x in a.split(":")[1].split(",") if x)) for a in sys.argv[1:]]
    with cf.ThreadPoolExecutor(int(os.environ.get("N", 7))) as e: r = dict(e.map(un, [(n, d, s, c) for n, d in R for s in S for c in CAS]))
    for n, _ in R: print(f"{n:16}", " | ".join(s+" "+" ".join(f"{r[n, s, c][1]}%/{r[n, s, c][2]}mW" if r[n, s, c] and abs(r[n, s, c][0]/IO[c]-1) < .12 else "hors réglage" for c in CAS) for s in S), flush=True)
