"""Commit this selected project using an isolated index; keep other staging intact."""
from pathlib import Path
import json,os,re,subprocess,uuid
R=Path(__file__).resolve().parents[3];P=R/'projects/gemini-live2d-wave';L=P/'production/local/git';L.mkdir(parents=True,exist_ok=True)
KEY='geminiLive2dWave20261210';ID='S-GEMINI-LIVE2D'
ROOTS=['projects/gemini-live2d-wave']
SHARED=['shared/publishing/video-production-control.json','shared/publishing/video-worklist.json','docs/VIDEO_WORKLIST.md','.gitignore','shared/git-essential-images.json']
THUMB='projects/gemini-live2d-wave/publishing/thumbnail-v1.png'
def git(*args,data=None,env=None):
 p=subprocess.run(['git',*args],cwd=R,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 if p.returncode:raise RuntimeError((args,p.stderr.decode('utf8','replace')))
 return p.stdout
def read(p):return json.loads(p.read_text('utf8'))
def upsert(s,k,v):
 decoder=json.JSONDecoder();pos=s.index('{')+1;found=None
 while True:
  while s[pos].isspace() or s[pos]==',':pos+=1
  if s[pos]=='}':break
  key,pos=decoder.raw_decode(s,pos)
  while s[pos].isspace() or s[pos]==':':pos+=1
  start=pos;_,pos=decoder.raw_decode(s,pos)
  if key==k:found=(start,pos);break
 rendered=json.dumps(v,ensure_ascii=False,indent=2).replace('\n','\n  ')
 if found:return s[:found[0]]+rendered+s[found[1]:]
 at=s.index('{')+1;return s[:at]+'\n  '+json.dumps(k)+': '+rendered+','+s[at:]
def clean(v):
 v=json.loads(json.dumps(v));v.pop(KEY,None)
 if 'rows' in v:v['rows']=[r for r in v['rows'] if r['id']!=ID];v['workOrder']=[x for x in v['workOrder'] if x!=ID]
 return v
scope=read(P/'production/worklist-scope.json');row=read(P/'production/worklist-row.json')
def patch(path,b):
 s=b.decode('utf8')
 if path=='.gitignore':
  line='!/'+THUMB
  return (s if line in s.splitlines() else s.rstrip('\r\n')+'\n'+line+'\n').encode('utf8')
 if path=='shared/git-essential-images.json':
  old=json.loads(s);entry=read(P/'publishing/thumbnail-manifest.json')
  entries=[x for x in old['entries'] if x['path']!=THUMB]+[entry]
  result=upsert(s,'entries',entries)
  check=json.loads(result);check['entries']=[x for x in check['entries'] if x['path']!=THUMB]
  original=json.loads(s);original['entries']=[x for x in original['entries'] if x['path']!=THUMB]
  assert check==original
  return result.encode('utf8')
 if path.endswith('.md'):
  begin='<!-- GEMINI-LIVE2D-20261210-START -->';end='<!-- GEMINI-LIVE2D-20261210-END -->'
  section=f"{begin}\n## 2026-12-10 선택 제작: AI 아바타 공개 시연\n\n| 영상 | 제작 | 검수 | 플랫폼 |\n|---|---|---|---|\n| {ID} · {row['title']} | {row['productionStatus']} | {row['reviewStatus']} | {row['platformStatus']} |\n\n- [대본·장면 구성](../projects/gemini-live2d-wave/production/plan.json) · [검수 기록](../projects/gemini-live2d-wave/production/review-ledger.json) · [진행 상태](../projects/gemini-live2d-wave/production/checkpoint.json)\n{end}"
  if begin in s:s=s[:s.index(begin)]+section+s[s.index(end)+len(end):]
  else:s+='\n'+section+'\n'
  return s.encode('utf8')
 old=json.loads(s);s=upsert(s,KEY,scope)
 if path.endswith('video-worklist.json'):
  current=json.loads(s);rows=current['rows'];rows=[row if r['id']==ID else r for r in rows]
  if not any(r['id']==ID for r in rows):rows.append(row)
  order=current['workOrder'];order=order if ID in order else order+[ID]
  s=upsert(upsert(s,'rows',rows),'workOrder',order)
 assert clean(json.loads(s))==clean(old)
 return s.encode('utf8')
def entries():return {p:m for m,p in (x.split(b'\t',1) for x in git('ls-files','--stage','-z').split(b'\0') if x)}
def put(path,b,env=None):
 oid=git('hash-object','-w','--stdin',data=b).decode().strip();git('update-index','--add','--cacheinfo',f'100644,{oid},{path}',env=env)
head=git('rev-parse','HEAD').decode().strip();before=entries()
own=sorted({p.decode() for p in (git('ls-files','-z','--',*ROOTS)+git('ls-files','--others','--exclude-standard','-z','--',*ROOTS)).split(b'\0') if p and b'/local/' not in p and b'__pycache__' not in p})
for p in own:assert (R/p).stat().st_size<(2000000 if p==THUMB else 500000) and (Path(p).suffix not in ['.mp4','.wav','.mp3','.jpg','.png'] or p==THUMB),p
snapshot={p:{'head':git('show','HEAD:'+p),'index':git('show',':'+p),'work':(R/p).read_bytes()} for p in SHARED};prepared={p:{k:patch(p,b) for k,b in x.items()} for p,x in snapshot.items()}
env=os.environ.copy();env['GIT_INDEX_FILE']=str(L/('index-'+str(uuid.uuid4())));git('read-tree',head,env=env);git('add','--',*own,env=env)
for p in SHARED:put(p,prepared[p]['head'],env)
git('diff','--cached','--check',env=env)
changes={p.decode() for p in git('diff','--cached','--name-only','-z',env=env).split(b'\0') if p};assert changes<=set(own+SHARED)
if not changes:print('No selected change');raise SystemExit
assert before==entries() and git('rev-parse','HEAD').decode().strip()==head
for p in SHARED:assert (R/p).read_bytes()==snapshot[p]['work']
for p in SHARED:(L/(Path(p).name+'.index-before')).write_bytes(snapshot[p]['index']);(R/p).write_bytes(prepared[p]['work'])
stage=read(P/'production/checkpoint.json')['stage'];print(git('commit','-m','Build native FHD AI avatar video: '+stage,env=env).decode('utf8','replace'))
commit=git('rev-parse','HEAD').decode().strip();git('reset','--quiet','HEAD','--',*own)
for p in SHARED:put(p,prepared[p]['index'])
excluded={p.encode() for p in own+SHARED};after=entries();assert {p:v for p,v in before.items() if p not in excluded}=={p:v for p,v in after.items() if p not in excluded}
branch=git('branch','--show-current').decode().strip();assert branch.startswith('codex/')
print(git('push','origin','HEAD:refs/heads/'+branch).decode('utf8','replace'));remote=git('ls-remote','origin','refs/heads/'+branch).decode().split()[0];assert remote==commit
(L/'commit-receipt.json').write_text(json.dumps({'commit':commit,'remoteVerified':True,'files':sorted(changes),'unrelatedStagingPreserved':True},indent=2),'utf8')
print(commit)
