"""Local steering and neighbour comparisons in actual metres."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest, main
import checks129
import guide129 as guide
import score129 as score
import flock129

root = Q/'129'
plan = P/'drafts/129-pilot.json'
staged = ('Glide129.shader','Pilot129.cs','Glide129.cs','Scene129.cs')
PLAN = '984be29eeb29f19fbf941e82277ea1844fb1da7b5bacac9e62fc524d09a97741'
MODEL = 'b061971a2e416e8ebca1d1d2a897d4d095a9b32d676441ebf4ee3c659a01e3ff'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'flock129.py')==MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    study = read(lead)
    assert sha(lead)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==129 and study['code']=='B83'
    assert study['clip']==spec['clip']=='OhJL_GBl0hM'
    assert 129 in read(O/'status.json')['remaining'] and 129 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/129.json', O/'129/captioned.mp4', P.parent/'shorts-dev-claude/records/129.json',
        D.parents[1]/'shorts-dev-claude/v1/output/129/captioned.mp4'))
    pinned = study['experiment']
    assert MODEL==pinned['source'] and sha(P/'test_flock129.py')==pinned['tests']
    assert flock129.report()==pinned['results']
    assert sha(P/'queue.json')=='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'
    ref = study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B83-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B83.json')==ref['sources']['transcript']
    # The media file itself is outside this isolated experiment.
    evidence = D/'game'/spec['clip']/'evidence.json'
    assert sha(evidence)==study['evidence'] and read(evidence)['sha256']==study['source']
    sample = study['picture']
    assert sha(Q/sample['path'])==sample['sheet']
    env = inventory()
    demos = check(129,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==20 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name:sha(R/name) for name in names}
    assert list(assets.values())==['4f7822d23a65799c808f43f4c4352b8b43e73fa57c901746fdbd07c1ec23cf05',
                                    '61ae6478cadbe27a3ee93ac486a2086d9bbc5d4d9d056ad189904a987b45017e']
    props = [Path(p).relative_to(unity) for p in names if not p.endswith('.meta')]
    assert len(names)==2 and [p.name for p in props]==['Rock_3.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    assert set(score.VIEWS.values())==set(range(1,21))
    for row in rows:
        checks129.validate_pose(row)
        assert row==score.pose(row['id'],row['tick'])
        for language in ('ko','en'):
            assert all(guide.titles(row,language)) and len(guide.layout(row,language))==2
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=sha(lead),model=MODEL,assets=assets,driver=sha(Path(__file__)),
               font=sha(guide.FONT),support={k:sha(P/k) for k in ('score129.py','native_square.py','checks129.py','guide129.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},settings=digest(settings),
               score=digest(data),count=len(rows),source='B83',gameplayIncluded=False,
               gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(129,'glide129',prepare,score,guide,checks129,flock129)
