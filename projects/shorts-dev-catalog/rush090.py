from fractions import Fraction
from cue090 import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np, av
from focus090 import panel

def sequence(file,shot,cues):
 study=Q/'090'/read(P/'trials/090-input-v2.json')['sourceStudy']
 assert sha(study)==read(P/'trials/090-input-v2.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,15360) and s.base_rate==s.average_rate==Fraction(60,1) and (s.width,s.height)==(1920,1080)
  f.seek(cues[0]['sourcePts'][0],stream=s,backward=True)
  stream=f.decode(s);prev=None;pic=None
  by_time={n:cut for cut in shot['cuts'] for n in cut['pts']}
  for c in cues:
   for local,target in enumerate(c['sourcePts']):
    assert prev is None or target-prev==256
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
    yield c['start']+local,target,c['id'],panel(pic,90,window['window'],offset)
def main():
 plan,h=locked(90);path,job=make()
 assert job['plan']==h and not job['shortages']
 study_path=Q/'090'/read(P/'trials/090-input-v2.json')['sourceStudy']
 assert sha(P/'focus090.py')=='b7cce4fd52e453ffe7b838c4c0f23b5ddf7e77cfc3de10475a0fabfed1e36e4c'
 previous=Q/'090/contact-bdca8708a944772e/frames.json'
 assert sha(study_path)==read(P/'trials/090-input-v2.json')['studySha']
 current=read(study_path)
 assert sha(P/'select090.py')==read(previous)['method'] and sha(previous)=='4ebfb15c9ac3e4ac70352da6e5a9d19c296509fdf9bdc1172f07f9f3f39df569'
 assert sha(P/'river090.py')==current['method'] and sha(P/'trials/090-game-study-v2.json')==current['survey']
 old=read(previous)['shots']
 assert list(old)==list(current['shots'])
 for k,v in current['shots'].items():
  changed={field for field in v if v[field]!=old[k][field]}
  expected={'notes'} if k in ('G1','G4','G6') else set()
  if k=='G5':expected={'wideSha','pts','pixels','sheet','fullFrameHashes','detailSha','firstFrame','endExclusive','notes'}
  assert set(v)==set(old[k]) and changed==expected

 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush090-'+pin);receipt=Q/'090'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush090'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,sourceAverageRate='60/1',selectedCadence='60/1',outputRate='60/1',placement='Each native frame advances exactly 256 ticks at 15360 Hz. Each selected picture occupies exactly one output frame.',detailSource=sha(P/'focus090.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/090-input-v2.json'),source=plan['clip'])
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
   assert all(b['sourcePts']-a['sourcePts']==256 and b['frame']==a['frame']+1 for a,b in zip(rows,rows[1:]))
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
