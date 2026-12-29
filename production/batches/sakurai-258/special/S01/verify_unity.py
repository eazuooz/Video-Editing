from pathlib import Path
import csv
import hashlib

import av
import numpy as np
from PIL import Image
d=Path('D:/YamyamProduction/sakurai-258/quality-20261220/captures/S01-full01')
p=d.parent/'S01-pilot01'
m=d/'decisions.mp4'
assert hashlib.sha256(m.read_bytes()).hexdigest()=='6d8ef23f0602fd9f9fdea7603cb732e64473c96dd5c73c430af37c5ca3b03b70'
with av.open(str(m)) as c:
 v=c.streams.video[0]
 assert (v.width,v.height,v.average_rate,len(c.streams.audio))==(1920,1080,60,0)
 err=[];n=0
 for i,f in enumerate(c.decode(video=0)):
  assert f.pts*f.time_base*60==i
  n+=1
  if (p/f'{i//240:02}_{i%240:03}.png').exists():
    r=np.asarray(Image.open(p/f'{i//240:02}_{i%240:03}.png').convert('RGB'))
    a=f.to_ndarray(format='rgb24')
    err.append(abs(a.astype('int16')-r).mean())
 print('video',n,'refs',len(err),'mae max',max(err),'sha',hashlib.sha256(m.read_bytes()).hexdigest())
 assert n==1200 and len(err)==60 and max(err)<6
with (d/'shots.csv').open() as h:
 r=csv.reader(h);next(r)
 pos={(int(k),int(i),int(l)):(float(a),float(b)) for k,i,l,a,b in r}
 assert len(pos)==2640
 for i in range(240):
    for l in range(2):
        assert np.allclose(pos[0,i,l],[(i-108)*.025,1.8*l],atol=.0001)
        assert np.allclose(pos[1,i,l],[-3.3+i/40,-1.8+l*.8*max(0,i/60-1.5)**2],atol=.0001)
        assert pos[2,i,l][1]==140-i
        x=min(1,max(0,(i-32)/160))
        assert np.allclose(pos[3,i,l],[-3+6*x,2-5*l*x*x],atol=.0001)
    for l,s in enumerate([.45,1.5,4]):
        assert np.allclose(pos[4,i,l],[7-i*s/60,i*s/60],atol=.0001)
 assert pos[2,112,1][0]==0 and pos[2,140,1][0]<0 and pos[2,140,0][0]>0 and pos[2,239,0][0]==.55
 print('all trial checks passed')
