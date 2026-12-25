from ftest import *
for n,(x,z) in enumerate(((-1200,1200),(-3500,-9500),(-7800,5200))):
    j=int((z-Z0)/5)-190; i=int((x-X0)/5)-190; W=380
    ch,w,_=chans(j,j+W,i,i+W); m=np.ones(ch.shape[1:],np.uint8)
    R=[]
    for s2 in(3e-3,1e-2,3e-2):
        e,a=energy(ch,w,m,s2); e=e[24:-24,24:-24]; print(n,s2,np.percentile(e,[5,25,50,75,95,99]).round(3)); R.append(np.clip(e/np.percentile(e,97),0,1)**.7)
    s=rgb("summer",j,j+W,i,i+W); im=np.concatenate([np.concatenate([s,rgb("early",j,j+W,i,i+W)],1),np.concatenate([np.repeat(v[...,None],3,2) for v in(R[0],R[2])],1)],0); Image.fromarray((im*255).astype(np.uint8)).resize((W*2*2,W*2*2),0).save(f"t{n}.png")
