"""Indoor and outdoor pedestrian comparisons in actual metres."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest, main
import checks128
import guide128 as guide
import score128 as score
import aisle128

root = Q/'128'
plan = P/'drafts/128-pilot.json'
staged = ('Walk128.shader','Pilot128.cs','Walk128.cs','Scene128.cs')
PLAN = 'ed3aabc10d130cca170474d49a19b3c358376c2d68f0cf4196867432742b4504'
MODEL = '850e51e3e20d5831199308e748a36cf17df713fb56b7167f4b4ba1c3f88fdd9b'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'aisle128.py')==MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert sha(lead)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==128 and study['code']=='B82'
    assert study['id']==spec['clip']=='Co0KPUs1ASo'
    assert 128 in read(O/'status.json')['remaining'] and 128 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/128.json', O/'128/captioned.mp4', P.parent/'shorts-dev-claude/records/128.json',
        D.parents[1]/'shorts-dev-claude/v1/output/128/captioned.mp4'))
    pinned = study['hashes']
    assert MODEL==pinned['model'] and sha(P/'test_aisle128.py')==pinned['tests']
    assert aisle128.report()==study['testDesign']
    assert sha(P/'queue.json')==study['queueCheck']['queue']
    ref = study['referenceStudy']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B82-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B82.json')==ref['sources']['transcript']
    # The media file itself is outside this isolated experiment.
    evidence = D/'game'/spec['clip']/'evidence.json'
    assert sha(evidence)==pinned['media'] and read(evidence)['sha256']==pinned['file']
    for sample in study['sampledEvidence']:
        target=Q/sample['path']
        assert sha(target)==sample['sha256'] and sha(target.with_suffix('.jpg'))==sample['sheet']
    env = inventory()
    demos = check(128,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==21 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name:sha(R/name) for name in names}
    assert assets==pinned['assets']
    props = [Path(p).relative_to(unity) for p in names if not p.endswith('.meta')]
    assert len(names)==2 and [p.name for p in props]==['Bench_4_A.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    assert set(score.VIEWS.values())==set(range(1,22))
    for row in rows:
        checks128.validate_pose(row)
        assert row==score.pose(row['id'],row['tick'])
        for language in ('ko','en'):
            assert all(guide.titles(row,language))
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=MODEL,assets=assets,driver=sha(Path(__file__)),
               font=sha(guide.FONT),support={k:sha(P/k) for k in ('score128.py','native_square.py','checks128.py','guide128.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},settings=digest(settings),
               score=digest(data),count=len(rows),source='B82',gameplayIncluded=False,
               gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(128,'walk128',prepare,score,guide,checks128,aisle128)
