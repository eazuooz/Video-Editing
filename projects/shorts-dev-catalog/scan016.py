"""Decode all candidate frames at their presentation timestamps. Retain tiles and luminance deltas for cut review."""
from series import *
import av
import numpy as np
from PIL import Image, ImageDraw
gameid='AaaFbKZRydo'
root=D/'game'/gameid
def scan():
 e=read(root/'evidence.json');assert sha(root/e['name'])==e['sha256']
 summary={}
 with av.open(str(root/e['name'])) as f:
  c=f.streams.video[0];c.thread_count=2;assert (c.width,c.height)==(1920,1080)
  assert str(c.average_rate)=="30" and not f.streams.audio
  for a,b in [(408,420),(527,563)]:
   f.seek(int(a/c.time_base),stream=c)
   sheet=Image.new('RGB',(5*250,((b-a+4)//5)*155));d=ImageDraw.Draw(sheet)
   pts=[];diff=[];last=None;j=0
   for im in f.decode(c):
    if im.time<a-1e-5:continue
    if im.time>=b-1e-5:break
    cur=im.reformat(160,90,'gray').to_ndarray().astype('int16')
    if last is not None:diff.append(round(float(abs(cur-last).mean()),2))
    last=cur;pts.append(im.pts)
    if im.time>=a+j:
     x=j%5*250;y=j//5*155;j+=1
     sheet.paste(im.reformat(250,140,'rgb24').to_image(),(x,y));d.text((x+5,y+139),f'{im.time:.3f}')
   dst=Q/'016'/f'hats-{a}.jpg';sheet.save(dst,quality=92)
   assert len(pts)==(b-a)*30
   assert all(abs(float((v-u)*c.time_base)-1/30)<.0001 for u,v in zip(pts,pts[1:]))
   summary[a]=dict(pts=pts,scale=str(c.time_base),diff=diff,sheet=sha(dst))
   print(a,len(pts),round(max(np.diff(pts))*float(c.time_base),5),[(round(pts[i+1]*float(c.time_base),2),diff[i]) for i in np.argsort(diff)[-6:]])
 store(Q/'016'/'game-pts.json',dict(sha256=e['sha256'],samples=summary))
if __name__=='__main__':
 with reserve('scan016'):scan()
