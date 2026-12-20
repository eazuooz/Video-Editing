"""Silent original bell and receiver experiment. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks136
import guide136 as guide
import score136 as score
import bell136 as model


root=Q/'136'
plan=P/'drafts/136-pilot.json'
staged=('Bench136.shader','Bench136.cs','Scene136.cs','Pilot136.cs')
PLAN='1752717746bd411c2a2c2bb9e12c76db85fa347ec330c2f4ea17c94630fd3033'
MODEL='9169eee042100d03fe03ca04a53e912b2a1781c6bce3949c2c31e0f697e63a77'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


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
    assert sha(file)==spec['study']=='12591cef331696b2e78cbadf36ce5edcbc371c0ab74e25df5715f32e0c23cd68' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==136 and study['code']=='B91'
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='0lkchEbcm_w'
    assert 136 in read(O/'status.json')['remaining'] and 136 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/136.json',O/'136/captioned.mp4',P.parent/'shorts-dev-claude/records/136.json',
        D.parents[1]/'shorts-dev-claude/v1/output/136/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'bell136.py')==experiment['source']
    assert sha(P/'test_bell136.py')==experiment['tests']
    assert model.report()==experiment['results'] and not model.report()['audioRendered']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B91-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B91.json')==ref['sources']['transcript']
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/136'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(136,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    names=spec['assetSelection']['inputs']
    assert len(names)==2 and names[1]==names[0]+'.meta'
    assets={k:sha(R/k) for k in names}
    assert assets==spec['assetSelection']['sha256']
    assert len(demos)==17 and all(d['inputsFound'] and d['engine']=='Unity'
                                 and d['assets']==[names[0]] for d in demos)
    prop=Path(names[0]).relative_to(unity)
    assert prop.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') and prop.name=='Bell_1 Asia.fbx'
    settings=(prop.as_posix()+'\n').encode()
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    assert {r['id']:r['shot'] for r in spec['lines'] if r['shot'].startswith('G')}=={
        1:'G1',2:'G1',54:'G2',55:'G2'}
    rows=score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        checks136.expected(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score136.py','native_square.py','checks136.py','guide136.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='B91',
             gameplayIncluded=False,audioRendered=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(136,'chime136',prepare,score,guide,checks136,model)
