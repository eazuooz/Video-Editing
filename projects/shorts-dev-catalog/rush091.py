from fractions import Fraction
from cue091 import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np, av
from boots091 import panel

def sequence(file,shot,cues):
 study=Q/'091'/read(P/'trials/091-input-v1.json')['sourceStudy']
 assert sha(study)==read(P/'trials/091-input-v1.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,30000) and s.base_rate==s.average_rate==Fraction(30000,1001) and (s.width,s.height)==(1920,1080)
  f.seek(cues[0]['sourcePts'][0],stream=s,backward=True)
  stream=f.decode(s);prev=None;pic=None
  by_time={n:cut for cut in shot['cuts'] for n in cut['pts']}
  for c in cues:
   for local,target in enumerate(c['sourcePts']):
    if prev!=target:
     assert prev is None or target-prev==1001
     frame=next(stream)
     while frame.pts<target:frame=next(stream)
     assert frame.pts==target
     prev=target
     pic=frame.to_image()
     window=by_time[target]
     x,y,w,h=window['viewport']
     raw=review[window['window']]
     offset=raw['pts'].index(target)
     assert target==cadence.stamp(raw['firstFrame']+offset)
     assert hashlib.sha256(pic.tobytes()).hexdigest()==raw['fullFrameHashes'][offset]
     assert hashlib.sha256(pic.crop((x,y,x+w,y+h)).tobytes()).hexdigest()==raw['pixels'][offset]
    yield c['start']+local,target,c['id'],panel(pic,91,window['window'],offset)
def main():
 plan,h=locked(91);path,job=make()
 assert job['plan']==h and not job['shortages']
 study_path=Q/'091'/read(P/'trials/091-input-v1.json')['sourceStudy']
 assert sha(P/'boots091.py')=='61b24d5b24022167f0613b72e2cb187065d40b918c632f2eaac36c13f83adee9'
 previous=Q/'091/contact-148f967eefa3a3a0/frames.json'
 assert sha(study_path)==read(P/'trials/091-input-v1.json')['studySha']
 current=read(study_path)
 assert sha(P/'select091.py')==read(previous)['method'] and sha(previous)=='a951aa1a1700fb5f4a6fba66ce32edec2203b8b55a78d6dd33b0dd5802df3179'
 assert sha(P/'trail091.py')==current['method'] and sha(P/'trials/091-game-study-v2.json')==current['survey']
 old=read(previous)['shots']
 assert list(old)==list(current['shots'])
 for k,v in current['shots'].items():
  changed={field for field in v if v[field]!=old[k][field]}
  expected=set()
  if k in ('G3','G6'):expected={'detailIndices','wideSha','pts','pixels','sheet','fullFrameHashes','detailSha','firstFrame','endExclusive','notes'}
  assert set(v)==set(old[k]) and changed==expected

 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush091-'+pin);receipt=Q/'091'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush091'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,sourceAverageRate='30000/1001',selectedCadence='30000/1001',outputRate='60/1',placement='Source advances by 1001 ticks at 30000 Hz. Select by each 60 Hz frame centre. Each picture occupies two ticks of output for these cuts.',detailSource=sha(P/'boots091.py'),scale='1/30000',originalAudio=False,framing=sha(P/'trials/091-input-v1.json'),source=plan['clip'])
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
  for name,take in plan['gameShots'].items():
   rows=[r for r in trace if r['shot']==name]
   cadence.validate(take['cuts'][0]['pts'],[r['sourcePts'] for r in rows])
   assert all(b['sourcePts']-a['sourcePts'] in (0,1001) and b['frame']==a['frame']+1 for a,b in zip(rows,rows[1:]))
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
