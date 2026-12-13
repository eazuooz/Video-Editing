"""One pass over ALL unfinished catalog episodes. Look and listen locally before writing.
No selected range, group size or delivery side effects. Preserve inspected source sheets.
"""
from survey import inspect
from extract import *
import numpy as np, wave, math
from PIL import Image
import re
SUMMARY=W/'all-remaining.json'
CUE_DIR=Q/'reference'/'changes-v1'
def require(cond,msg):
 if not cond:raise ValueError(msg)
def sequence(queue,finished):
 requested=queue['new']
 require(requested==list(range(13,205)) and requested==[r['n']for r in queue['entries']],'scope/order')
 require(queue['previousLocal']==list(range(1,13)) and queue['reserved']==list(range(205,209)),'preserved items')
 require(len(finished)==len(set(finished)) and set(finished)<=set(requested),'delivery mismatch')
 todo=[n for n in requested if n not in finished]
 require(len(set(todo))+len(finished)==192 and set(todo).isdisjoint(finished),'duplicate')
 return todo
def outstanding():
 require(sha(P/'queue.json')=='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e','queue drift')
 require(sha(P/'reference-checkpoint.json')=='15da626c7a4f2d129d64dbcb19ada10dbed5cccbc91e1c73d07e0c10eaaee18d','reference drift')
 require(sha(P/'survey.py')=='a7fa1622d8a33bccd779e6be44d3e34c27578fe2b79b7fea224bf0205f89e560','sampler drift')
 from dashboard import confirmed,collect
 _,plans=collect()
 ok=[n for n in scope if confirmed(n,plans.get(n))]
 require(read(O/'status.json')['newReady']==ok,'sync delivery table before running')
 require(all(e['refs']==scope[e['n']]['refs'] for e in q['entries']),'reference mismatch')
 return ok,sequence(q,ok)
def analyze_sound(code,marks):
 # No guessed script boundaries. Report the actual observed word spans plus problematic timestamps.
 transcript=read(tr(code))
 with wave.open(str(wav(code)),'rb')as fp:
  assert (fp.getframerate(),fp.getsampwidth(),fp.getnchannels())==(24000,2,1)
  samples=np.frombuffer(fp.readframes(fp.getnframes()),'<i2').astype(np.float32)/32768
 duration=len(samples)/24000
 require(abs(duration-source(code)['duration'])<.5,'source duration gap')
 power=samples*samples
 energies=[round(10*math.log10(max(1.e-12,float(np.mean(power[a:a+480])))),2)for a in range(0,len(samples),480)]
 good=[];bad=[];opens=[];pauses=[];closes=[]
 for index,w in enumerate(transcript['words']):
  a,b=w['timestamp']
  if not (all(isinstance(x,(int,float))and math.isfinite(x)for x in (a,b))and 0<=a<b<=duration and (not good or good[-1][2]<=a)):
   bad.append(index);continue
  if good and good[-1][0]+1==index and a-good[-1][2]>=.22:
   pauses.append([good[-1][2],a])
  good.append([index,a,b])
  text=w['text'].strip()
  if text.endswith(('?','？')):opens.append([index,a,b])
  if text.endswith(('.','!','?','。','！','？','습니다','입니다','입니다만','는데요','하죠','거든요','되죠','어요','예요','이에요','네요')):closes.append([index,a,b])
 bounds=[0.]+[(a+b)/2 for a,b in zip(marks,marks[1:])]+[duration]
 bins=[]
 for i,(a,b)in enumerate(zip(bounds,bounds[1:])):
  require(0<=a<=marks[i]<=b,'frame outside audio')
  x=power[round(a*24000):round(b*24000)]
  match=[j for j,s,e in good if e>a and s<b]
  bins.append(dict(frame=i,at=marks[i],start=round(a,5),end=round(b,5),words=match,rmsDbfs=round(10*math.log10(max(1.e-12,float(np.mean(x)))),2)))
 return dict(seconds=duration,samples=len(samples),rms20ms=energies,questionMarks=opens,clauseEnds=closes,wordGaps=pauses,avoidWordIndex=bad,intervals=bins)
def analyze_sheet(f,times):
 # Exclude persistent top title and the timestamp ribbon. Differences suggest where to inspect next.
 with Image.open(f)as im:
  assert im.size==(1224,2328)
  prev=None;changes=[]
  for j in range(64):
   x=(j%8)*153;y=(j//8)*291
   tile=np.asarray(im.crop((x+2,y+53,x+151,y+249)).convert('L'),dtype=np.float32)
   if prev is not None:
    delta=np.abs(tile-prev)
    changes.append(dict(samples=[j-1,j],span=[times[j-1],times[j]],mean=round(float(np.mean(delta)),3),fraction=round(float(np.mean(delta>30)),4)))
   prev=tile
  return sorted(changes,key=lambda s:s['mean'],reverse=True)
def survey_topic(n):
 root=Q/f'{n:03}';root.mkdir(exist_ok=True)
 out=root/'reference-survey.json';items=scope[n]['refs']
 checkpoint=read(P/'reference-checkpoint.json')['items']
 if not out.exists():
  # Stage per source so even an interrupted multi-reference topic can be resumed.
  results={}
  for code in items:
   sheet=root/f'ref-{code}-64.jpg'
   saved=CUE_DIR/f'{code}-sample.json'
   if not saved.exists():
    require(not sheet.exists(),'unverified partial sheet')
    scratch=CUE_DIR/(code+'-'+uuid.uuid4().hex)
    scratch.mkdir(parents=True)
    entry=inspect(scratch,code)
    snap=scratch/sheet.name
    require(sha(snap)==entry['sheet'],'staged sheet')
    store(saved,dict(entry=entry,sheet=str(snap)))
   stage=read(saved);src=Path(stage['sheet'])
   require(src.resolve().is_relative_to(CUE_DIR.resolve())and sha(src)==stage['entry']['sheet'],'cache drift')
   if not sheet.exists():sheet.hardlink_to(src)
   require(sha(sheet)==stage['entry']['sheet'],'sheet drift')
   results[code]=stage['entry']
  store(out,results)
 proofs=read(out);require(list(proofs)==items,'reference survey order')
 reports={}
 for code in items:
  p=proofs[code];sheet=root/f'ref-{code}-64.jpg';marks=p['times']
  require(p['ref']==code and p['source']==sha(refs/source(code)['local'])==q['sources'][code]['combinedSha'],'video')
  require(p['transcript']==sha(tr(code))==checkpoint[code]['asr'] and p['audio']==sha(wav(code))==checkpoint[code]['audio'],'sound')
  require(len(marks)==64 and marks==sorted(set(marks))and sha(sheet)==p['sheet'],'pictures')
  scanned=CUE_DIR/f'{code}-signals.json'
  pins=dict(episode=n,ref=code,survey=sha(out),checkpoint=p,analyzer=sha(Path(__file__)))
  if not scanned.exists():
   sound=analyze_sound(code,marks)
   changes=analyze_sheet(sheet,marks)
   store(scanned,dict(**pins,sound=sound,visualDifferences=changes,automaticOnly=True,listened=False,editorialChecked=False,videoComplete=False))
  v=read(scanned);require(all(v[k]==a for k,a in pins.items()) and v['automaticOnly'],'review version')
  require(len(v['sound']['intervals'])==64 and len(v['visualDifferences'])==63,'coverage')
  reports[code]=dict(sha256=sha(scanned),frames=64,seconds=v['sound']['seconds'],unusable=len(v['sound']['avoidWordIndex']),highChangeWindows=[r['span']for r in v['visualDifferences'][:5]],wordGaps=len(v['sound']['wordGaps']))
 return dict(survey=sha(out),signals=reports)
def run():
 disk();gate=guard();ticket=gate.SingleWorker(W/'remaining-worker.json');ticket.acquire()
 try:
  done,todo=outstanding()
  state=dict(queue=sha(P/'queue.json'),implementation=sha(Path(__file__)),completedBeforeRun=done,order=todo,sourceCount=sum(len(scope[n]['refs'])for n in todo),analyzed={},inspect={},phase='measure',newDeliveries=[])
  def save():store(SUMMARY,state)
  CUE_DIR.mkdir(exist_ok=True,parents=True)
  for n in todo:
   disk()
   if (P/'delivery'/f'{n:03}.json').exists():continue
   state['active']=n;save()
   with reserve(f'catalog-reference-{n}'):
    try:
     state['analyzed'][str(n)]=survey_topic(n)
    except (ValueError,KeyError,AssertionError,FileNotFoundError,EOFError) as ex:
     state['inspect'][str(n)]=dict(kind=type(ex).__name__,reason=str(ex)[:160])
   save()
   print(n,'measured',len(state['analyzed']),'of',len(todo),'inspect',len(state['inspect']),flush=True)
  state.update(active=None,phase='source-preparation-ended')
  save()
  print('Automatic reference measurements only',sha(SUMMARY))
 finally:ticket.close()
if __name__=='__main__':run()
