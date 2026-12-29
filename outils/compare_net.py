"""Compare deux netlists KiCad (kicadxml) broche par broche, sans tenir compte du chemin des feuilles : python compare_net.py ref.xml neuf.xml"""
import sys, xml.etree.ElementTree as ET
def lit(p):
    r = {}
    for n in ET.parse(p).getroot().iter("net"):
        for q in n.iter("node"): r[q.get("ref"), q.get("pin")] = n.get("name").rsplit("/", 1)[-1] if not n.get("name").startswith("unconnected") else "-"
    return r
a, b = map(lit, sys.argv[1:3]); d = [(k, a.get(k), b.get(k)) for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]
print(len(a), "broches de référence,", len(b), "nouvelles, différences :", len(d)); [print("  ", x) for x in d[:30]]; sys.exit(bool(d))
