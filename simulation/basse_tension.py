"""Buck-boost à basse tension, là où la commande des transistors P est la plus faible. VTP règle leur seuil (modeles.py)."""
import concurrent.futures as cf
from buckboost import cas
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as e:
        for l in e.map(cas, [(3.3, 1.8, .5), (3.3, 5, .3), (4, 3.3, .5), (4, 5, .5)]): print(l, flush=True)
