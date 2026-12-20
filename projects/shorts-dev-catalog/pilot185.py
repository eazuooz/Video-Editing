"""Silent original two-island seed study. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks185
import guide185 as guide
import score185 as score
import seed185 as model


root=Q/'185'
plan=P/'drafts/185-pilot.json'
staged=('Seed185.shader','Seed185.cs','Scene185.cs','Pilot185.cs')
PLAN='25594ce563e957c5c3195fcd70cff9cf272f5261682df9b1ac6ac13c49531f01'
MODEL='062a058c6b179a6f8739e307c035e18f4d521d8329c5d8e8bc6f93ded6b53bc6'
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
    assert tags[-1]=='#'+spec['game'].replace(' ','')
    file=P/spec['candidateFile']
    assert sha(file)==spec['study']=='ab036b7788fd42d7fb75e0d68e3cc269c47325652ff030bf21aae07484ed2783' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==185 and study['code']=='C65'
    assert study['title']==title.split(' #')[0] and spec['game'] in study['title']
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='y8_tw5ahGeg'
    assert 185 in read(O/'status.json')['remaining'] and 185 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/185.json',O/'185/captioned.mp4',P.parent/'shorts-dev-claude/records/185.json',
        D.parents[1]/'shorts-dev-claude/v1/output/185/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'seed185.py')==experiment['source']
    assert sha(P/'test_seed185.py')==experiment['tests']
    assert model.report()==experiment['results']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C65-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C65.json')==ref['sources']['transcript']
    assert spec['docs']==[study['primary'],*study['sourcesExtra']]
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    assert not study['publicUseConfirmed'] and not study['gameTrialsComplete']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/185'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(185,spec,env)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==308
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        score.expected(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(score.payload(r,j==0),separators=(',',':'),allow_nan=False)+'\n'
                 for j,r in enumerate(rows)).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score185.py','native_square.py','checks185.py','guide185.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='C65',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(185,'seed185',prepare,score,guide,checks185,model)
