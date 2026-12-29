import pcbnew,json,os,collections,sys
ICI=os.path.dirname(os.path.abspath(__file__)); sys.stdout.reconfigure(encoding='utf-8')
FP='C:/Program Files/KiCad/10.0/share/kicad/footprints/'
a=collections.Counter(); seen={}
for p in json.load(open(ICI+'/pieces.json',encoding='utf-8')):
    l,n=p['fp'].split(':'); f=pcbnew.FootprintLoad(ICI+'/../kicad/carte.pretty' if l=='carte' else FP+l+'.pretty',n)
    assert f,p['fp']; c=f.GetCourtyard(pcbnew.F_CrtYd).BBox() if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else None
    b=c or f.GetBoundingBox(False); w,h=(round(pcbnew.ToMM(v),1) for v in (b.GetWidth(),b.GetHeight())); a[p['bloc']]+=w*h; seen[p['fp']]=(w,h,'courtyard' if c else 'SANS',[(q.GetNumber(),round(pcbnew.ToMM(q.GetPosition().x),2),round(pcbnew.ToMM(q.GetPosition().y),2)) for q in f.Pads()][:9])
for k,v in a.items(): print(k,round(v),'mm2')
print(sum(a.values()))
for k,v in seen.items(): print(k,*v)
