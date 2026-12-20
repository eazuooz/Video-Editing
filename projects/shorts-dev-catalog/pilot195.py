"""Silent original teddy swing study. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks195
import guide195 as guide
import score195 as score
import swing195 as model


root=Q/'195'
plan=P/'drafts/195-pilot.json'
staged=('Swing195.shader','Swing195.cs','Scene195.cs','Pilot195.cs')
PLAN='47909da4057432bdf81a4c5282a89a66582f674d3e8e56bed56d5c363d5c0078'
MODEL='62dbb7ce31cbe7b3dfd96e8bd9cb5c1f1d874f0862800f3b8037c055bc7405c3'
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
    assert sha(file)==spec['study']=='5a3c9b38faf03bd5cb7f5a1c8bcd408bcc75c191e5b171a3c63d8873fcb935af' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==195 and study['code']=='B40'
    assert study['title']==title.split(' #')[0] and spec['game'] in study['title']
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='3cn59jeI8Jg'
    assert 195 in read(O/'status.json')['remaining'] and 195 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/195.json',O/'195/captioned.mp4',P.parent/'shorts-dev-claude/records/195.json',
        D.parents[1]/'shorts-dev-claude/v1/output/195/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'swing195.py')==experiment['source']
    assert sha(P/'test_swing195.py')==experiment['tests']
    assert model.report()==experiment['results']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B40-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B40.json')==ref['sources']['transcript']
    assert all(cue.startswith(note+' · ') for cue,note in zip(spec['refmap']['B40'],ref['check'],strict=True))
    assert spec['docs']==[study['primary'],*study['sourcesExtra']]
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    assert not study['publicUseConfirmed'] and not study['gameTrialsComplete']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/195'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(195,spec,env)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==376
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        score.expected(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(score.payload(r,j==0),separators=(',',':'),allow_nan=False)+'\n'
                 for j,r in enumerate(rows)).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score195.py','native_square.py','checks195.py','guide195.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='B40',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(195,'swing195',prepare,score,guide,checks195,model)
