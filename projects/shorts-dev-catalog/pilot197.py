"""Episode 197. Only the greenhouse and snowfield, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks197 as checks
import guide197 as guide
import gate197 as model
import score197 as score

root=Q/'197'
plan=P/'drafts/197-pilot.json'
staged=('Gate197.shader','Pilot197.cs','Gate197.cs','Scene197.cs')
PLAN='f19121b295229189264ee7e729110293b327084faff4a969258c6c6e82003c9c'
MODEL='39fdd23f9e8b265a6aa4df2e8014a93d32399f6bdb1b767a039419656797a9b0'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'gate197.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 197 in read(O/'status.json')['remaining'] and 197 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/197.json', O/'197/captioned.mp4', P.parent/'shorts-dev-claude/records/197.json',
        D.parents[1]/'shorts-dev-claude/v1/output/197/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert title.count('#')==5 and len(title)<=100 and len(set(tags))==5
    assert all(len(t)>1 and t[0]=='#' for t in tags)
    assert tags==['#게임개발','#포털','#렌더링','#카메라','#스플릿게이트']
    assert {l['id']:l['shot'] for l in spec['lines'] if l['shot'][0]=='G'}=={
        1:'G1',2:'G1',57:'G2',58:'G2'}
    study_file=P/spec['candidateFile']
    assert sha(study_file)=='f3372bc4db62cfc11a45171a6b01022ed48dd5482facb6440a92f34b0d07b536'
    study=read(study_file)
    assert [study['primary'],*study['sourcesExtra']]==spec['docs'] and not study['framesReviewedInContinuity']
    assert len(spec['lines'])==58 and study['localReviewOnly'] and not study['finalCapture']
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['game']==spec['game']=='스플릿게이트'
    assert title.split(' #')[0]==study['title']
    assert study['n']==spec['n']==197 and study['code']=='B56'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    for key,ref in [('B56',study['reference']),('C53',study['additionalReferences']['C53'])]:
        assert ref['check']==spec['refmap'][key]
        assert sha(root/'reference-survey.json')==ref['survey']
        assert sha(root/f'ref-{key}-64.jpg')==ref['sources']['sheet']
        assert sha(Q/f'reference/asr/{key}.json')==ref['sources']['transcript']
        assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='5uxK60FQJJE' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/197'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_gate197.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    assert model.HZ==60 and model.END==96 and model.HALF_LENGTH==60
    env=inventory()
    demos=check(197,spec,env)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==466
    ui=[]
    for row in rows:
        checks.validate_pose(row)
        checks.expected(row,experiment['results'])
        for lang in ('ko','en'):
            labels=guide.layout(row,lang)
            assert len(labels)==5 and all(text and font.size>=40 for text,x,y,font,c in labels)
            ui.append([[text,x,y,font.size,color] for text,x,y,font,color in labels])
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=spec['study'],model=MODEL,queue=QUEUE,assets=assets,driver=sha(Path(__file__)),
             support={k:sha(P/k) for k in ('score197.py','native_square.py','checks197.py','guide197.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='B56',
             gameplayIncluded=False,generatedAudio=False,
             references=['B56','C53'],markerCount=6,gateWidthsCm=[0,100,200],
             titles=digest(json.dumps(ui,ensure_ascii=False,sort_keys=True).encode()),
             gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(197,'gate197',prepare,score,guide,checks,model)
