"""One blind read per distinct raw take. No expected words or pronunciation hints enter ASR."""
from narrate import *
from extract import model
import math,wave,statistics,unicodedata,difflib
import numpy as np
def clean(s):return re.sub('[^0-9a-z가-힣]','',unicodedata.normalize('NFC',s).lower())
def flags(path,raw):
 with wave.open(str(path)) as w:
  assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,24000)
  voice=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float64)/32768
 def db(x):return 10*math.log10(max(1e-12,np.mean(x*x)))
 all_db=db(voice)
 vals=[db(voice[i:i+480]) for i in range(0,len(voice)-479,480)]
 active=[i for i,v in enumerate(vals) if v>max(-48,all_db-15)]
 assert active,'Silent take'
 midpoint=(active[0]+active[-1])/2
 half=[statistics.median(vals[i] for i in active if (i>midpoint)==side) for side in [False,True]]
 issues=[];end=0
 for w in raw['words']:
  a,b=w['timestamp']
  if a is None or b is None or a<end or b<=a or b>len(voice)/24000+.0001:
   issues.append(w['text'])
  if b is not None:end=b
 return dict(overlapsOrInvalid=issues,activeMedianDb=round(statistics.median(vals[i] for i in active),2),
  secondMinusFirst=round(half[1]-half[0],2),peakDb=round(20*math.log10(max(abs(voice))),2),clip=int((abs(voice)>=32767/32768).sum()),
  firstActiveMs=20*active[0],lastActiveMs=20*(active[-1]+1))
def analyze(n):
 x,h=locked(n);doc=verify(n,h)
 k=f'{n:03}';base=Q/k;vp=proofpath(n,h);pin=sha(vp)
 root=base/('blind-'+pin[:20]);summary=root/'audit.json'
 if summary.exists():
  data=read(summary)
  assert data['voice']==pin and data['plan']==h
  assert all(sha(root/z)==v for z,v in data['files'].items())
  print('Verified prior audit',sha(summary));return
 script=root/'input.json';chunks=root/'chunks';manifest=P/'voice-settings'/(k+'-'+pin[:20]+'.json')
 pairs=[('c'+str(i['id']).zfill(3),i) for i in doc['items']]
 store(script,dict(scenes=[dict(id=c,lines=['']) for c,_ in pairs]))
 store(manifest,dict(slug=P.name,paths=dict(script=script.as_posix()),tts=dict(outputDir=root.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70)))
 chunks.mkdir(exist_ok=True)
 for c,i in pairs:
  file=chunks/(c+'-scene.wav')
  if not file.exists():
   with file.open('xb') as dst:dst.write((A/k/i['file']).read_bytes())
  assert sha(file)==i['sha256']
  cache=root/'asr'/(c+'.json')
  if cache.exists():assert read(cache)['audio_sha256']==i['sha256']
 runner=R/'qwen3-tts/review_project_narration.py'
 report=root/'voice.asr-review.json'
 if not report.exists():
  assert model.is_dir()
  with reserve('asr'):
   assert sha(vp)==pin and sha(planpath(n))==h and not report.exists()
   subprocess.run([sys.executable,'-B','-u','-X','utf8',runner,'--project',P.name,'--manifest',manifest.relative_to(R),'--device','cuda','--model',model],
     env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
 r=read(report);out=[];files={f.name:sha(f) for f in [script,report]}
 assert r['complete'] and r['sceneCount']==len(pairs)
 for (c,i),v,l in zip(pairs,r['scenes'],x['lines'],strict=True):
  f=root/'asr'/(c+'.json');raw=read(f)
  assert v['scene']==c==raw['scene'] and raw['audio_sha256']==v['audio_sha256']==i['sha256']
  files[f.relative_to(root).as_posix()]=sha(f)
  a=clean(l['ko']);b=clean(raw['text'])
  evidence=flags(A/k/i['file'],raw);ac=v['acousticChecks']
  assert raw['words'] and ac['sampleRate']==24000
  out.append(dict(id=i['id'],sha256=i['sha256'],seconds=i['samples']/24000,expected=l['ko'],recognized=raw['text'],normalizedMatch=a==b,
   similarity=round(difflib.SequenceMatcher(None,a,b,autojunk=False).ratio(),3),tailOk=ac['endingHeuristicPassed'],**evidence))
 mid=statistics.median(i['activeMedianDb'] for i in out)
 for i in out:
  i['relativeDb']=round(i['activeMedianDb']-mid,2)
  i['check']=[label for label,test in [('words',not i['normalizedMatch']),('boundary',i['overlapsOrInvalid']),('tail',not i['tailOk']),('decline',i['secondMinusFirst']<-5),('level',abs(i['relativeDb'])>5),('clip',i['clip'])] if test]
  if i['check']:print(i['id'],i['check'],i['recognized'])
 store(summary,dict(plan=h,voice=pin,runner=sha(runner),model=model.name,settings=sha(manifest),files=files,items=out,needsListening=[i['id'] for i in out if i['check']],listening=False,accepted=False))
 print('Blind take analysis',k,len(out),sha(summary))
if __name__=='__main__':analyze(int(sys.argv[1]))
