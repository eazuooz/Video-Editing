"""Commit this task's text/code only while preserving every unrelated index entry."""
from pathlib import Path
import argparse,json,os,subprocess,uuid
P=Path(__file__).resolve().parents[1];R=P.parents[1]
WORK=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');WORK.mkdir(parents=True,exist_ok=True)
def git(*args,env=None,data=None):
 r=subprocess.run(['git',*args],cwd=R,env=env,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError((r.stdout+r.stderr).decode('utf-8','replace')[-4500:])
 return r.stdout
def entries():return {p:m for m,p in (x.split(b'\t',1) for x in git('ls-files','--stage','-z').split(b'\0') if x)}
paths=[]
for directory, folders, files in os.walk(P,followlinks=False):
 folders[:]=[name for name in folders if name not in ['local','__pycache__','node_modules','.git']]
 for filename in files:
  path=Path(directory)/filename
  if path.relative_to(P).as_posix()=='production/wiki-article.ko.md':continue # Owned by the parent wiki task.
  if path.suffix in ['.md','.json','.py','.cs','.shader','.compute','.txt','.tsx','.ts','.cjs','.meta','.html']:paths.append(path.relative_to(R).as_posix())
head=git('rev-parse','HEAD').decode().strip();before=entries();data={p:(R/p).read_bytes() for p in paths}
env=os.environ.copy();env['GIT_INDEX_FILE']=str(WORK/('index-'+str(uuid.uuid4())))
git('read-tree',head,env=env)
for p,value in data.items():
 clean=value.replace(b'\r\n',b'\n')
 oid=git('hash-object','-w','--stdin',data=clean).decode().strip();git('update-index','--add','--cacheinfo',f'100644,{oid},{p}',env=env)
git('diff','--cached','--check',env=env)
if not git('diff','--cached','--name-only',env=env).strip():print('No owned changes to commit');raise SystemExit
assert entries()==before and git('rev-parse','HEAD').decode().strip()==head
assert all((R/p).read_bytes()==value for p,value in data.items())
ap=argparse.ArgumentParser();ap.add_argument('--message',default='Build shader lesson narration, visual edit, and review checks');args=ap.parse_args()
print(git('commit','-m',args.message,env=env).decode('utf-8','replace'))
commit=git('rev-parse','HEAD').decode().strip();git('reset','--quiet','HEAD','--',*paths)
after=entries();excluded={p.encode() for p in paths};assert {p:v for p,v in before.items() if p not in excluded}=={p:v for p,v in after.items() if p not in excluded}
branch=git('branch','--show-current').decode().strip();git('push','origin','HEAD:refs/heads/'+branch)
assert git('ls-remote','origin','refs/heads/'+branch).decode().split()[0]==commit
(WORK/'last-owned-commit.json').write_text(json.dumps({'commit':commit,'remoteVerified':True,'unrelatedIndexPreserved':True,'files':paths},indent=2),encoding='utf-8');print(commit)
