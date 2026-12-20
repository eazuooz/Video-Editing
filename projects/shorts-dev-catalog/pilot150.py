"""Episode 150. Only the original dry test stand, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks150 as checks
import guide150 as guide
import raft150 as model
import score150 as score

root=Q/'150'
plan=P/'drafts/150-pilot.json'
staged=('Dock150.shader','Pilot150.cs','Dock150.cs','Scene150.cs')
PLAN='3114b2bf07cd21765139150147048d8fad08f20c9f0e0550382495be83f6141b'
MODEL='93e17ac938ab8f0abb215014aefaeb353ada43cbb36e3113a726583cec442332'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'raft150.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 150 in read(O/'status.json')['remaining'] and 150 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/150.json', O/'150/captioned.mp4', P.parent/'shorts-dev-claude/records/150.json',
        D.parents[1]/'shorts-dev-claude/v1/output/150/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert title.count('#')==5 and len(title)<=100 and len(set(tags))==5
    assert all(len(t)>1 and t[0]=='#' for t in tags)
    assert tags[-1]=='#트레일메이커스' and title.split(' #')[0].endswith('흩어지지 않을까?') and title.count('트레일메이커스')==1
    assert {l['id']:l['shot'] for l in spec['lines'] if l['shot'][0]=='G'}=={
        1:'G1',2:'G1',57:'G2',58:'G2'}
    study_file=P/spec['candidateFile']
    assert sha(study_file)=='392c4ca7d5fa2088b0049b0a6677e6ab997ca16f63ec803196ebcdadce43f300'
    study=read(study_file)
    assert [study['primary'],*study['sourcesExtra']]==spec['docs'] and not study['framesReviewedInContinuity']
    assert len(spec['lines'])==58 and study['localReviewOnly'] and not study['finalCapture']
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['game']==spec['game']=='트레일메이커스'
    assert study['n']==spec['n']==150 and study['code']=='C18'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    ref=study['reference']
    assert ref['check']==spec['refmap']['C18']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C18-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C18.json')==ref['sources']['transcript']
    assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='KM7HdT3qD2E' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/150'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_raft150.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    assert len(model.CHAIN)==2 and len(model.TRIANGLE)==3
    env=inventory()
    demos=check(150,spec,env)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==327
    for row in rows:
        checks.validate_pose(row)
        checks.expected(row,experiment['results'])
        for lang in ('ko','en'):
            assert all(text for text,*_ in guide.layout(row,lang))
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=spec['study'],model=MODEL,queue=QUEUE,assets=assets,driver=sha(Path(__file__)),
             support={k:sha(P/k) for k in ('score150.py','native_square.py','checks150.py','guide150.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='C18',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(150,'raft150',prepare,score,guide,checks,model)
