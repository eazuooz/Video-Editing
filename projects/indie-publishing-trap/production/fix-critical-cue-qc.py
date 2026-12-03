"""Preserve the second encode, then align two financing-choice visual reveals."""
from pathlib import Path
import json, shutil
R=Path(__file__).resolve().parents[3]
P=R/'projects/indie-publishing-trap'; L=P/'production/local'
A=L/'revisions/critical-v2-cue-qc'
assert not A.exists(), 'Cue correction already applied'
paths=[]
for scene in ['20','21']:
    paths += list((L/'graphics').glob(f'indie-publishing-s{scene}*'))
paths += list((L/'edit').glob('indie-publishing-trap.*.mp4*'))
paths += [L/'edit/final-concat.txt', L/'edit/final-timeline.json']
for src in paths:
    src=src.resolve(); dst=(A/src.relative_to(L.resolve())).resolve()
    assert src.is_relative_to(L.resolve()) and dst.is_relative_to(A.resolve())
    assert src != L.resolve() and not dst.exists()
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.move(str(src),str(dst))
for src in [L/'visual-jobs.json',P/'planning/production-plan.json',L/'qa/technical-report.json',L/'qa/visual-frame-index.json']:
    dst=A/'inputs'/src.name; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
p=P/'planning/production-plan.json'; data=json.loads(p.read_text('utf8'))
changes={'21':[None,'콘솔 이식과','출시 뒤 가져갈 몫','몇 년 동안의 조건'],
         '20':[None,'직접 할 수 있는 부분','전체 수익 배분','구입하는 선택도']}
for row in data['chapters']:
    if row['id'] not in changes: continue
    row['visualMarkers']=changes[row['id']]
    assert all(s is None or s in ' '.join(row['lines']) for s in row['visualMarkers'])
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
print('Preserved second encode; corrected scenes20/21 cue timing without narration changes.')
