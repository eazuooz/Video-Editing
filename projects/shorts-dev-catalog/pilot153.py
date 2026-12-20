"""Episode 153. Only the original paint test, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks153 as checks
import guide153 as guide
import cover153 as model
import score153 as score

root=Q/'153'
plan=P/'drafts/153-pilot.json'
staged=('Ink153.shader','Pilot153.cs','Ink153.cs','Scene153.cs')
PLAN='1e87a7e6e12fce950797da54c1c5dd73e5601e60ad114d16963d08d9b00251d3'
MODEL='2c2f242e7d09a856ecc3bed19120275a6de43417e820948811c4a6c4eaa17940'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'cover153.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 153 in read(O/'status.json')['remaining'] and 153 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/153.json', O/'153/captioned.mp4', P.parent/'shorts-dev-claude/records/153.json',
        D.parents[1]/'shorts-dev-claude/v1/output/153/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert title.count('#')==5 and len(title)<=100 and len(set(tags))==5
    assert all(len(t)>1 and t[0]=='#' for t in tags)
    assert tags[-1]=='#배틀그라운드모바일' and title.split(' #')[0].endswith('막게 됐을까?') and title.count('배틀그라운드 모바일')==1
    assert {l['id']:l['shot'] for l in spec['lines'] if l['shot'][0]=='G'}=={
        1:'G1',2:'G1',57:'G2',58:'G2'}
    study_file=P/spec['candidateFile']
    assert sha(study_file)=='51e9b2fcdccaf2291531b2ddedb3697a88d575b7ae8cf9b4e23df53370e9a92f'
    study=read(study_file)
    assert [study['primary'],*study['sourcesExtra']]==spec['docs'] and not study['framesReviewedInContinuity']
    assert len(spec['lines'])==58 and study['localReviewOnly'] and not study['finalCapture']
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['game']==spec['game']=='배틀그라운드 모바일'
    assert study['n']==spec['n']==153 and study['code']=='C23'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    ref=study['reference']
    assert ref['check']==spec['refmap']['C23']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C23-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C23.json')==ref['sources']['transcript']
    assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='qKF4twtK_lk' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/153'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_cover153.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    assert model.HZ==60 and model.END==48 and model.RADIUS==.05
    env=inventory()
    demos=check(153,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==18 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {l['id']:int(l['shot'][1:]) for l in spec['lines'] if l['shot'][0]=='D'}==score.VIEWS
    selection=spec['assetSelection']
    assets={name:sha(R/name) for name in selection['inputs']}
    assert assets==selection['sha256']
    assert all(d['assets']==selection['active'] for d in demos)
    props=[Path(p).relative_to(unity) for p in selection['active']]
    assert len(assets)==2 and [p.name for p in props]==['Barrel_1_1.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings=''.join(p.as_posix()+'\n' for p in props).encode()
    rows=score.poses()
    assert set(score.KEYS)<={(r['id'],r['tick']) for r in rows}
    assert {r['id'] for r in rows}==set(score.VIEWS)
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==220
    for row in rows:
        checks.validate_pose(row)
        checks.expected(row,experiment['results'])
        for lang in ('ko','en'):
            assert all(text for text,*_ in guide.layout(row,lang))
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=spec['study'],model=MODEL,queue=QUEUE,assets=assets,driver=sha(Path(__file__)),
             support={k:sha(P/k) for k in ('score153.py','native_square.py','checks153.py','guide153.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='C23',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(153,'cover153',prepare,score,guide,checks,model)
