"""Contact sheets for reviewing licensed/local candidate footage. No inclusion or rights inference."""
from series import *
import av,re
from PIL import Image,ImageDraw
def sample(k,start,stop,step):
 assert re.fullmatch('[A-Za-z0-9_-]{11}',k) and 0<=start<stop and step>0
 root=D/'game'/k; f=root/'game.mp4';e=read(root/'evidence.json')
 assert sha(f)==e['sha256']
 times=range(start,stop,step);assert 0<len(times)<=60
 dst=Q/'game'/k/f'{start}-{stop}-{step}.jpg';dst.parent.mkdir(parents=True,exist_ok=True)
 s=Image.new('RGB',(4*300,((len(times)+3)//4)*188));d=ImageDraw.Draw(s)
 with av.open(str(f)) as v:
  ch=v.streams.video[0];ch.thread_count=2
  for i,t in enumerate(times):
   v.seek(int(t/ch.time_base),stream=ch)
   frame=next(y for y in v.decode(ch) if y.time+1e-5>=t)
   x=i%4*300;y=i//4*188
   s.paste(frame.to_image().resize((300,169)),(x,y));d.text((x+4,y+169),f'{frame.time:.3f} s')
 s.save(dst,quality=92);print(dst)
if __name__=='__main__':sample(sys.argv[1],*map(int,sys.argv[2:]))
