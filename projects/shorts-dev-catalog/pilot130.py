"""CPU check and guarded Unity pilot for the delayed-tap table."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest, main
import checks130
import guide130 as guide
import score130 as score
import remote130 as model

plan = P/'drafts/130-pilot.json'
root = Q/'130'
staged = ('Table130.shader','Table130.cs','Scene130.cs','Pilot130.cs')
PLAN = '7ec17fb0069c3b735fd8b750def85891007dc9afcff50550b9d20a3425b45d13'
STUDY = '985bbfeff9889a27fd1d4d918e96fe91aac57f191db4659a0667e9ba0336d94b'
QUEUE = 'f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'
NATIVE = '943026b5e09f93f340bc62e04a2891aa2247bb6a3399b68739cac18fca753fe3'
PILLAR = 'a856efa8da348196a5f6df46f642e5b9aae666378ef7ec79c39bc9d61e261213'
META = '8e0819d3a14e0ad64a2a0a06a88e0676763a69064a739e2bd88212e43676c7f9'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'queue.json')==QUEUE and sha(P/'native_square.py')==NATIVE
    spec = read(plan)
    lead = P/spec['candidateFile']
    assert sha(lead)==spec['study']==STUDY and spec['status']=='draft'
    study = read(lead)
    assert spec['n']==study['n']==130 and study['code']=='B84' and study['game']==spec['game']
    assert study['clip']==spec['clip']=='Igctvn6Lfks'
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'].startswith('G')}
    assert not study['selected'] and not study['publicUseConfirmed'] and not study['gameTrialsComplete']
    assert all(c['clip']==study['clip'] and c['confirmed'] is False and c['observe'].strip()
               for c in spec['gameCandidates'].values())
    assert 130 in read(O/'status.json')['remaining'] and 130 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/130.json', O/'130/captioned.mp4', P.parent/'shorts-dev-claude/records/130.json',
        D.parents[1]/'shorts-dev-claude/v1/output/130/captioned.mp4'))
    ref = study['reference']
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B84-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B84.json')==ref['sources']['transcript']
    assert sha(D/'game'/study['query'])==study['querySha']
    assert sha(Q/'leads/130'/(spec['clip']+'.json'))==study['lead']
    evidence = study['experiment']
    assert sha(P/'remote130.py')==evidence['source'] and sha(P/'test_remote130.py')==evidence['tests']
    assert model.report()==evidence['results']
    env = inventory()
    demos = check(130,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==18 and len(spec['lines'])==60
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    prop,meta = spec['assetSelection']['inputs']
    assert [prop]==spec['assetSelection']['active'] and meta==prop+'.meta'
    assert all(d['inputsFound'] and d['engine']=='Unity' and d['assets']==[prop] for d in demos)
    assets = {prop:sha(R/prop),meta:sha(R/meta)}
    assert assets=={prop:PILLAR,meta:META}
    path = Path(prop).relative_to(unity)
    assert path.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') and path.name=='LightPillarC_1.fbx'
    settings = (path.as_posix()+'\n').encode()
    rows = score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    assert set(score.VIEWS.values())==set(range(1,19))
    for row in rows:
        checks130.validate_pose(row)
        for lang in ('ko','en'):
            assert len(guide.layout(row,lang))==2
    data = ''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg = dict(plan=PLAN,study=STUDY,model=evidence['source'],assets=assets,driver=sha(Path(__file__)),
               font=sha(guide.FONT),support={k:sha(P/k) for k in ('score130.py','native_square.py',
                                     'checks130.py','guide130.py','test_remote130.py','test_pilot130.py')},
               engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},settings=digest(settings),
               score=digest(data),count=len(rows),source='B84',gameplayIncluded=False,
               gameAndReferenceMediaRehashed=False,gameSelected=False,gameInternals=False,measuredNetwork=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(130,'tap130',prepare,score,guide,checks130,model)
