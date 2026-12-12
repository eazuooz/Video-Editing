from common import *
import av
from PIL import Image,ImageDraw
def montage(names,key):
 m=Image.new('RGB',(960,len(names)*184))
 for row,s in enumerate(names):
  name,*rest=s.split(':')
  r=read(G/(name+'.json'));d=float(r['probe']['format']['duration'])
  start,stop=map(float,rest) if rest else (0,d)
  stop=min(stop,d)
  print(row,name,int(d),r['probe']['streams'][0]['height'])
  with av.open(str(G/r['name'])) as f:
   v=f.streams.video[0];v.thread_count=1
   for i in range(12):
    a=start+(i+.5)*(stop-start)/12
    f.seek(round(a/v.time_base),stream=v)
    for fr in f.decode(v):
     if fr.time>=a:break
    pic=fr.reformat(width=159,height=90).to_image()
    dr=ImageDraw.Draw(pic);dr.rectangle((0,0,27,11),fill='black');dr.text((0,0),str(round(fr.time,1)),fill='white',font_size=10)
    m.paste(pic,(160*(i%6),row*184+91*(i//6)))
 m.save(Q/(key+'.jpg'),quality=92)
if __name__=='__main__':montage(sys.argv[2:],sys.argv[1])
