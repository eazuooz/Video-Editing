"""Silent reading room experiment. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks175
import guide175 as guide
import score175 as score
import seat175 as model


root=Q/'175'
plan=P/'drafts/175-pilot.json'
staged=('Seat175.shader','Seat175.cs','Scene175.cs','Pilot175.cs')
PLAN='743e275916c881b9fd3cee6e663ad2032df523d1dd1bd3cdd1630c3350538e6a'
MODEL='b946cebe96825887f4736cf558ab0c8e5a3c0e1fe3d431f11fb0167a859f1e69'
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
    assert tags[-1]=='#'+spec['game'].replace(' ','').replace('-','') and spec['game'] in title.split(' #')[0]
    file=P/spec['candidateFile']
    assert sha(file)==spec['study']=='0e8a6acd3df745401c8fca4c2a72bc19c6220a856f171cc822935b6450c140c9' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==175 and study['code']=='C52'
    assert spec['docs']==[study['primary'],*study['sourcesExtra']] and study['title']==title.split(' #')[0]
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='5pL7SVOtQM4'
    assert 175 in read(O/'status.json')['remaining'] and 175 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/175.json',O/'175/captioned.mp4',P.parent/'shorts-dev-claude/records/175.json',
        D.parents[1]/'shorts-dev-claude/v1/output/175/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'seat175.py')==experiment['source']
    assert sha(P/'test_seat175.py')==experiment['tests']
    assert model.report()==experiment['results']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C52-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C52.json')==ref['sources']['transcript']
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/175'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(175,spec,env)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        checks175.expected(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score175.py','native_square.py','checks175.py','guide175.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='C52',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(175,'seat175',prepare,score,guide,checks175,model)
