"""Episode 143. Only an original synthetic tracing experiment, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks143 as checks
import guide143 as guide
import trace143 as model
import score143 as score

root=Q/'143'
plan=P/'drafts/143-pilot.json'
staged=('Scene143.shader','Pilot143.cs','Scene143.cs','Raster143.cs')
PLAN='bb5e5363d563020e22e4b755a4b99c8964c9a15b92d3a818a3dd3e8efea7923a'
MODEL='67e01b428cd7e6ab723eaa3bf18612db6e0252f8ab4aa3858ef2700330c0cb42'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'trace143.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 143 in read(O/'status.json')['remaining'] and 143 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/143.json', O/'143/captioned.mp4', P.parent/'shorts-dev-claude/records/143.json',
        D.parents[1]/'shorts-dev-claude/v1/output/143/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert title.count('#')==5 and len(title)<=100 and len(set(tags))==5
    assert all(len(t)>1 and t[0]=='#' for t in tags)
    assert tags[-1]=='#로블록스' and title.split(' #')[0].endswith('?')
    assert {l['id']:l['shot'] for l in spec['lines'] if l['shot'][0]=='G'}=={
        1:'G1',2:'G1',54:'G2',55:'G2'}
    study_file=P/spec['candidateFile']
    study=read(study_file)
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['game']==spec['game']=='로블록스'
    assert study['n']==spec['n']==143 and study['code']=='C07'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    assert spec['study']=='23ffc6b4f0e3d7f24f436823b7fb54b0e0114a51e7211310517994b6e7d96201'
    assert title.startswith(study['title']+' #')
    assert study['primary']==spec['citations'][0]['source']==spec['docs'][0]
    assert spec['docs'][1]==study['credit']['url']
    assert spec['citations'][0]['lines']==[9,10,11]
    ref=study['reference']
    assert ref['check']==spec['refmap']['C07']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C07-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C07.json')==ref['sources']['transcript']
    assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='Fdzr5QBFT84' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/143'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_trace143.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    assert checks.controlled()==spec['controlled']
    assert not experiment['results']['filmed'] and not experiment['results']['manualTracing']
    env=inventory()
    demos=check(143,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==17 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    for row in rows:
        checks.validate_pose(row)
        checks.expected(row,experiment['results'])
        for lang in ('ko','en'):
            assert all(text for text,*_ in guide.layout(row,lang))
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=spec['study'],model=MODEL,queue=QUEUE,assets=assets,driver=sha(Path(__file__)),
             support={k:sha(P/k) for k in ('score143.py','native_square.py','checks143.py','guide143.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='C07',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(143,'tracing143',prepare,score,guide,checks,model)
