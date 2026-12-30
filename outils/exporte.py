"""Géométrie de la carte pour replace.py (Python de KiCad) : exporte.py carte.kicad_pcb sortie.json"""
import pcbnew as P, json, math, sys
b = P.LoadBoard(sys.argv[1]); m = P.ToMM; D = {}; court = lambda n: n.split("/")[-1]
R = lambda o: [m(o.GetLeft())-98.5, m(o.GetTop())-73, m(o.GetRight())-98.5, m(o.GetBottom())-73]
for f in b.GetFootprints():
    p = f.GetPosition(); x, y = m(p.x)-98.5, m(p.y)-73; a = round(f.GetOrientationDegrees()) % 360; c = f.GetCourtyard(P.F_CrtYd); t = math.radians(-a)
    def rr(o):
        k = R(o); q = [((u-x)*math.cos(t)+(v-y)*math.sin(t), -(u-x)*math.sin(t)+(v-y)*math.cos(t)) for u, v in ((k[0], k[1]), (k[2], k[3]))]; return [min(q[0][0], q[1][0]), min(q[0][1], q[1][1]), max(q[0][0], q[1][0]), max(q[0][1], q[1][1])]
    D[f.GetReference()] = dict(x=x, y=y, a=a, val=f.GetValue(), sheet=f.GetSheetname(), fp=str(f.GetFPID().GetUniStringLibItemName()), c=[g(v) for g, v in zip((min, min, max, max), zip(*([rr(c.BBox() if c.OutlineCount() else f.GetBoundingBox(False))]+[[q[0]-.1, q[1]-.1, q[2]+.1, q[3]+.1] for q in (rr(k.GetBoundingBox()) for k in f.Pads())])))], pads=[[q.GetNumber(), "" if "unconnected" in q.GetNetname() else court(q.GetNetname())]+[round(v, 3) for v in rr(q.GetBoundingBox())] for q in f.Pads()])
T = [[court(t.GetNetname()), t.GetClass(), b.GetLayerName(t.GetLayer()), .5 if t.GetClass() == "PCB_VIA" else m(t.GetWidth())]+[round(v, 3) for v in (m(t.GetStart().x)-98.5, m(t.GetStart().y)-73, m(t.GetEnd().x)-98.5, m(t.GetEnd().y)-73)] for t in b.GetTracks()]
Z = []
for z in b.Zones():
    if not z.GetIsRuleArea() and z.IsOnLayer(P.F_Cu) and court(z.GetNetname()) != "GND": o = z.Outline().Outline(0); Z.append([court(z.GetNetname()), [[m(o.CPoint(i).x)-98.5, m(o.CPoint(i).y)-73] for i in range(o.PointCount())]])
json.dump(dict(parts=D, tracks=T, zones=Z), open(sys.argv[2], "w"))
