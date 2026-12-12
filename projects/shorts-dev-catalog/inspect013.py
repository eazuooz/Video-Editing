"""Test the position of the emergency color in the actual decoded cockpit samples."""
from pilot013 import *
import numpy as np
def marks(f):
 with Image.open(f) as image:
  a=np.asarray(image.convert('RGB')).astype('int16')
  b=np.asarray(image.resize((375,375),Image.Resampling.LANCZOS)).astype('int16')
 def evaluate(pixels):
  h=pixels.shape[0]
  region=pixels[round(h*.033):round(h*.19),round(h*.36):round(h*.64)]
  mask=(region[:,:,0]>210)&(region[:,:,1]<151)&(region[:,:,2]<130)
  return int(mask.sum())
 return evaluate(a),evaluate(b)
def inspect(receipt):
 report=read(receipt);root=Path(report['capture'])
 assert report['inputs']==inputs() and sha(root/'trace.csv')==report['trace']
 counts=[]
 for j in range(2):
  data=[]
  for f in range(120):
   name=f'D4-{j}-{f:03}.jpg'
   assert sha(root/name)==report['frames'][name]
   data.append(marks(root/name))
  counts.append(dict(variant=j,minFull=min(x[0] for x in data),maxFull=max(x[0] for x in data),min375=min(x[1] for x in data),max375=max(x[1] for x in data)))
 evidence=dict(source=receipt.name,sourceSha=sha(receipt),analysis='Upper center warm-color pixel count, native image and 375px resample, 120 matching frames per view. No inference of legibility or viewer comprehension.',counts=counts,allUpperWarningsSeparated=counts[0]['max375']<counts[1]['min375'] and counts[0]['maxFull']<counts[1]['minFull'],pilotOnly=True,fullFilm=False)
 store(Q/'013'/('analysis-'+root.name+'.json'),evidence)
 print(evidence['counts'],evidence['allUpperWarningsSeparated'])
if __name__=='__main__':
 assert len(sys.argv)==2 and re.fullmatch('[a-f0-9]{16}',sys.argv[1])
 inspect(Q/'013'/('sample-pilot013-'+sys.argv[1]+'.json'))
