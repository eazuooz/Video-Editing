"""Star counter experiment. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks170
import guide170 as guide
import score170 as score
import carry170 as model


root=Q/'170'
plan=P/'drafts/170-pilot.json'
staged=('Sorter170.shader','Sorter170.cs','Scene170.cs','Pilot170.cs')
PLAN='0686823ca94addd43906164fb40f53ca0ea83bffa6b64a3b5b28cf411cb5276c'
MODEL='6f906565ac947bb8e48e2cbb05a269916a7bac6ef8504c734893dbdc81305e3b'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'
BOX=('bc798a77ada83031ae2b27460b329a6d90efc3fcbb6f8ddb24629164c870d680',
     '02356f4f1f0ae63c1bae1a3ea1586b109ff398d35816d491fe3747f02415922f')


def prepare():
    if not __debug__:
        raise RuntimeError('Use the checked catalog interpreter')
    assert sha(plan)==PLAN and sha(P/'queue.json')==QUEUE
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert len(title)<=100 and title.count('#')==5 and len(set(tags))==5
    assert all(t.startswith('#') and len(t)>1 for t in tags)
    assert tags[-1]=='#'+spec['game'].replace(' ','') and title.split(' #')[0].endswith('?')
    file=P/spec['candidateFile']
    assert sha(file)==spec['study']=='710689a06cd1bce6fd18b8d908dacf465990975c761ca8933fefc45eead97e4c' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==170 and study['code']=='C45'
    assert study['title']==title.split(' #')[0]
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='HGmyQS09VGQ'
    assert 170 in read(O/'status.json')['remaining'] and 170 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/170.json',O/'170/captioned.mp4',P.parent/'shorts-dev-claude/records/170.json',
        D.parents[1]/'shorts-dev-claude/v1/output/170/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'carry170.py')==experiment['source']
    assert sha(P/'test_carry170.py')==experiment['tests']
    assert model.report()==experiment['results']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C45-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C45.json')==ref['sources']['transcript']
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/170'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(170,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    names=spec['assetSelection']['inputs']
    assert len(names)==2 and names[1]==names[0]+'.meta'
    assets={k:sha(R/k) for k in names}
    assert tuple(assets.values())==BOX
    assert len(demos)==18 and all(d['inputsFound'] and d['engine']=='Unity'
                                 and d['assets']==[names[0]] for d in demos)
    prop=Path(names[0]).relative_to(unity)
    assert prop.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') and prop.name=='Box_1.fbx'
    settings=(prop.as_posix()+'\n').encode()
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    assert {r['id']:r['shot'] for r in spec['lines'] if r['shot'].startswith('G')}=={
        1:'G1',2:'G1',57:'G2',58:'G2'}
    rows=score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=400
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        checks170.expected(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score170.py','native_square.py','checks170.py','guide170.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='C45',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(170,'sorter170',prepare,score,guide,checks170,model)
