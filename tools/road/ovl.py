import sys; sys.path.insert(0,'/home/user/w/dg'); exec(open('/home/user/w/rot/mkrot.py').read().split('if __name__')[0])
from bld import poly as BP
KN=['?']*20
for q in rings:
    if 'g' not in q: continue
    A=q['g']['A']; C=q['g']['C']; rows=[]
    for i in T.query_ball_point(C,60):
        try: p=Polygon(BP(i)).buffer(0)
        except Exception: continue
        ov=p.intersection(A).area
        if ov>1.5: rows.append((i,round(ov,1),round(p.area,1),int(BL['c'][i]),int(BL['y'][i])+1900 if BL['y'][i] else 0,round(hyp((p.centroid.x,p.centroid.y),C),1)))
    if rows: print((round(C[0]),round(C[1])),q['n'],rows)
