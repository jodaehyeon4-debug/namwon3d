s=open("roof.py").read()
a=s.index("            for i in range(it):"); b=s.index("            r=(A@x+(1-cv)*G-y)")
s=s[:a]+'''            for i in range(it):
                full=I.copy(); full.ravel()[u]-=A@x; num=blk(full*gd); g=nd.gaussian_filter(num,.8)/np.maximum(den,1e-4); G=nd.map_coordinates(g,[((u//N)+.5)/4-.5,((u%N)+.5)/4-.5],order=1,mode='nearest')
                rhs=y-(1-cv)*G; pr=np.clip(np.asarray(A.T@y)/np.maximum(area,1e-3),50,6000); x,_=sl.cg(AtA,A.T@rhs+lam*pr,x0=x,maxiter=60,M=M,rtol=1e-4); x=np.clip(x,60,9000)
'''+s[b:]
s=s.replace("R={}; res={};","gd=gw/np.maximum(1-cov,.08); blk=lambda a:a.reshape(N//4,4,N//4,4).mean((1,3)); den=nd.gaussian_filter(blk(gw),.8); R={}; res={};")
open("roof.py","w").write(s)
