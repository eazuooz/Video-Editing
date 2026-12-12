"""Apply the narration and caption changes after the first comparative review.
Reuse the full native Unity capture. Keep the reviewed first pass outside the delivery tree.
"""
from movie import *
from pickup import fixes
from micro import fixes as longer
from package3 import package
import shutil
original=W/'round1'
out2=W/'render2'
def selected():
 f={v['was']:v for v in fixes}
 for v in longer:
  if (A/(v['key']+'.wav')).exists() and sf.info(A/(v['key']+'.wav')).duration<=3.23:
   f[v['was']]=v
 return f
def keep(src,folder):
 target=original/folder/src.name
 if not target.exists():
  target.parent.mkdir(parents=True,exist_ok=True)
  if src.is_dir():shutil.copytree(src,target)
  else:shutil.copy2(src,target)
def backup(keys):
 for name in ('paired.json','comparison.json','voice-comparison.json','delivery.json'):
  keep(Z/name,'meta')
 for name in ('compare.html','대본비교.csv'):keep(O/name,'output')
 keep(Q/'mix-asr','review')
 for k in keys:
  for name in ('timeline','levels','qa'):keep(Z/f'{name}-{k}.json','meta')
  for name in ('encoded','paired'):keep(Q/f'{name}-{k}.jpg','review')
  for name in ('voice.wav','mix.wav','fx.wav'):keep(A/f'{k}-{name}','audio')
  keep(A/f'{k}.m4a','audio')
  keep(O/k,'output')
  assert all(sha(original/'output'/k/n)==h for n,h in read(original/'meta/delivery.json')[k]['files'].items())
def revise(k,edits):
 ep=read(original/f'meta/timeline-{k}.json');cs=ep['cues']
 voice,sr=sf.read(original/f'audio/{k}-voice.wav',dtype='float32')
 assert sr==24000
 adjusted=[]
 for c in cs:
  if c['key'] not in edits or c['origin']!=edits[c['key']]['prior']:continue
  v=edits[c['key']]
  c.update(key=v['key'],origin=3,ko=v['ko'],en=v['en'])
  total=c['count']
  edit.A=A
  x=edit.chunk(c)
  if k=='12':
   # Move just the next caption within the same continuous gameplay shot.
   after=cs[cs.index(c)+1];assert after['stage']==c['stage']=='b'
   n=max(0,c['count']+12-total)
   assert (after['count']-n-9)*400>=after['samples']
   start=after['start']*400
   prev=voice[start:start+after['count']*400].copy()
   voice[start+n*400:start+len(prev)]=prev[:len(prev)-n*400]
   total+=n
   after.update(start=after['start']+n,offset=after['offset']+n,count=after['count']-n,sourceStart=after['sourceStart']+n/60)
  assert len(x)<=400*total
  c['count']=total
  voice[c['start']*400:(c['start']+total)*400]=np.pad(x,(0,400*total-len(x)))
  adjusted.append(dict(cue=c['key'],peak=float(abs(x).max()),gain=c['gain'],halfDeltaDb=c['halfDeltaDb'],frames=total,samples=len(x),sha256=c['source']))
 assert len(adjusted)==len([i for i in edits if i[:2]==k])
 print(k,adjusted,flush=True)
 assert sum(c['count'] for c in cs)==ep['frames']==len(voice)//400
 sf.write(A/f'{k}-voice.wav',voice,24000,subtype='FLOAT')
 for lang in ['ko','en']:
  (O/k/(lang+'.srt')).write_text(''.join(f"{i+1}\n{stamp(c['start'])} --> {stamp(c['start']+c['count'])}\n{c[lang]}\n\n" for i,c in enumerate(cs)),'utf8')
 save(Z/f'timeline-{k}.json',ep)
 film.label.cache_clear()
 for i in range(len(cs)):film.label(k,i)
 return adjusted
def process(keys,edits):
 backup(keys)
 records=read(Z/'retakes.json') if (Z/'retakes.json').exists() else {}
 for k in keys:
  if k in records:
   assert records[k]['final']==sha(O/k/'captioned.mp4')
   continue
  master.O=out2
  (out2/k).mkdir(exist_ok=True,parents=True)
  changes=revise(k,edits)
  assert list(shots())==read(Z/'capture.json')['job']['shots']
  with reserve('remix-'+k):sound(k)
  if not (out2/k/'captioned.mp4').exists():
   with reserve('encode-revised-'+k):master.movie(k)
  for variant in ['captioned.mp4','clean.mp4']:
   tmp=W/f'{k}-verified-{variant}'
   shutil.copy2(out2/k/variant,tmp)
   assert sha(tmp)==sha(out2/k/variant)
   os.replace(tmp,O/k/variant)
  with reserve('qa-revised-'+k):check.verify(k)
  parts=read(Z/'delivery.json');parts[k]=package(k);save(Z/'delivery.json',parts)
  records[k]=dict(first=sha(original/f'output/{k}/captioned.mp4'),changes=changes,final=parts[k]['hash'])
  save(Z/'retakes.json',records)
if __name__=='__main__':
 edits=selected();keys=sorted(set(v[:2] for v in edits)|{'07'})
 process(keys,edits)
 master.O=O
 listen()
