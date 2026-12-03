"""Preserve the first v2 encode and correct only the two inspected intro scenes."""
from pathlib import Path
import json,shutil
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local'
A=L/'revisions/critical-v2-before-qc'
assert not A.exists(),'QC correction already applied; do not move outputs again'
read=lambda p:json.loads(p.read_text('utf8'))
paths=list((L/'graphics').glob('indie-publishing-s01*'))+list((L/'graphics').glob('indie-publishing-s02*'))
paths+=list((L/'edit').glob('game-01*'))+list((L/'edit').glob('indie-publishing-trap.*.mp4*'))
paths+=[L/'edit/final-concat.txt',L/'edit/final-timeline.json',L/'critical-v2-delivery']
for src in paths:
 src=src.resolve();dst=(A/src.relative_to(L.resolve())).resolve()
 assert src.is_relative_to(L.resolve()) and dst.is_relative_to(A.resolve())
 assert src!=L.resolve() and not dst.exists()
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(src),str(dst))
for src in [L/'visual-jobs.json',P/'planning/production-plan.json',L/'qa/technical-report.json',L/'qa/visual-frame-index.json']:
 dst=A/'inputs'/src.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
p=P/'planning/production-plan.json';d=read(p);row=next(x for x in d['chapters'] if x['id']=='01')
row['moving']=['northend',4.5,8]
row['visualMarkers']=[None,'그럼에도 작은 팀이','그다음 매출이','계약에서 반드시']
assert all(x is None or x in ' '.join(row['lines']) for x in row['visualMarkers'])
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
print('Preserved initial v2; adjusted intro native range and reveal timing; anonymous anecdote uses money diagram.')
