"""Episode 189. Only the original electrical switch bench, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks189 as checks
import guide189 as guide
import pulse189 as model
import score189 as score

root=Q/'189'
plan=P/'drafts/189-pilot.json'
staged=('Pulse189.shader','Pilot189.cs','Pulse189.cs','Scene189.cs')
PLAN='65b718c46d2e856f54029781ff656a01f6a419ba95374937cefff26c85ee57b4'
MODEL='a67421fa79ef2d180b8b865ae0c0d7aa5ee77c21c82adc50751614ae514e1795'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'pulse189.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 189 in read(O/'status.json')['remaining'] and 189 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/189.json', O/'189/captioned.mp4', P.parent/'shorts-dev-claude/records/189.json',
        D.parents[1]/'shorts-dev-claude/v1/output/189/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert title.count('#')==5 and len(title)<=100 and len(set(tags))==5
    assert all(len(t)>1 and t[0]=='#' for t in tags)
    assert tags==['#게임개발','#체력회복','#게임디자인','#반격','#블러드본']
    assert {l['id']:l['shot'] for l in spec['lines'] if l['shot'][0]=='G'}=={
        1:'G1',2:'G1',57:'G2',58:'G2'}
    study_file=P/spec['candidateFile']
    assert sha(study_file)=='fe674259e67ab02f841765fe9dbb9e82427152eac4e42b1308cc6b068e2b1738'
    study=read(study_file)
    assert [study['primary'],*study['sourcesExtra']]==spec['docs'] and not study['framesReviewedInContinuity']
    assert len(spec['lines'])==58 and study['localReviewOnly'] and not study['finalCapture']
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['game']==spec['game']=='블러드본'
    assert title.split(' #')[0]==study['title']
    assert study['n']==spec['n']==189 and study['code']=='A23'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    ref=study['reference']
    assert ref['check']==spec['refmap']['A23']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-A23-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/A23.json')==ref['sources']['transcript']
    assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='8LWxSPf2GLk' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/189'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_pulse189.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    assert model.HZ==model.WINDOW==60 and model.END==120 and model.LOSS==2
    env=inventory()
    demos=check(189,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==18 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {l['id']:int(l['shot'][1:]) for l in spec['lines'] if l['shot'][0]=='D'}==score.VIEWS
    selection=spec['assetSelection']
    assets={name:sha(R/name) for name in selection['inputs']}
    assert assets==selection['sha256']
    assert all(d['assets']==selection['active'] for d in demos)
    props=[Path(p).relative_to(unity) for p in selection['active']]
    assert len(assets)==2 and [p.name for p in props]==['Box_1.fbx']
    assert all(p.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for p in props)
    settings=''.join(p.as_posix()+'\n' for p in props).encode()
    rows=score.poses()
    assert set(score.KEYS)<={(r['id'],r['tick']) for r in rows}
    assert {r['id'] for r in rows}==set(score.VIEWS)
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==632
    for row in rows:
        checks.validate_pose(row)
        checks.expected(row,experiment['results'])
        for lang in ('ko','en'):
            assert all(text for text,*_ in guide.layout(row,lang))
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=spec['study'],model=MODEL,queue=QUEUE,assets=assets,driver=sha(Path(__file__)),
             support={k:sha(P/k) for k in ('score189.py','native_square.py','checks189.py','guide189.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='A23',
             gameplayIncluded=False,generatedAudio=False,
             extraTrial=dict(cap=1,lowerOnly=[9],both=[10,11,12],modelGain=2),
             gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(189,'pulse189',prepare,score,guide,checks,model)
