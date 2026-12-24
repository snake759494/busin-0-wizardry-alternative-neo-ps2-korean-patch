import sys;sys.path.insert(0,'tools')
from dig import Dig
import gs,numpy as np
D=Dig();s=D.sub(1188,0);T,I=gs.parse(s)
_,a=gs.decode(s,T,I,0);np.save('work/font.npy',a)
for k in (0,1,2,8,16):print(k,gs.palette(s,I[T[k]['pal']],20)[:16].tolist())
print(np.bincount(a.ravel()))
from PIL import Image
g=a[7*24:9*24,0:10*24]
Image.fromarray((g*17).astype(np.uint8)).resize((1200,240),0).save('work/z.png')
s=D.sub(1189,0);T,I=gs.parse(s);im,b=gs.decode(s,T,I,0);print(np.bincount(b.ravel()),gs.palette(s,I[1],20)[:16].tolist())
Image.fromarray((b*17).astype(np.uint8)).resize((1024,512),0).save('work/z2.png')
