"""Silent original courier maze study. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks203
import guide203 as guide
import score203 as score
import flip203 as model


root=Q/'203'
plan=P/'drafts/203-pilot.json'
staged=('Flip203.shader','Flip203.cs','Scene203.cs','Pilot203.cs')
PLAN='2e41822f82bccfa4ec1e45371c1eedeb401781a7b26347533f64b8107ffe320a'
MODEL='f798cb304bbe62686293cf0aa4fc737595ccee2c672c9fe6e80ddb2ce9ff61bc'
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
    assert sha(file)==spec['study']=='42c2546b3ff40ae58aee15ea2810906d8695433b23bb79fb04aa8fdfefaa03ab' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==203 and study['code']=='C21'
    assert study['title']==title.split(' #')[0] and spec['game'] in study['title']
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='RsrK-rlS7XA'
    assert 203 in read(O/'status.json')['remaining'] and 203 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/203.json',O/'203/captioned.mp4',P.parent/'shorts-dev-claude/records/203.json',
        D.parents[1]/'shorts-dev-claude/v1/output/203/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'flip203.py')==experiment['source']
    assert sha(P/'test_flip203.py')==experiment['tests']
    assert model.report()==experiment['results']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C21-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C21.json')==ref['sources']['transcript']
    assert all(cue.startswith(note+' · ') for cue,note in zip(spec['refmap']['C21'],ref['check'],strict=True))
    assert spec['docs']==[study['primary'],*study['sourcesExtra']]
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    assert not study['publicUseConfirmed'] and not study['gameTrialsComplete']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/203'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    assert 'Halo Mods' in candidate['title']
    assert all(t['label']=='MOD' and 'MOD' in t['observe'] for t in spec['gameCandidates'].values())
    for shot,t in spec['gameCandidates'].items():
        assert t['overlay']=='every-frame'
        for lang in ('ko','en'):
            assert t['onScreen'][lang]==[r[0] for r in guide.game_layout(shot,lang)]
            assert 'MOD' in guide.titles(shot,lang)[0]
    env=inventory()
    demos=check(203,spec,env)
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
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})==352
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        checks203.geometry(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(score.payload(r,j==0),separators=(',',':'),allow_nan=False)+'\n'
                 for j,r in enumerate(rows)).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score203.py','native_square.py','checks203.py','guide203.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='C21',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(203,'flip203',prepare,score,guide,checks203,model)
