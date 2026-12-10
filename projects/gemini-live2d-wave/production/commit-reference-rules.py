"""Commit only the reference analysis and its two additive policy paragraphs."""
from pathlib import Path
import json,os,subprocess,uuid
R=Path(__file__).resolve().parents[3];L=R/'projects/gemini-live2d-wave/production/local/git';L.mkdir(parents=True,exist_ok=True)
shared={'docs/VIDEO_VISUAL_STYLE.md':'### 2. 왼쪽 위 용어 칩과 정의 카드','docs/VIDEO_WORKFLOW.md':'## 4. 전체 제작 전에 작은 샘플로 실패 방지'}
owned=['projects/reference-video-20261210/research/reference-analysis.md','projects/reference-video-20261210/planning/rules-comparison.md','projects/gemini-live2d-wave/production/commit-reference-rules.py']
B='<!-- SCENE-DATA-HANDOFF-20261210-START -->';Z='<!-- SCENE-DATA-HANDOFF-20261210-END -->'
def git(*args,data=None,env=None):
 p=subprocess.run(['git',*args],cwd=R,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 if p.returncode:raise RuntimeError((p.stdout+p.stderr).decode('utf8','replace'))
 return p.stdout
def entries():return {p:m for m,p in (x.split(b'\t',1)for x in git('ls-files','--stage','-z').split(b'\0')if x)}
def put(p,b,env=None):
 oid=git('hash-object','-w','--stdin',data=b).decode().strip();git('update-index','--add','--cacheinfo',f'100644,{oid},{p}',env=env)
head=git('rev-parse','HEAD').decode().strip();before=entries();ownbytes={p:(R/p).read_bytes()for p in owned};snapshot={p:{'head':git('show','HEAD:'+p),'index':git('show',':'+p),'work':(R/p).read_bytes()}for p in shared}
def patch(p,b):
 w=snapshot[p]['work'].decode('utf8');section=w[w.index(B):w.index(Z)+len(Z)].replace('\r\n','\n');s=b.decode('utf8')
 if B in s:return (s[:s.index(B)]+section+s[s.index(Z)+len(Z):]).encode('utf8')
 assert s.count(shared[p])==1
 return s.replace(shared[p],section+'\n\n'+shared[p]).encode('utf8')
env=os.environ.copy();env['GIT_INDEX_FILE']=str(L/('rules-'+str(uuid.uuid4())));git('read-tree',head,env=env)
for p,b in ownbytes.items():put(p,b,env)
for p in shared:put(p,patch(p,snapshot[p]['head']),env)
git('diff','--cached','--check',env=env)
assert entries()==before and git('rev-parse','HEAD').decode().strip()==head
for p in shared:assert (R/p).read_bytes()==snapshot[p]['work']
for p in owned:assert (R/p).read_bytes()==ownbytes[p]
print(git('commit','-m','Add visible scene-data handoff rule from shader reference',env=env).decode('utf8','replace'),flush=True)
commit=git('rev-parse','HEAD').decode().strip();git('reset','--quiet','HEAD','--',*owned)
for p in shared:put(p,patch(p,snapshot[p]['index']))
after=entries();exclude={p.encode()for p in owned+list(shared)};assert {p:v for p,v in before.items()if p not in exclude}=={p:v for p,v in after.items()if p not in exclude}
branch=git('branch','--show-current').decode().strip();git('push','origin','HEAD:refs/heads/'+branch);assert git('ls-remote','origin','refs/heads/'+branch).decode().split()[0]==commit
(L/'reference-rules-commit.json').write_text(json.dumps({'commit':commit,'remoteVerified':True,'unrelatedIndexPreserved':True,'files':owned+list(shared)},ensure_ascii=False,indent=2),'utf8');print(commit,flush=True)
