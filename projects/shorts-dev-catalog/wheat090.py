from fractions import Fraction
from cue090 import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np, av
from focus090 import panel

from rush090 import sequence
import focus090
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

  original=Q/'090/rush090-12b8b03501ff9800.json'
  assert sha(original)=='fa223fe35a20831050a0af9c754b5faa542dc59dfc3468c84c99599c9d89dff8'
  before=read(original)
  assert sha(P/'rush090.py')==before['impl'] and before['plan']==h and before['timing']==sha(path)
  assert before['decision']==decision
  assert sha(original.with_suffix('.jpg'))==before['sheetSha']
  # Keep the rider's saddle visible, without moving the detail away from the wheat.
  attempt=Q/'090/rush090-21d99bdf6e3ce187.json'
  assert sha(attempt)=='39c334a207265d74af0fbd62d44e8a1eeac127717c17c7f0f3be7e34dc843d2f'
  assert read(attempt)['impl']==sha(P/'saddle090.py')
  # Avoid the partial performance text at the left of the lower crop.
  wide=(260,353,1540,993)
  prior=[focus090.box_for(90,'G6',j) for j in range(156)]
  focus090.upper['G6']=wide
  assert all(focus090.box_for(90,'G6',j)==xy for j,xy in enumerate(prior))
  decision.update(original=sha(original),firstAdjustment=sha(attempt),reframed='G6',wide=wide)
  for r in before['frames']:
   f=Path(before['base'])/r['file']
   assert sha(f)==r['sha256']
   if r['shot']=='G6':continue
   target=root/f.name
   with target.open('xb') as out:out.write(f.read_bytes())
   assert sha(target)==r['sha256']
   trace.append(r)
  assert len(trace)==828
  sample.extend(r for r in before['previews'] if r['shot']!='G6')
  for name,g in groupby(job['cues'],key=lambda c:c['shot']):
   if name!='G6':continue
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
  assert [r['sourcePts'] for r in trace]==[r['sourcePts'] for r in before['frames']]
  assert all(x['shot']=='G6' for x in trace[828:])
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
