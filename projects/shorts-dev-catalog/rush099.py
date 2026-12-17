from fractions import Fraction
from cue099 import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np, av
from lakefocus099 import panel

def sequence(file,shot,cues):
 study=Q/'099'/read(P/'trials/099-input-v1.json')['sourceStudy']
 assert sha(study)==read(P/'trials/099-input-v1.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,90000) and s.base_rate==Fraction(30000,1001) and s.average_rate==Fraction(30000,1001) and (s.width,s.height)==(1920,1080)
  f.seek(cues[0]['sourcePts'][0],stream=s,backward=True)
  stream=f.decode(s);prev=None;pic=None
  by_time={n:cut for cut in shot['cuts'] for n in cut['pts']}
  for c in cues:
   for local,target in enumerate(c['sourcePts']):
    if target!=prev:
     assert prev is None or target-prev==3003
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
    yield c['start']+local,target,c['id'],panel(pic,99,window['window'],offset)
def main():
 plan,h=locked(99);path,job=make()
 assert job['plan']==h and not job['shortages']
 study_path=Q/'099'/read(P/'trials/099-input-v1.json')['sourceStudy']
 assert sha(P/'lakefocus099.py')=='842f98b652ca6f86001ccfdf01c6e2ae5f375de9474f0e717d5e3a6e314e487a'
 assert study_path==Q/'099/contact-20128eab651f009d/frames.json'
 assert sha(study_path)==read(P/'trials/099-input-v1.json')['studySha']=='5b6b530331723647b6fce8ce514b0b654a1a24a2920c012c71f9261b5d5c0ecb'
 current=read(study_path)
 assert sha(P/'select099.py')==current['method'] and sha(P/'trials/099-game-study.json')==current['survey']
 for k,v in current['shots'].items():
  assert v['pts']==plan['gameShots'][k]['cuts'][0]['pts']
  assert sha(study_path.parent/v['wide'])==v['wideSha'] and sha(study_path.parent/v['detail'])==v['detailSha']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush099-'+pin);receipt=Q/'099'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush099'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,sourceAverageRate='30000/1001',selectedCadence='30000/1001',outputRate='60/1',placement='Nearest 60 Hz frame count for each 108-frame shot. Sample the original timeline at the centre of each output interval.',detailSource=sha(P/'lakefocus099.py'),scale='1/90000',originalAudio=False,framing=sha(P/'trials/099-input-v1.json'),source=plan['clip'])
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
   assert len({r['sourcePts']for r in rows})==108 and len(rows)==216
   assert all(a['sha256']==b['sha256'] for a,b in zip(rows[::2],rows[1::2],strict=True))
   assert all(b['frame']==a['frame']+1 for a,b in zip(rows,rows[1:]))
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
