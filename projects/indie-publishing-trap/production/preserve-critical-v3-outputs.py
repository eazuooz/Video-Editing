"""Move superseded local intermediates; preserve byte-identical render receipts."""
from pathlib import Path
import hashlib,json,shutil
P=Path(__file__).resolve().parents[1];R=P.parents[1];L=P/'production/local';G=L/'graphics';M=R/'motion-canvas/src/projects/indie-publishing-trap'
A=L/'revisions/before-critical-v3/render-input-change';A.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def move(p):
 assert p.resolve().is_relative_to(L.resolve())
 target=A/p.relative_to(L);assert target.resolve().is_relative_to(A.resolve())
 assert not target.exists(),target
 target.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(p),str(target))
jobs=read(L/'visual-jobs.json');assert jobs['measured']
report={'retained':[],'archived':[],'masterVersion':'critical-v3'}
for j in jobs['jobs']:
 output=G/(j['name']+'.mp4');receipt=output.with_suffix('.mp4.json')
 signature={'job':j,'scene':sha(M/f"s{j['id']}.tsx"),'visuals':sha(M/'visuals.tsx'),'renderer':sha(P/'production/render-measured.cjs')}
 if output.exists() and receipt.exists() and read(receipt)['inputs']==signature and read(receipt)['sha256']==sha(output):
  report['retained'].append(j['id']);continue
 for f in G.glob(j['name']+'*'):
  if f.is_file() and (f.name==j['name']+'.mp4' or f.name==j['name']+'.mp4.json' or f.name.startswith(j['name']+'-')):move(f)
 report['archived'].append(j['id'])
# Native footage, branding and membership have independent unchanged receipts.
# Their inputs are checked again by finish-video.py cuts.
for name in ['final-mix.m4a','final-mix.wav','narration-stem.wav','indie-publishing-trap.clean.mp4','indie-publishing-trap.captioned.mp4']:
 for suffix in ['', '.json']:
  f=L/'edit'/(name+suffix)
  if f.exists():move(f)
(A/'receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False),flush=True)
