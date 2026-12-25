import sys; exec(open('/home/user/w/rot/mkrot.py').read().split('if __name__')[0])
for a in sys.argv[1:]:
    p=tuple(map(float,a.split(','))); q=min((q for q in rings if 'g' in q),key=lambda q:hyp((q['x'],q['z']),p)); g=q['g']; print('##',round(q['x'],1),round(q['z'],1),'r',round(q['r'],1),'ids',q['ids'])
    for m in g['arms']: s=m['s']; L=LineString(m['P']); print('  %6.1f° %s id%d e%d k%d f%d hw%.1f len%.0f mate%s end(%.0f,%.0f) nm %s'%(math.degrees(m['a']),m['d'],s['id'],m['e'],s['k'],s['f'],m['hw'],L.length,('id%d'%m['mate']['s']['id']) if 'mate' in m else '-',m['P'][-1][0]-q['x'],m['P'][-1][1]-q['z'],s['nm']))
