from fractions import Fraction
from cue096 import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np, av
from focus096 import panel

def sequence(file,shot,cues):
 study=Q/'096'/read(P/'trials/096-input-v1.json')['sourceStudy']
 assert sha(study)==read(P/'trials/096-input-v1.json')['studySha']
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
    if target!=prev:
     assert prev is None or target-prev==cadence.STEP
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
    yield c['start']+local,target,c['id'],panel(pic,96,window['window'],offset)
def main():
 plan,h=locked(96);path,job=make()
 assert job['plan']==h and not job['shortages']
 study_path=Q/'096'/read(P/'trials/096-input-v1.json')['sourceStudy']
 assert sha(P/'focus096.py')=='00497a023603f07e3c05d15df2b079b572b87d714db93385a44b5f572fdca053'
 assert study_path==Q/'096/contact-04e5022d6f59d14c/frames.json'
 assert sha(study_path)==read(P/'trials/096-input-v1.json')['studySha']=='726a086f44f5b8dcb4c006eb90a169f8b9a46873c35c981c9c9fcd35d3915d69'
 current=read(study_path)
 assert sha(P/'select096.py')==current['method'] and sha(P/'trials/096-game-study.json')==current['survey']
 for k,v in current['shots'].items():
  assert v['pts']==plan['gameShots'][k]['cuts'][0]['pts']
  assert sha(study_path.parent/v['wide'])==v['wideSha'] and sha(study_path.parent/v['detail'])==v['detailSha']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush096-'+pin);receipt=Q/'096'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush096'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,sourceAverageRate='30000/1001',selectedCadence='30000/1001',outputRate='60/1',placement='Original step is 1001/30000 seconds. On these short cuts, nearest frame boundaries give a 2:1 cadence. Each selected picture occupies two consecutive output frames.',detailSource=sha(P/'focus096.py'),scale='1/30000',originalAudio=False,framing=sha(P/'trials/096-input-v1.json'),source=plan['clip'])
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
