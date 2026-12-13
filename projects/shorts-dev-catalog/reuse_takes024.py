"""Carry over only the unchanged, hash-matched blind word records. The runner remeasures each take."""
from speech_review import *
def carry():
 x,h=locked(24);current=verify(24,h)
 base=Q/'024';rev=read(base/'pilot.json')['revision']
 from revise024 import edits,pickup,take3
 ids={1:list(edits),2:list(pickup),3:list(take3)}
 version,=[k for k in ids if ids[k]==rev['ids'] and (P/f'drafts/024-voice-{k}.json').is_file() and sha(P/f'drafts/024-voice-{k}.json')==rev['priorPlan']]
 assert rev['priorPlan']==sha(P/f'drafts/024-voice-{version}.json')
 prior=proofpath(24,rev['priorPlan']);assert sha(prior)==rev['firstVoice']
 new=sha(proofpath(24,h));assert new!=rev['firstVoice']
 old=base/('blind-'+rev['firstVoice'][:20]);root=base/('blind-'+new[:20])
 assert not (root/'voice.asr-review.json').exists()
 assert sha(old/'audit.json')==rev['audit']
 audit=read(old/'audit.json')
 assert audit['voice']==rev['firstVoice'] and audit['plan']==rev['priorPlan']
 assert audit['runner']==sha(R/'qwen3-tts/review_project_narration.py') and audit['model']==model.name
 prev=read(prior);assert prev['profile']==current['profile']
 assert all(sha(old/f)==v for f,v in audit['files'].items())
 reused={}
 for left,right in zip(prev['items'],current['items'],strict=True):
  i=left['id'];assert i==right['id'] and left['shot']==right['shot']
  assert sha(A/'024'/left['file'])==left['sha256']
  c=f'c{i:03}';path='asr/'+c+'.json';src=old/path;dst=root/path
  if i in rev['ids']:
   assert right['sha256']!=left['sha256'] and right['textSha']!=left['textSha']
   continue
  assert right==left and sha(src)==audit['files'][path]
  dat=read(src);assert dat['scene']==c and dat['audio_sha256']==left['sha256']
  dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():
   with dst.open('xb') as w:w.write(src.read_bytes())
  assert sha(dst)==sha(src)
  reused[c]=sha(src)
 assert len(reused)==34-len(rev["ids"])
 store(root/'reuse.json',dict(firstBlind=rev['audit'],plan=h,voice=new,unchanged=reused,newIds=rev['ids']))
 print('Reused',len(reused),'awaiting independent recognition',rev['ids'],new)
if __name__=='__main__':carry()
