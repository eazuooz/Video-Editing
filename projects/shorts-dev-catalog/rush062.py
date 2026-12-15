from fractions import Fraction
from cue062 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
# Preserve the entire 4:3 race above. Follow a thin strip of the very same frame below.
tracks={
 'G1':[(106.4,960,613),(109,960,613),(109.85,960,759),(112.4,960,766)],
 'G2':[(142.2,960,240),(144.62,960,301),(144.91,960,486),(145.15,960,768),(147.8,960,766)],
 'G3':[(502.2,960,299),(504.3,896,350),(506.2,1090,359),(508.8,948,302)],
 'G4':[(1184.6,742,458),(1185.5,742,452),(1186.06,1180,481),(1186.75,753,450),(1187.73,1173,449),(1188.5,1173,493),(1189.2,753,515),(1190.4,1000,401)],
 'G5':[(566,960,517),(567.7,960,414),(568.75,960,235),(571.6,960,213)],
 'G6':[(666.2,960,508),(667.5,960,549),(668.0,960,564),(668.5,960,613),(669.6,960,505),(672.6,960,405)]
}
def crop_for(name,t):
 pts,xs,ys=zip(*tracks[name])
 x,y=round(np.interp(t,pts,xs)),round(np.interp(t,pts,ys))
 dx,dy=405,75
 box=x-dx,y-dy,x+dx,y+dy
 assert box[0]>=320 and box[1]>=26 and box[2]<=1600 and box[3]<=986
 return box
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={'G1':'어느 쪽이 움직이죠?','G2':'선의 두께를 보세요','G3':'멀리서도 폭이 같을까요?',
        'G4':'점의 크기를 비교해요','G5':'먼 곳도 같이 움직일까요?','G6':'길이 끊긴 곳을 보세요'}
 detail={'G1':'파란 기체 앞','G2':'기체 앞 노면','G3':'코너 안쪽','G4':'도로 가장자리','G5':'먼 도시와 도로','G6':'점프 구간의 길'}
 for x,s,n,col in [(205,'에프제로',31,mint),(679,words[index],35,gold),(492,detail[index]+' 확대',32,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(353 if x==205 else 525)
  cy=786 if x==492 else 41
  d.text((round(x-(l+r)/2),round(cy-(t+b)/2)),s,col,font=f)
 d.rectangle((405,20,408,62),fill='#486178')
 return im
def panel(pic,idx,shot,pts):
 assert shot['viewport']==[320,26,1280,960]
 im=plate(shot['window']).copy()
 im.paste(pic.crop((320,26,1600,986)).resize((902,676),Image.Resampling.LANCZOS),(41,82))
 box=crop_for(shot['window'],pts/15360)
 d=ImageDraw.Draw(im)
 l,t,r,b=[round((v-shift)*902/1280)for v,shift in zip(box,(320,26,320,26),strict=True)]
 for x,s in ((l+41,1),(r+41,-1)):
  for y,u in ((t+82,1),(b+82,-1)):
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill='#172a44',width=8)
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill=gold,width=5)
 im.paste(pic.crop(box).resize((902,167),Image.Resampling.LANCZOS),(41,815))
 return im
def sequence(file,shot,cues):
 study=Q/'062'/read(P/'trials/062-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/062-input.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,15360) and s.average_rate==Fraction(60,1) and (s.width,s.height)==(1920,1080)
  f.seek(cues[0]['sourcePts'][0],stream=s,backward=True)
  stream=f.decode(s);prev=None;pic=None
  by_time={n:cut for cut in shot['cuts'] for n in cut['pts']}
  for c in cues:
   for local,target in enumerate(c['sourcePts']):
    if target!=prev:
     frame=next(stream)
     while frame.pts<target:frame=next(stream)
     assert frame.pts==target and (prev is None or prev<target)
     if prev is not None and by_time[target]==by_time[prev]:
      assert target-prev==256
     prev=target;pic=frame.to_image()
     window=by_time[target];x,y,w,h=window['viewport']
     raw=review[window['window']]
     assert hashlib.sha256(pic.tobytes()).hexdigest()==raw['fullFrameHashes'][raw['pts'].index(target)]
     assert hashlib.sha256(pic.crop((x,y,x+w,y+h)).tobytes()).hexdigest()==raw['pixels'][raw['pts'].index(target)]
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(62);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush062-'+pin);receipt=Q/'062'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush062'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush062.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/062-input.json'),source=plan['clip'])
  for name,g in groupby(job['cues'],key=lambda c:c['shot']):
   if not name.startswith('G'):continue
   rows=list(g);shot=plan['gameShots'][name]
   base=D/'game'/shot['clip'];vf=base/read(base/'evidence.json')['name']
   assert sha(vf)==shot['sha256']
   previous=None
   for i,src,idx,im in sequence(vf,shot,rows):
    f=root/f'{i:06}.jpg';im.save(f,quality=97,subsampling=0)
    y=np.asarray(im.crop((41,82,943,984)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if previous is None else round(float(np.abs(y-previous).mean()),3)
    previous=y;rec=dict(shot=name,id=idx,frame=i,sourcePts=src,file=f.name,sha256=sha(f),change=delta)
    trace.append(rec)
    if i%24==0 or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
    last=idx
  assert len(trace)==job['gameFrames']
  assert len({r['sourcePts'] for r in trace})==job['uniqueGameFrames']
  assert all(a['shot']!=b['shot'] or a['sourcePts']<=b['sourcePts'] for a,b in zip(trace,trace[1:]))
  sheet=Image.new('RGB',(4*304,326*((len(sample)+3)//4)))
  d=ImageDraw.Draw(sheet)
  for j,c in enumerate(sample):
   x,y=j%4*304,j//4*326
   with Image.open(root/c['file']) as im:sheet.paste(im.resize((304,304),Image.Resampling.LANCZOS),(x,y))
   d.text((x+6,y+306),str(c['id'])+'   '+str(c['frame'])+'   src '+str(c['sourcePts']))
  p=receipt.with_suffix('.jpg');sheet.save(p,quality=96)
  store(receipt,dict(plan=h,timing=sha(path),impl=impl,base=root.as_posix(),frames=trace,previews=sample,decision=decision,sheetSha=sha(p),publicApproved=False,realtimePlayback=False))
  print(receipt,len(trace),len(sample))
if __name__=='__main__':main()
