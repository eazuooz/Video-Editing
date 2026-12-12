"""Decode all frames for the candidate and isolate the visible HUD transitions before locking."""
from series import *
import av, numpy as np
from PIL import Image,ImageDraw
key='A-cIjJOg1nE'
root=D/'game'/key
dest=Q/'013'/key
def main():
 disk();e=read(root/'evidence.json');f=root/e['name'];assert sha(f)==e['sha256']
 assert 'Creative Commons Attribution' in e['license']
 dest.mkdir(parents=True,exist_ok=True)
 receipt=dest/'decode.json'
 if receipt.exists():
  assert read(receipt)['source']==sha(f)
  return
 cuts=[];prev=None;pts=[];sample=[]
 with reserve('source-review-013'),av.open(str(f)) as c:
  assert not c.streams.audio
  stream=c.streams.video[0];stream.thread_count=3
  for i,y in enumerate(c.decode(stream)):
   assert (y.width,y.height)==(1920,1080)
   pts.append(y.time)
   thumb=np.array(y.reformat(width=96,height=54,format='gray').to_ndarray(),dtype='int16')
   if prev is not None:
    delta=np.abs(thumb-prev).mean()
    if delta>17:cuts.append([i,round(y.time,3),round(delta,1)])
   prev=thumb
   if i%30==0 and (6<=y.time<22 or 23<=y.time<38 or 42<=y.time<52 or 73<=y.time<90):
    sample.append((i,y.time,y.reformat(width=282,height=158,format='rgb24').to_image()))
 assert max(abs(t-i*1001/60000) for i,t in enumerate(pts))<0.00002
 sheets={}
 for off in range(0,len(sample),32):
  arr=sample[off:off+32];sheet=Image.new('RGB',(282*4,176*((len(arr)+3)//4)));d=ImageDraw.Draw(sheet)
  for j,(i,time,im) in enumerate(arr):
   x=j%4*282;y=j//4*176;sheet.paste(im,(x,y));d.text((x+5,y+158),f'{i}   {time:.3f} s')
  out=dest/f's{off}.jpg';sheet.save(out,quality=94);sheets[out.name]=sha(out)
 store(receipt,dict(source=e['sha256'],evidence=sha(root/'evidence.json'),frames=len(pts),duration=len(pts)*1001/60000,fps='60000/1001',fullDecode=True,audio=False,sheets=sheets,sampleStride=30,largeFrameChanges=cuts,watchedContinuously=False,publicApproved=False))
 print(len(pts),len(sample),len(cuts),cuts[:10])
if __name__=='__main__':main()
