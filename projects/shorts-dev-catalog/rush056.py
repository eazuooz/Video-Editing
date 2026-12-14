from fractions import Fraction
from cue056 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
# Centres of the detail window, in original pixels. The second view comes from
# the same frame, including during the fast room scroll in G3.
tracks = {
 'G1':[(45,513,650),(45.74,522,577),(46.2,560,625),(46.9,917,616),(47.55,1040,545),(47.84,1050,587),(48.2,1120,659),(48.8,1407,610),(49.4,1407,620)],
 'G2':[(49.8,513,624),(50.5,594,483),(50.9,735,621),(51.45,983,461),(51.8,1019,531),
       (52.04,1050,715),(52.2,1010,659),(52.4,974,364),(52.61,932,289),(52.93,844,463),
       (53.45,721,374),(53.72,631,305),(54.8,513,436)],
 'G3':[(179.2,1407,530),(181.15,1407,530),(181.3,905,530),(181.42,513,530),
       (182.1,513,519),(182.85,761,514),(183.65,1104,507),(184,1212,480)],
 'G4':[(214,1024,527),(214.75,1090,666),(215.09,978,630),(215.5,841,454),
       (215.95,832,548),(216.27,824,506),(216.74,875,528),(217,927,396)],
 'G5':[(371,638,706),(371.6,651,708),(372.65,1407,642),(373.2,1407,716),
       (373.87,1373,645),(374.05,1364,510),(374.23,1297,291),(374.88,1044,266),
       (375.43,932,245),(376.06,1072,247),(376.4,1304,257),(376.6,1397,443),(376.87,1407,722),(377,1407,724)],
 'G6':[(469.6,1407,730),(470.05,1407,527),(470.65,1407,485),(471.19,1333,364),(471.45,1271,391),
       (471.98,1183,537),(472.23,1128,461),(472.44,1090,531),(472.84,997,810),(473.22,990,806),
       (473.52,1010,534),(473.68,1055,358),(474.14,1065,376),(474.54,1191,399),
       (475.4,1356,402),(475.8,1407,316)]
}
def crop_for(name,t):
 pts,xs,ys=zip(*tracks[name])
 x,y=round(np.interp(t,pts,xs)),round(np.interp(t,pts,ys))
 box=x-513,y-190,x+513,y+190
 assert box[0]>=0 and box[1]>=0 and box[2]<=1920 and box[3]<=1080
 return box
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={'G1':'점프의 꼭대기를 보세요','G2':'바닥도 움직인다면?','G3':'턱을 넘을 높이는?','G4':'좁은 곳에 착지하려면?',
        'G5':'다음 순간 발의 위치는?','G6':'작은 발판을 노려요'}
 detail={'G1':'오른쪽으로 넘는 턱','G2':'위아래로 움직이는 발판','G3':'낮은 통로와 끝의 턱','G4':'계단 옆 작은 기둥','G5':'문 위로 움직이는 발','G6':'왼쪽 발판과 오른쪽 벽'}
 for x,s,n,col in [(205,'셀레스트',31,mint),(679,words[index],35,gold),(492,detail[index]+' 확대',32,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(353 if x==205 else 525)
  cy=617 if x==492 else 41
  d.text((round(x-(l+r)/2),round(cy-(t+b)/2)),s,col,font=f)
 d.rectangle((405,20,408,62),fill='#486178')
 return im
def panel(pic,idx,shot,pts):
 assert shot['viewport']==[0,0,1920,1080]
 im=plate(shot['window']).copy()
 im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
 box=crop_for(shot['window'],pts/1000)
 d=ImageDraw.Draw(im)
 l,t,r,b=[round(v*902/1920)for v in box]
 for x,s in ((l+41,1),(r+41,-1)):
  for y,u in ((t+82,1),(b+82,-1)):
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill='#172a44',width=8)
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill=gold,width=5)
 im.paste(pic.crop(box).resize((902,334),Image.Resampling.LANCZOS),(41,645))
 return im
def sequence(file,shot,cues):
 study=Q/'056'/read(P/'trials/056-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/056-input.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,1000) and abs(float(s.average_rate)-60)<.02 and (s.width,s.height)==(1920,1080)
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
      assert target-prev in (16,17)
     prev=target;pic=frame.to_image()
     window=by_time[target];x,y,w,h=window['viewport']
     raw=review[window['window']]
     assert hashlib.sha256(pic.crop((x,y,x+w,y+h)).tobytes()).hexdigest()==raw['pixels'][raw['pts'].index(target)]
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(56);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush056-'+pin);receipt=Q/'056'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush056'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='36368000/606023',detailSource=sha(P/'rush056.py'),scale='1/1000',originalAudio=False,framing=sha(P/'trials/056-input.json'),source=plan['clip'])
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
