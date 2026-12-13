"""Inspect the two discards and five selected cards, the cards kept across the redraw and the two rewards."""
from window026 import *
from PIL import ImageDraw
def inspect():
 folder=Q/'026'
 cuts=folder/'windows-36612c8e432adbfd.json'
 assert sha(cuts)=='df4f155d5511ca7488bc6d9faffd836670dd8a9072214d4e87232abdc191e857'
 ref=read(cuts);assert sha(cuts.with_suffix('.jpg'))==ref['photo']
 source=D/'game'/name/'game.mp4'
 assert sha(source)==ref['header']['video']
 table=[(17.9,18.5,19.3,20.4,21.3,22.1),
        (23.7,25.0,26.4,27.95,28.35,28.75,29.25,29.95,30.25,30.95,31.25,31.75,32.05,32.35,32.65,33.05),
        (49.4,50.6,51.8,52.3,53.1,54.7,55.3,55.55)]
 dest=folder/'hands-v1.json'
 if dest.is_file():
  doc=read(dest)
  # The first inspection predates the label correction. Preserve its sampled pixels.
  if doc['script']!=sha(Path(__file__)):
   assert sha(dest)=='f19ff7244141de64e674899b19eeecd170b167fd34787e8521f2334b59fe1441'
  assert doc['windows']==sha(cuts) and doc['times']==[list(row) for row in table]
  assert all(sha(folder/x)==d for x,d in doc['sheets'].items())
  return
 doc=dict(script=sha(Path(__file__)),windows=sha(cuts),sheets={},times=table,automaticSamples=True,realtimePlayback=False)
 with reserve('balatro-hands-026'),av.open(str(source)) as f:
  stream=f.streams.video[0];stream.thread_count=2
  for item,tests in zip(ref['items'],table,strict=True):
   targets=[round(sec*60)*256 for sec in tests]
   assert all(t in item['pts'] for t in targets)
   f.seek(targets[0],stream=stream)
   w,h=510,306
   canvas=Image.new('RGB',(w*2,(h+20)*(len(tests)//2)),'#101725')
   idx=0
   for pic in f.decode(stream):
    if pic.pts<targets[idx]:continue
    assert pic.pts==targets[idx]
    y=380 if item['shot']=='G3' else 405
    rect=pic.to_image().crop((500,y,1580,y+648))
    x,z=idx%2*w,idx//2*(h+20)
    canvas.paste(rect.resize((w,h),Image.Resampling.LANCZOS),(x,z))
    ImageDraw.Draw(canvas).text((x+4,z+h),f'{pic.time:.4f} s    frame {pic.pts//256}')
    idx+=1
    if idx==len(tests):break
   assert idx==len(tests)
   image=folder/('hands-v1-'+item['shot']+'.jpg')
   canvas.save(image,quality=97,subsampling=0)
   doc['sheets'][image.name]=sha(image)
 store(dest,doc);print(sha(dest))
if __name__=='__main__':inspect()
