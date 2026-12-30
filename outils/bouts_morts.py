"""Retire les pistes et vias de signal qui ne mènent nulle part, restes de l'autorouteur (Python de KiCad) : bouts_morts.py carte.kicad_pcb ; à lancer sur la carte routée, avant installe.sh, qui recompte les liaisons."""
import collections, pcbnew, sys
sys.stdout.reconfigure(encoding="utf-8"); F = sys.argv[1]; b = pcbnew.LoadBoard(F); n = collections.Counter(); otes = []
avec_zone = {z.GetNetname() for z in b.Zones()}; E = pcbnew.FromMM(.01); est_via = lambda t: t.GetClass() == "PCB_VIA"
nets = collections.defaultdict(list); [nets[t.GetNetname()].append(t) for t in b.GetTracks() if t.GetNetname() not in avec_zone]; pads = collections.defaultdict(list); [pads[q.GetNetname()].append(q) for q in b.GetPads()]
for net, l in nets.items():
    if any(not est_via(t) and t.GetWidth() > pcbnew.FromMM(.35) for t in l): continue   # alimentations : pistes larges posées à la main, contacts bord à bord
    def touche(p, c, moi): return any(q.IsOnLayer(c) and q.HitTest(p, E) for q in pads[net]) or any(t is not moi and t.IsOnLayer(c) and t.HitTest(p, moi.GetWidth(c)//2 if est_via(moi) else moi.GetWidth()//2) for t in l)
    while True:
        def mort(t):
            if est_via(t): return sum(touche(t.GetPosition(), c, t) or any(u.GetLayer() == c and (t.HitTest(u.GetStart(), E) or t.HitTest(u.GetEnd(), E)) for u in l if not est_via(u)) for c in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)) < 2
            if any(est_via(v) and v.HitTest(t.GetStart(), E) and v.HitTest(t.GetEnd(), E) for v in l): return True   # tout entier dans un via
            c = t.GetLayer(); pts = [p for p in (t.GetStart(), t.GetEnd()) if touche(p, c, t)]   # points de contact ; une piste peut être rejointe en son milieu
            pts += [p for u in l if u is not t and u.IsOnLayer(c) for p in ((u.GetPosition(),) if est_via(u) else (u.GetStart(), u.GetEnd())) if t.HitTest(p, u.GetWidth(c)//2 if est_via(u) else E)]
            return all((p-pts[0]).EuclideanNorm() < 5*E for p in pts)
        m = next((t for t in l if mort(t)), None)
        if not m: break
        b.Remove(m); otes.append(m); l.remove(m); n[net] += 1
b.Save(F); print("retirés :", dict(n))
