exec(open('/home/user/w/rot/sheet.py').read().split("P2=[]")[0])
from rd import roads
R=roads(); S0=S
for k in [k for k in N if k[3:]>='20210601']:
    for b in("B04","B03","B02","SCL"):
        if (k,b) not in D: D[k,b]=np.load(f"s2/{k}_{b}.npy",mmap_mode='r')
o=Image.new('RGB',(4*483,483)); d0=ImageDraw.Draw(o)
for nn,(x,z,since) in enumerate([(-108,-479,'20220101'),(-4480,3092,'20210101'),(-5388,8366,'20250301'),(-312,7453,'20210101')]):
    S=[k for k in N if k[3:]>=since]
    for k in S:
        for b in("B04","B03","B02","SCL"):
            if (k,b) not in D: D[k,b]=np.load(f"s2/{k}_{b}.npy",mmap_mode='r')
    p=patch(x,z,50); lo,hi=np.percentile(p,2),np.percentile(p,98.5); im=Image.fromarray((np.clip((p-lo)/(hi-lo),0,1)**(1/1.5)*255).astype(np.uint8)).resize((480,480),Image.BICUBIC); d=ImageDraw.Draw(im)
    for m in range(-50,51,10): d.line([(240+m*4.8,0),(240+m*4.8,480)],fill=(0,0,0) if m else (255,0,0)); d.line([(0,240+m*4.8),(480,240+m*4.8)],fill=(0,0,0) if m else (255,0,0))
    for r in R:
        if r['k']>6: continue
        q=r['P']
        if abs(q[:,0]-x).min()>60 or abs(q[:,1]-z).min()>60: continue
        d.line([(240+(a[0]-x)*4.8,240+(a[1]-z)*4.8) for a in q],fill=(255,255,0),width=2)
    o.paste(im,(nn*483,0)); print(x,z,len(S))
o.save('/tmp/big.png')
