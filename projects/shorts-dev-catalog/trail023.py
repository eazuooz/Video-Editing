"""Check the visibility of the three earlier positions using unmodified Unity side shots."""
from pilot023 import *
PILOT=Q/'023/pilot023-eaba7fcc4d068201.json'
def trail(background,shots):
 # A stationary, unobstructed roadside camera is required. Do not transform the car.
 composite=background.astype(np.float32)
 masks=[]
 for image,weight in zip(shots,[.23,.43,.65,1.0],strict=True):
  changed=np.max(np.abs(image.astype(np.int16)-background),axis=2)>4
  composite[changed]=composite[changed]*(1-weight)+image[changed]*weight
  masks.append(changed)
 return np.rint(composite).astype(np.uint8),masks
def compare():
 assert sha(PILOT)=='43494de07f836856a7ef50475312cccfbbd78d4507d3aa7b3329438aa157fc8d'
 v=read(PILOT);base=Path(v['folder']);cfg=v['inputs']
 assert base.resolve().parent==W.resolve() and cfg==inputs()
 assert sha(base/'trace.csv')==v['trace'] and len(v['frames'])==191
 assert all(sha(base/key)==h for key,h in v['frames'].items())
 seq=records()
 def fetch(i):
  assert seq[i][2]==2 and seq[i][0]==5 and seq[i][-1]==60
  with Image.open(base/f'{i:04}.png')as im:return np.array(im.convert('RGB'))
 bg=fetch(61)
 assert np.max(np.abs(bg.astype(np.int16)-fetch(85)))<=4
 test=[]
 for frames in [[69,71,73,75],[67,69,73,75],[69,73,75,77]]:
  images=list(map(fetch,frames))
  blend,masks=trail(bg,images)
  live=np.zeros_like(masks[0]);visible=[]
  for mask in reversed(masks):
   exposed=mask&~live
   visible.insert(0,int(exposed.sum()))
   live|=mask
  assert all(visible)
  # The barrier must stay put on either side of the instant of passage.
  for mask in masks:
   assert not mask[:525].any() and not mask[712:].any()
   assert np.count_nonzero(mask[560:635])>5000
  test.append(dict(frames=frames,ticks=[seq[i][1] for i in frames],exposed=visible))
 key=sha(Path(__file__))[:16]
 sheet=Image.new('RGB',(750,len(test)*375))
 for i,t in enumerate(test):
  shots=list(map(fetch,t['frames']))
  blend,_=trail(bg,shots)
  for col,frame in enumerate([shots[-1],blend]):
   sheet.paste(Image.fromarray(frame).resize((375,375),Image.Resampling.LANCZOS),(col*375,i*375))
 out=PILOT.with_name('trail-'+key+'.png')
 sheet.save(out)
 report=dict(source=sha(Path(__file__)),pilot=sha(PILOT),background=61,emptyEnd=85,comparisons=test,preview=sha(out),final=False)
 store(out.with_suffix('.json'),report)
 print(out,sha(out.with_suffix('.json')),test)
if __name__=='__main__':
 with reserve('catalog-023-trail-check'):compare()
