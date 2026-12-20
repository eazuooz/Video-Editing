"""Compare narration, edit and decoded AAC on identical 400 ms windows, 100 ms apart."""
import soundfile as sf
import numpy as np
import edit100_v2 as edition
edition.configure()
from edit100_v2 import *
key=qa.name.removeprefix('edition-')
sha_inputs=sha(qa/'inputs.json')
import statistics

def measure_lines():
 assert sha(qa/'inputs.json')==sha_inputs and pins==read(qa/'inputs.json')
 voice,sr=sf.read(media/'voice.wav')
 x=read(qa/'listening-source.json')
 assert sha(qa/'listen-24k.wav')==x['pcm']
 mixed,mr=sf.read(qa/'listen-24k.wav')
 assert sr==mr==24000 and len(mixed)==len(voice)==timeline['frames']*400
 audit=read(qa/'mix-readback/audit.json')
 assert audit['copy']==x['pcm'] and len(audit['records'])==len(cues)
 def rms(y):return round(float(10*np.log10(max(1.e-12,np.mean(y*y)))),3)
 out=[];joins=[];prev=None;review=[]
 for c,item in zip(cues,audit['records'],strict=True):
  i=c['id'];origin=(c['start']+c['lead'])*400
  f=A/'100'/c['file'];assert sha(f)==c['sha256']
  original,s=sf.read(f)
  assert s==sr and len(original)==c['samples']
  windows=[];run=0
  for start in range(0,len(original)-9599,2400):
   a=origin+start
   raw=rms(original[start:start+9600])
   edit=rms(voice[a:a+9600])
   mix=rms(mixed[a:a+9600])
   windows.append(dict(sample=a,raw=raw,edit=edit,mix=mix))
  # Include pauses and trailing consonants. Inspect claims with the nearby words.
  for j,z in enumerate(windows):
   neighbors=windows[max(0,j-10):j]+windows[j+1:j+11]
   before=statistics.median(q['edit'] for q in neighbors)
   z['difference']=round(z['edit']-before,2)
   run=run+1 if z['difference']<=-6 else 0
   if run>=5:review.append([i,round((z['sample']-9600)/sr,3),round(z['sample']/sr+.4,3)])
  assert max(w['raw']-w['edit']for w in windows)-min(w['raw']-w['edit']for w in windows)<.01
  out.append(dict(id=i,windows=windows,activeDb=item['activeDb']))
  if prev:
   delta=round(item['activeDb']-prev,3)
   joins.append(dict(cue=i,sec=round(origin/sr,4),db=delta,flag=abs(delta)>=3))
  prev=item['activeDb']
 assert [r['cue'] for r in joins]==[c['id'] for c in cues[1:]] and len(cues)==70
 result=dict(driver=sha(Path(__file__)),monitor=x,frameMs=400,hopMs=100,voice=pins['voice'],rawTimeBase=sr,
  mix=sha(qa/'mix-readback/audit.json'),readings=out,joins=joins,review=review,automatic=True,humanListening=False)
 f=qa/'continuity.json'
 if not f.exists():store(f,result)
 assert read(f)==result
 print(sha(f),review,[j for j in joins if j['flag']])
if __name__=='__main__':
 with reserve('levels-100'):measure_lines()
