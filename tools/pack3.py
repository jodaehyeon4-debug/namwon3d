import json,numpy as np,struct,gzip,collections,re
def gz(n,b): c=gzip.compress(b,9); open("out/"+n,"wb").write(c); return len(c)
B=[json.loads(l) for l in open("raw/bld.json")]
def cell(b): i=b["i"]; return (int((i["x"]+21000)//1000),int((i["z"]+30000)//1000))
B.sort(key=lambda b:(cell(b)[1],cell(b)[0],b["k"]))
h={k:[] for k in "xyncfhyt"}; P=[]; info=collections.defaultdict(dict); ad=[""];ai={"":0}; yrs=collections.Counter(); cells=[]; big=0
for idx,b in enumerate(B):
    i=b["i"]; r=max(b["r"],key=len); c=np.round(np.array(r)*10).astype(np.int64)
    if len(c)>250: c=c[::2]; big+=1
    ce=cell(b)
    if not cells or cells[-1][:2]!=[*ce]: cells.append([*ce,idx,0])
    cells[-1][3]+=1
    y=re.match(r"\d{4}",str(i["y"] or "")); y=int(y[0]) if y else 0; y=y if 1880<=y<=2026 else 0
    h["x"].append(c[0,0]);h["y"].append(c[0,1]);h["n"].append(len(c));h["c"].append(i["c"]);h["f"].append(min(int(i["f"] or 1),60));h["h"].append(int(round(float(i["h"] or 3)*10)));h["y"]; h["t"].append(y-1850 if y else 0)
    P.append(np.diff(c,axis=0).astype(np.int16))
    # compact info: name, detail, evidence, shops, dong, heightsource
    e=[i["n"],i["d"],i["ev"][0][1] if i["ev"] else "",[[s[0],s[1],s[2]] for s in i["st"][:12]],i["lg"],i["hs"],int(bool(i["fe"])),i["a"]]
    info[(ce[0]//4,ce[1]//4)][idx]=e
H=h; n=len(B); b=struct.pack("<II",n,sum(len(p) for p in P))+np.array(H["x"],"<i4").tobytes()+np.array(H["y"],"<i4").tobytes()+np.array(H["h"],"<u2").tobytes()+b"".join(np.array(H[k],"u1").tobytes() for k in "ncft")
b+=b"\0"*(-len(b)%2)+np.concatenate(P).astype("<i2").tobytes()
print("bld",n,len(b),gz("bld.bin",b),"big",big)
tot=0
import os; os.makedirs("out/info",exist_ok=True)
for (a,c),v in info.items(): tot+=gz(f"info/{a}_{c}.bin",json.dumps(v,ensure_ascii=False,separators=(",",":")).encode())
json.dump(cells,open("out/cells.json","w"),separators=(",",":")); print("info files",len(info),tot,"cells",len(cells))
print(collections.Counter(H["f"]).most_common(12)); t=np.array(H["t"]); print("year known",(t>0).mean(),np.percentile(t[t>0]+1850,[1,10,50,90]))
