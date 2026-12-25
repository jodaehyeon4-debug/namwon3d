from ftest import *
import skimage.segmentation as sg
def run(x,z,W=380,s2=1e-2,th=.30,amin=14,big=520):
    j=int((z-Z0)/5)-W//2; i=int((x-X0)/5)-W//2; ch,w,(a0,a1,b0,b1)=chans(j,j+W,i,i+W); H=ch.shape[1:]; m=np.ones(H,np.uint8)
    e,a=energy(ch,w,m,s2); e/=w.sum()*.8
    q=np.asarray(wc[a0//2:(a1+1)//2+1,b0//2:(b1+1)//2+1]).repeat(2,0).repeat(2,1)[a0%2:,b0%2:][:H[0],:H[1]]; c=np.asarray(chm[a0:a1,b0:b1]).astype(np.float32)
    mask=((nd.uniform_filter(c,3)<2.5)&(q!=80)).astype(np.uint8); mask[:8]=0;mask[-8:]=0;mask[:,:8]=0;mask[:,-8:]=0
    v=np.clip(nd.gaussian_filter(e,.6)*1023,0,1023).astype(np.uint16); lab=np.zeros(H,np.int32); n=L.shed(v,mask,*H,lab); n2=L.merge(v,lab,*H,n,th*1023,amin,big); return j,i,lab[j-a0:j-a0+W,i-b0:i-b0+W].copy(),n,n2,e[j-a0:j-a0+W,i-b0:i-b0+W]
if __name__=="__main__":
    W=300
    for k,(x,z) in enumerate(((-1200,1000),(-3500,-9500),(-7800,5200))):
        ims=[]
        for th in(.22,.32,.42):
            j,i,lab,n,n2,e=run(x,z,W,th=th); s=np.asarray(Image.fromarray((rgb("early",j,j+W,i,i+W)*255).astype(np.uint8)).resize((W*3,W*3),3)).copy(); l3=lab.repeat(3,0).repeat(3,1); b=sg.find_boundaries(l3,mode='inner'); s[b]=(255,230,60); s[l3==0]=s[l3==0]//2; ims.append(s); print(k,th,n,n2)
        Image.fromarray(np.concatenate(ims[:2],1)).save(f"w{k}.png"); Image.fromarray(ims[2]).save(f"w{k}c.png")
