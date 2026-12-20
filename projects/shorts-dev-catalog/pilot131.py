"""Episode 131. Only an original greenhouse experiment, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks131 as checks
import guide131 as guide
import mosaic131 as model
import score131 as score

root=Q/'131'
plan=P/'drafts/131-pilot.json'
staged=('Garden131.shader','Pilot131.cs','Garden131.cs')
PLAN='b4167152d1206490a5aa172a219c300663cc695c2d5118226fd6a850786fb9fd'
MODEL='2087903b530ba0a2a8ae169f9ab778a516dc33a24e9cccf36dc1be33883534f0'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'mosaic131.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 131 in read(O/'status.json')['remaining'] and 131 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/131.json', O/'131/captioned.mp4', P.parent/'shorts-dev-claude/records/131.json',
        D.parents[1]/'shorts-dev-claude/v1/output/131/captioned.mp4'))
    spec=read(plan)
    study_file=P/spec['candidateFile']
    study=read(study_file)
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==131 and study['code']=='B85'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    ref=study['reference']
    assert ref['check']==spec['refmap']['B85']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B85-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B85.json')==ref['sources']['transcript']
    assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='iGOJ-Mflxbk' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/131'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_mosaic131.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    env=inventory()
    demos=check(131,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==18 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {l['id']:int(l['shot'][1:]) for l in spec['lines'] if l['shot'][0]=='D'}==score.VIEWS
    selection=spec['assetSelection']
    assets={name:sha(R/name) for name in selection['inputs']}
    assert assets==selection['sha256']
    assert all(d['assets']==selection['active'] for d in demos)
    props=[Path(p).relative_to(unity) for p in selection['active']]
    assert len(assets)==2 and [p.name for p in props]==['PlantPot_1_A.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings=''.join(p.as_posix()+'\n' for p in props).encode()
    rows=score.poses()
    assert set(score.KEYS)<={(r['id'],r['tick']) for r in rows}
    assert {r['id'] for r in rows}==set(score.VIEWS)
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    for row in rows:
        checks.validate_pose(row)
        checks.expected(row,experiment['results'])
        for lang in ('ko','en'):
            assert all(text for text,*_ in guide.layout(row,lang))
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=spec['study'],model=MODEL,queue=QUEUE,assets=assets,driver=sha(Path(__file__)),
             support={k:sha(P/k) for k in ('score131.py','native_square.py','checks131.py','guide131.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='B85',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(131,'garden131',prepare,score,guide,checks,model)
