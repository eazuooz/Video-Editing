"""Episode 201. Independent warehouse, guard, wall and air tests. Game footage still pending."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks201 as checks
import guide201 as guide
import aisle201 as model
import score201 as score

root=Q/'201'
plan=P/'drafts/201-pilot.json'
staged=('Aisle201.shader','Pilot201.cs','Aisle201.cs','Scene201.cs')
PLAN='18063cb7850101a90c022116550e2c4c3888ec66b771b7d6e2ee70dbff2da0f9'
MODEL='53aad2c35f108680ffde28c0e3dd85f289c3eab8ec3cceba3d44a0ce0ff2f614'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'aisle201.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 201 in read(O/'status.json')['remaining'] and 201 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/201.json', O/'201/captioned.mp4', P.parent/'shorts-dev-claude/records/201.json',
        D.parents[1]/'shorts-dev-claude/v1/output/201/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert title.count('#')==5 and len(title)<=100 and len(set(tags))==5
    assert all(len(t)>1 and t[0]=='#' for t in tags)
    assert tags==['#게임개발','#길찾기','#충돌판정','#일꾼','#에이지오브엠파이어2']
    assert {l['id']:l['shot'] for l in spec['lines'] if l['shot'][0]=='G'}=={
        1:'G1',2:'G1',57:'G2',58:'G2'}
    study_file=P/spec['candidateFile']
    assert sha(study_file)=='b20005b1591dba5a9c0811674fe50c0420f9943d0a3db7df9a5840a62a8ebce0'
    study=read(study_file)
    assert [study['primary'],*study['sourcesExtra']]==spec['docs'] and not study['framesReviewedInContinuity']
    assert len(spec['lines'])==58 and study['localReviewOnly'] and not study['finalCapture']
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['game']==spec['game']=='에이지 오브 엠파이어 2'
    assert title.split(' #')[0]==study['title']
    assert study['n']==spec['n']==201 and study['code']=='C11'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    assert list(spec['refmap'])==['C11']
    for key,ref in [('C11',study['reference'])]:
        assert ref['check']==spec['refmap'][key]
        assert sha(root/'reference-survey.json')==ref['survey']
        assert sha(root/f'ref-{key}-64.jpg')==ref['sources']['sheet']
        assert sha(Q/f'reference/asr/{key}.json')==ref['sources']['transcript']
        assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='MtltCi7U5vM' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/201'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_aisle201.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    assert model.HZ==60 and model.END==188 and model.RADIUS==14 and model.HALF==20
    env=inventory()
    demos=check(201,spec,env)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==499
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
             support={k:sha(P/k) for k in ('score201.py','native_square.py','checks201.py','guide201.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='C11',
             gameplayIncluded=False,generatedAudio=False,
             references=['C11'],diameterCm=70,aisleWidthCm=100,scale=score.SCALE,
             titles=digest(json.dumps(ui,ensure_ascii=False,sort_keys=True).encode()),
             gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(201,'aisle201',prepare,score,guide,checks,model)
