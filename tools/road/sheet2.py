exec(open('/home/user/w/rot/sheet.py').read().split("P2=[]")[0].replace("cand.json","cand_all.json"))
A={(round(q[0]),round(q[1])) for q in json.load(open('/home/user/w/rot/cand.json'))}; B=[q for q in cand if (round(q[0]),round(q[1])) not in A]
# 주택가 길끼리 만나는 큰 네거리도 더 본다
json.dump(B,open('/home/user/w/rot/cand_b.json','w')); Q=[patch(q[0],q[1]) for q in B]; np.save('/home/user/w/rot/patch_b.npy',np.stack([p if p is not None else np.zeros((48,48,3),np.float32) for p in Q])); print(len(B))
