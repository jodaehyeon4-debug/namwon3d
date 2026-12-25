# montage: m.sh out a b c d
python3 - "$@" <<'P'
import sys
from PIL import Image
f=sys.argv[2:];ims=[Image.open(x) for x in f];w,h=ims[0].size;n=len(f);c=2 if n>1 else 1
a=Image.new('RGB',(w*c,h*((n+c-1)//c)))
for i,m in enumerate(ims):a.paste(m.resize((w,h)),(i%c*w,i//c*h))
a.save(sys.argv[1],quality=88)
P
