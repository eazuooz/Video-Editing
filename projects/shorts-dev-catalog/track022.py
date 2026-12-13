"""Measure the real pan from the stone furnace body. Do not interpolate or assume a stationary shot."""
from series import *
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve
def match(im,template):
 # Zero-mean normalized correlation over the entire candidate box.
 th,tw=template.shape
 def conv(v,k):return fftconvolve(v,k[::-1,::-1],mode='valid')
 k=np.ones_like(template)
 var=conv(im**2,k)-conv(im,k)**2/k.size
 weight=template-template.mean()
 corr=conv(im,weight)/np.sqrt(np.maximum(var,1e-8)*np.sum(weight**2))
 row,col=np.unravel_index(corr.argmax(),corr.shape)
 return int(col+tw//2),int(row+th//2),round(float(corr[row,col]),6)
def measure():
 root=Q/'022';src=root/'rush022-26cbb7043ca8fcc2.json';a=read(src)
 assert sha(src)=='5231746a9237c6663460cb46566937a397ef1c0c523e0a722852a0593298e4c1'
 dest=root/('drift-'+sha(Path(__file__))[:16]+'.json')
 if dest.exists():
  assert read(dest)['source']==sha(src)
  print(dest,sha(dest));return
 with reserve('pan-022'):
  data={};template=None
  for r in a['frames']:
   if r['shot']!='G3':continue
   f=Path(a['base'])/r['file'];assert sha(f)==r['sha256']
   with Image.open(f)as pic:
    if template is None:template=np.array(pic.crop((778,683,868,795)).convert('L'),dtype=np.float64)
    crop=np.array(pic.crop((606,599,942,875)).convert('L'),dtype=np.float64)
   x,y,confidence=match(crop,template)
   data[str(r['frame'])]=[x+606,y+599,confidence]
  assert len(data)==515 and list(map(int,data))==list(range(3464,3979))
  for k in (17,18):
   v=[data[str(r['frame'])]for r in a['frames']if r['id']==k]
   print(k,len(v),[(min(col),max(col))for col in zip(*v)],v[0],v[-1])
  store(dest,dict(source=sha(src),driver=sha(Path(__file__)),bounds=[778,683,868,795],tracked=data));print(dest,sha(dest))
if __name__=='__main__':measure()
