from fractions import Fraction
from cue061 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
# Both panels show the same instant. The small dungeon adventurer stays near the camera centre.
# These centres follow the corner, doorway, chest or route on the original screen, in source pixels.
tracks={
 'G1':[(1110,950,453),(1110.85,908,454),(1112.4,922,482),(1114.0,935,517),(1115.3,956,491),(1116.2,984,509)],
 'G2':[(585.2,1000,511),(586.5,1040,516),(588.2,968,477),(590.2,955,442)],
 'G3':[(1252.6,914,492),(1255.0,961,498),(1256,1022,484),(1257.2,956,442),(1258.6,959,468)],
 'G4':[(1461.8,988,490),(1463.4,1008,468),(1464.6,870,450),(1466.2,894,481),(1468.2,945,482)],
 'G5':[(1119.6,976,502),(1120.5,947,473),(1122,978,507),(1123,1031,509),(1124.4,973,522),(1125.6,952,516)],
 'G6':[(1470,1004,517),(1471.45,961,501),(1472.55,944,509),(1473.85,892,525),(1476.6,905,533)]
}
def crop_for(name,t):
 pts,xs,ys=zip(*tracks[name])
 x,y=round(np.interp(t,pts,xs)),round(np.interp(t,pts,ys))
 dx,dy=324,120
 box=x-dx,y-dy,x+dx,y+dy
 assert box[0]>=320 and box[1]>=24 and box[2]<=1600 and box[3]<=744
 return box
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={'G1':'왼쪽 끝엔 뭐가 있죠?','G2':'좁은 통로 다음은?','G3':'어디서 꺾을까요?',
        'G4':'지나온 방은 어떻게 되죠?','G5':'처음 본 방을 기억하나요?','G6':'다음 길은 어디일까요?'}
 detail={'G1':'왼쪽으로 꺾인 복도','G2':'좁은 문과 큰 방','G3':'상자 옆 모퉁이','G4':'방 사이의 문','G5':'다시 지나는 복도','G6':'금화 옆 물가'}
 for x,s,n,col in [(205,'섀터드 픽셀 던전',31,mint),(679,words[index],35,gold),(492,detail[index]+' 확대',32,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(353 if x==205 else 525)
  cy=617 if x==492 else 41
  d.text((round(x-(l+r)/2),round(cy-(t+b)/2)),s,col,font=f)
 d.rectangle((405,20,408,62),fill='#486178')
 return im
def panel(pic,idx,shot,pts):
 assert shot['viewport']==[320,24,1280,720]
 im=plate(shot['window']).copy()
 im.paste(pic.crop((320,24,1600,744)).resize((902,507),Image.Resampling.LANCZOS),(41,82))
 box=crop_for(shot['window'],pts/15360)
 d=ImageDraw.Draw(im)
 l,t,r,b=[round((v-shift)*902/1280)for v,shift in zip(box,(320,24,320,24),strict=True)]
 for x,s in ((l+41,1),(r+41,-1)):
  for y,u in ((t+82,1),(b+82,-1)):
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill='#172a44',width=8)
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill=gold,width=5)
 im.paste(pic.crop(box).resize((902,334),Image.Resampling.LANCZOS),(41,645))
 return im
def sequence(file,shot,cues):
 study=Q/'061'/read(P/'trials/061-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/061-input.json')['studySha']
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
 plan,h=locked(61);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush061-'+pin);receipt=Q/'061'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush061'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush061.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/061-input.json'),source=plan['clip'])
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
