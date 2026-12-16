import av,hashlib
from series import *
from PIL import Image,ImageDraw
from select089 import emit
def find():
 file=D/'game/yDpw9_oe1Eg/game.mp4'
 assert sha(file)==read(P/'trials/089-scout.json')['source']
 r=Q/'089'/('indoors-'+sha(Path(__file__))[:16])
 if (r/'spots.json').exists():
  print(sha(r/'spots.json'));return
 begin=round(851.4*60000/1001)
 end=round(859.65*60000/1001)
 with reserve('indoor-089'),av.open(str(file))as video:
  stream,=video.streams
  stream.thread_count=2
  video.seek(begin*1001,stream=stream)
  r.mkdir()
  all_frames=[]
  repeats=[]
  sheet=Image.new('RGB',(6*180,((end-begin+59)//60)*121),'#152736')
  d=ImageDraw.Draw(sheet)
  for v in video.decode(stream):
   if v.pts<begin*1001:continue
   if v.pts>=end*1001:break
   j=len(all_frames)
   assert v.pts==(begin+j)*1001
   pic=v.to_image()
   px=hashlib.sha256(pic.crop((420,0,1500,1080)).tobytes()).hexdigest()
   if any(f['px']==px for f in all_frames):repeats.append(begin+j)
   all_frames.append(dict(pts=v.pts,px=px))
   if j%10==0:
    x,y=180*(j//10%6),121*(j//60)
    sheet.paste(pic.resize((180,101),Image.Resampling.BILINEAR),(x,y))
    d.text((x+3,y+102),str(begin+j)+'  '+str(round(v.pts/60000,2)))
  assert len(all_frames)==end-begin
  digest=emit(sheet,r/'sheet.jpg')
  store(r/'spots.json',dict(source=sha(file),script=sha(Path(__file__)),frames=all_frames,duplicates=repeats,sheet=digest))
  print(begin,end,repeats,r,sha(r/'spots.json'))
if __name__=='__main__':find()
