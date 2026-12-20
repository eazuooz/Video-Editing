"""Episode 139. Only an original 3D ball and tray, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks139 as checks
import guide139 as guide
import catch139 as model
import score139 as score

root=Q/'139'
plan=P/'drafts/139-pilot.json'
staged=('Station139.shader','Pilot139.cs','Station139.cs','Trial139.cs')
PLAN='162f65a98e3ea4eb856d3022957c250640c4e1e41882dc065fa657efd32bcf67'
MODEL='f355fdca0e3559f929f8228cb04f055f399626316ff26ac52ff6f6c8d6c43e71'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'catch139.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 139 in read(O/'status.json')['remaining'] and 139 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/139.json', O/'139/captioned.mp4', P.parent/'shorts-dev-claude/records/139.json',
        D.parents[1]/'shorts-dev-claude/v1/output/139/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert title.count('#')==5 and len(title)<=100 and len(set(tags))==5
    assert all(len(t)>1 and t[0]=='#' for t in tags)
    assert tags[-1]=='#로켓리그' and title.split(' #')[0].endswith('지나갈까?')
    assert {l['id']:l['shot'] for l in spec['lines'] if l['shot'][0]=='G'}=={
        1:'G1',2:'G1',54:'G2',55:'G2'}
    study_file=P/spec['candidateFile']
    study=read(study_file)
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['game']==spec['game']=='로켓 리그'
    assert study['n']==spec['n']==139 and study['code']=='C02'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    assert spec['study']=='fd3a9251b0da968c9ecf359585e40bac7a7eda4c23be515f66e33499e716ed82'
    assert title.startswith(study['title']+' #')
    assert study['primary']==spec['citations'][0]['source']==spec['docs'][0]
    assert spec['docs'][1]==study['credit']['url']
    assert spec['citations'][0]['lines']==[21,22,23,42,43]
    ref=study['reference']
    assert ref['check']==spec['refmap']['C02']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C02-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C02.json')==ref['sources']['transcript']
    assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='iC1cXc97fzM' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/139'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_catch139.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    env=inventory()
    demos=check(139,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==17 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {l['id']:int(l['shot'][1:]) for l in spec['lines'] if l['shot'][0]=='D'}==score.VIEWS
    selection=spec['assetSelection']
    assets={name:sha(R/name) for name in selection['inputs']}
    assert assets==selection['sha256']
    assert all(d['assets']==selection['active'] for d in demos)
    props=[Path(p).relative_to(unity) for p in selection['active']]
    assert len(assets)==2 and [p.name for p in props]==['Cone_1.fbx']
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
             support={k:sha(P/k) for k in ('score139.py','native_square.py','checks139.py','guide139.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='C02',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(139,'station139',prepare,score,guide,checks,model)
