exec(open('/home/user/w/rot/sheet.py').read().split("P2=[]")[0])
K0=[q for q in json.load(open('/tmp/ringsN.json')) if q['c']>.98]; np.save('/home/user/w/rot/ref.npy',np.stack([patch(q['x'],q['z']) for q in K0])); print('ok')
