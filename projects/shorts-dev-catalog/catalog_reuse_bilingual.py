"""Carry over only the unchanged, hash-matched blind word records. The runner remeasures each take."""
from speech_review import *
def carry(n):
 assert 52<=n<=204 and n in scope
 x,h=locked(n);current=verify(n,h)
 base=Q/f'{n:03}';rev=read(base/'pilot.json')['revision']
 version,=[v for v in range(1,36) if (P/f'drafts/{n:03}-voice-{v}.json').exists() and sha(P/f'drafts/{n:03}-voice-{v}.json')==rev['priorPlan']]
 assert list(map(int,read(P/f'trials/{n:03}-voice-edit-{version}.json')['lines']))==rev['ids']
 assert rev['priorPlan']==sha(P/f'drafts/{n:03}-voice-{version}.json')
 prior=proofpath(n,rev['priorPlan']);assert sha(prior)==rev['firstVoice']
 new=sha(proofpath(n,h));assert new!=rev['firstVoice']
 old=base/('blind-'+rev['firstVoice'][:20]);root=base/('blind-'+new[:20])
 assert not (root/'voice.asr-review.json').exists()
 assert sha(old/'audit.json')==rev['audit']
 audit=read(old/'audit.json')
 assert audit['voice']==rev['firstVoice'] and audit['plan']==rev['priorPlan']
 assert audit['runner']==sha(R/'qwen3-tts/review_project_narration.py') and audit['model']==model.name
 prev=read(prior);assert prev['profile']==current['profile']
 assert all(sha(old/f)==v for f,v in audit['files'].items())
 old_lines=read(P/f'drafts/{n:03}-voice-{version}.json')['lines']
 edits=[l['id'] for l,r in zip(old_lines,x['lines'],strict=True) if l!=r]
 assert rev['ids']==edits
 changes=[i for i in edits if old_lines[i-1]['ko']!=x['lines'][i-1]['ko']]
 translated=[i for i in edits if i not in changes]
 for i in translated:
  left=old_lines[i-1];right=x['lines'][i-1]
  assert left['en']!=right['en'] and dict(left,en=right['en'])==right
 reused={}
 for left,right in zip(prev['items'],current['items'],strict=True):
  i=left['id'];assert i==right['id'] and left['shot']==right['shot']
  assert sha(A/f'{n:03}'/left['file'])==left['sha256']
  c=f'c{i:03}';path='asr/'+c+'.json';src=old/path;dst=root/path
  if i in changes:
   assert right['sha256']!=left['sha256'] and right['textSha']!=left['textSha']
   continue
  assert right==left and sha(src)==audit['files'][path]
  dat=read(src);assert dat['scene']==c and dat['audio_sha256']==left['sha256']
  dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():
   with dst.open('xb') as w:w.write(src.read_bytes())
  assert sha(dst)==sha(src)
  reused[c]=sha(src)
 assert len(reused)==len(current["items"])-len(changes)
 store(root/'reuse.json',dict(firstBlind=rev['audit'],plan=h,voice=new,unchanged=reused,newIds=changes,translated=translated))
 print('Reused',len(reused),'awaiting independent recognition',changes,new)
if __name__=='__main__':carry(int(sys.argv[1]))
