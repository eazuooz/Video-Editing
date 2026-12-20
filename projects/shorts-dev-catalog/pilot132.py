"""Silent original training arena. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks132
import guide132 as guide
import score132 as score
import turns132 as model


root=Q/'132'
plan=P/'drafts/132-pilot.json'
staged=('Ring132.shader','Canvas132.cs','Drill132.cs','Pilot132.cs')
PLAN='79d6567671315d0998eb7d56216ad63b0e117701800ffa6139ce0022f02b1c79'
MODEL='b4286c5a8cb0dfb6c0ec29f4981aaf3ce6499a27525cd9598386f5bab25c4fc1'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'
PILLAR=('a856efa8da348196a5f6df46f642e5b9aae666378ef7ec79c39bc9d61e261213',
        '8e0819d3a14e0ad64a2a0a06a88e0676763a69064a739e2bd88212e43676c7f9')


def prepare():
    if not __debug__:
        raise RuntimeError('Use the checked catalog interpreter')
    assert sha(plan)==PLAN and sha(P/'queue.json')==QUEUE
    spec=read(plan)
    file=P/spec['candidateFile']
    assert sha(file)==spec['study'] and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==132 and study['code']=='B86'
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='4QpGoxefmVw'
    assert 132 in read(O/'status.json')['remaining'] and 132 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/132.json',O/'132/captioned.mp4',P.parent/'shorts-dev-claude/records/132.json',
        D.parents[1]/'shorts-dev-claude/v1/output/132/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'turns132.py')==experiment['source']
    assert sha(P/'test_turns132.py')==experiment['tests']
    assert model.report()==experiment['results']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B86-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B86.json')==ref['sources']['transcript']
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/132'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(132,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    names=spec['assetSelection']['inputs']
    assert len(names)==2 and names[1]==names[0]+'.meta'
    assets={k:sha(R/k) for k in names}
    assert tuple(assets.values())==PILLAR
    assert len(demos)==18 and all(d['inputsFound'] and d['engine']=='Unity'
                                 and d['assets']==[names[0]] for d in demos)
    prop=Path(names[0]).relative_to(unity)
    assert prop.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') and prop.name=='LightPillarC_1.fbx'
    settings=(prop.as_posix()+'\n').encode()
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    assert {r['id']:r['shot'] for r in spec['lines'] if r['shot'].startswith('G')}=={
        1:'G1',2:'G1',22:'G2',23:'G2'}
    rows=score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        checks132.expected(row)
        checks132.lanes(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score132.py','native_square.py','checks132.py','guide132.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='B86',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(132,'ring132',prepare,score,guide,checks132,model)
