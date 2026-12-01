"""Inspect limiter/bed interactions before committing to final encoding."""
from pathlib import Path
import hashlib,json,subprocess
import numpy as np
R=Path(__file__).resolve().parents[3];L=R/'projects/ai-clones-real-risk/production/local'
def pcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar','16000','-f','f32le','-']),dtype='<f4')
def rms(a):return 10*np.log10(max(np.mean(a*a,dtype=np.float64),1e-15))
stem=pcm(L/'edit/narration-stem.wav');mix=pcm(L/'edit/final-mix.m4a')
rows=[];runs=[];begin=None
for i in range(0,min(len(stem),len(mix))-6400,1600):
 a=rms(stem[i:i+6400]);b=rms(mix[i:i+6400]);delta=b-a
 if a>-45:rows.append({'t':i/16000,'stem':a,'mix':b,'differenceDb':delta})
 low=a>-45 and delta<-6
 if low and begin is None:begin=i
 if not low and begin is not None:
  if i-begin>=8000:runs.append([begin/16000,i/16000+.4])
  begin=None
report={'method':'400ms windows/100ms; stem and mix same clock, active stem above -45dBFS','minimumDifferenceDb':min(x['differenceDb'] for x in rows),'sustained6DbAttenuation':runs,'worstWindows':sorted(rows,key=lambda x:x['differenceDb'])[:10],'humanListening':False,'mixSha256':hashlib.sha256((L/'edit/final-mix.m4a').read_bytes()).hexdigest()}
timing=json.loads((L/'narration/ai-clones-real-risk.timing.json').read_text(encoding='utf-8'))
paragraphs=[]
for e in timing['entries']:
 local=[x for x in rows if e['start']+2<=x['t']<=e['end']+2-.4]
 peak=max(x['stem'] for x in local);active=[x for x in local if x['stem']>=peak-25]
 paragraphs.append({'paragraph':e['index'],'stemMedian':float(np.median([x['stem'] for x in active])),'mixMedian':float(np.median([x['mix'] for x in active]))})
report['paragraphMedians']=paragraphs
report['adjacentMixJumpsOver3Db']=[{'before':a['paragraph'],'after':b['paragraph'],'db':b['mixMedian']-a['mixMedian']} for a,b in zip(paragraphs,paragraphs[1:]) if abs(b['mixMedian']-a['mixMedian'])>=3]
(L/'qa/mix-attenuation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
