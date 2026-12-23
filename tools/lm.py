import json,struct,sys,pickle,shapely,math
def glb(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); return j
B=[json.loads(l) for l in open("raw/bld.json")]
meta=json.load(open('/home/user/namwon3d/data/meta.json'))
for l in meta['landmarks']:
    j=glb('/home/user/namwon3d/data/'+l['file']); ns=[]
    for n in j['nodes']:
        if 'mesh' in n:
            a=[j['accessors'][p['attributes']['POSITION']] for p in j['meshes'][n['mesh']]['primitives']]
            mn=[min(q['min'][i] for q in a) for i in range(3)];mx=[max(q['max'][i] for q in a) for i in range(3)]
            ns.append((n.get('name'),[round(v,1) for v in mn],[round(v,1) for v in mx],n.get('translation')))
    print(l['name'],round(l['x'],1),round(l['z'],1),len(ns)); [print('  ',*q) for q in ns[:30]]
def around(x,z,r,mina=0):
    for b in B:
        i=b['i']
        if math.hypot(i['x']-x,i['z']-z)<r and i['a']>=mina:
            p=shapely.Polygon(b['r'][0]).minimum_rotated_rectangle; c=list(p.exterior.coords); e=[(math.dist(c[k],c[k+1]),math.degrees(math.atan2(c[k+1][1]-c[k][1],c[k+1][0]-c[k][0]))) for k in range(2)]
            print('   ',b['k'],i['n'] or '-',i['d'],i['ev'][0][1][:26] if i['ev'] else '',i['x'],i['z'],'a',i['a'],'f',i['f'],'yr',i['y'],[ (round(q[0],1),round(q[1])) for q in e])
print("GH"); around(137,768,150)
polys,_=pickle.load(open("raw/water.pkl","rb"))
for g,c in polys:
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon' and q.distance(shapely.Point(137,-768))<130 and c!='river': print(c,round(q.area),[(round(x),round(-y)) for x,y in q.simplify(1.5).exterior.coords],'holes',[ (round(shapely.Polygon(h).area),[(round(x),round(-y)) for x,y in shapely.Polygon(h).simplify(1.5).exterior.coords]) for h in q.interiors])
