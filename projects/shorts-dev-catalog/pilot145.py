"""Silent original paint visibility experiment. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks145
import guide145 as guide
import score145 as score
import paint145 as model


root=Q/'145'
plan=P/'drafts/145-pilot.json'
staged=('Stage145.shader','Stage145.cs','Scene145.cs','Pilot145.cs')
PLAN='e857e4aae611bf360acf52b0db54422431857d74f292ee4f973b6e48529def36'
MODEL='31713975f8fb8f404515bd0cf5440718740a8047eb0aac7d5973608e69b30ca0'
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
    assert sha(file)==spec['study']=='9ee991c4bc64727d8499b8d04e4dfe9690024476e068e22798d020be66f466ff' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==145 and study['code']=='C12'
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='23xyoJUkN8s'
    full='콜 오브 듀티 블랙 옵스 콜드 워'
    short='콜 오브 듀티 콜드 워'
    assert study['game']==full and study['title'].startswith(short+',')
    assert title.split(' #')[0]==study['title'].replace(short,full,1)
    assert 145 in read(O/'status.json')['remaining'] and 145 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/145.json',O/'145/captioned.mp4',P.parent/'shorts-dev-claude/records/145.json',
        D.parents[1]/'shorts-dev-claude/v1/output/145/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'paint145.py')==experiment['source']
    assert sha(P/'test_paint145.py')==experiment['tests']
    assert model.report()==experiment['results'] and not model.report()['gameInternals']
    ref=study['reference']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-C12-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/C12.json')==ref['sources']['transcript']
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/145'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(145,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    names=spec['assetSelection']['inputs']
    assert len(names)==2 and names[1]==names[0]+'.meta'
    assets={k:sha(R/k) for k in names}
    assert assets==spec['assetSelection']['sha256']
    assert len(demos)==18 and all(d['inputsFound'] and d['engine']=='Unity'
                                 and d['assets']==[names[0]] for d in demos)
    prop=Path(names[0]).relative_to(unity)
    assert prop.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') and prop.name=='Bucket_1_A_1.fbx'
    settings=(prop.as_posix()+'\n').encode()
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    assert {r['id']:r['shot'] for r in spec['lines'] if r['shot'].startswith('G')}=={
        1:'G1',2:'G1',57:'G2',58:'G2'}
    rows=score.poses()
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert len(rows)==len({(r['id'],r['tick']) for r in rows})<=230
    assert {r['id'] for r in rows}==set(score.VIEWS)
    for row in rows:
        checks145.expected(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score145.py','native_square.py','checks145.py','guide145.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='C12',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(145,'coat145',prepare,score,guide,checks145,model)
