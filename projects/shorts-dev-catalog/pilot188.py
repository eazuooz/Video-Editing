"""Silent night train experiment. 'check' is read only and never stages an editor file."""
import json
from pathlib import Path

from decisions import check,inventory,unity
from native_square import digest,main
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
import checks188
import guide188 as guide
import score188 as score
import window188 as model


root=Q/'188'
plan=P/'drafts/188-pilot.json'
staged=('Window188.shader','Window188.cs','Scene188.cs','Pilot188.cs')
PLAN='2031429a41985dba805fe015c0b119c377e341a7179270c3989c85cd09ddc48a'
MODEL='d2f71844b6f9a0c6eafb1bfb00a25dffd95da93f4202b34d111d4a365e268708'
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
    assert sha(file)==spec['study']=='a27077327498e2e0365542a40635207156cb958f2cd025b4981cc3bc643aa47e' and spec['status']=='draft'
    study=read(file)
    assert study['n']==spec['n']==188 and study['code']=='A21'
    assert spec['docs']==[study['primary'],*study['sourcesExtra']] and study['title']==title.split(' #')[0]
    assert study['game']==spec['game'] and study['clip']==spec['clip']=='dztHm0aKftc'
    assert 188 in read(O/'status.json')['remaining'] and 188 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/188.json',O/'188/captioned.mp4',P.parent/'shorts-dev-claude/records/188.json',
        D.parents[1]/'shorts-dev-claude/v1/output/188/captioned.mp4'))
    experiment=study['experiment']
    assert MODEL==sha(P/'window188.py')==experiment['source']
    assert sha(P/'test_window188.py')==experiment['tests']
    assert model.report()==experiment['results']
    references={'A21':study['reference'],**study['additionalReferences']}
    assert set(references)==set(spec['refmap'])=={'A21','B48','C38'}
    for code,ref in references.items():
        assert sha(root/'reference-survey.json')==ref['survey'] and ref['sheetFrames']==64
        assert sha(root/('ref-'+code+'-64.jpg'))==ref['sources']['sheet']
        assert sha(Q/('reference/asr/'+code+'.json'))==ref['sources']['transcript']
        assert ref['sources']['ref']==code and ref['pcm']==ref['sources']['audio']
    assert study['fullAudioReviewedByAssistant'] and not study['selected']
    # Only the candidate metadata belongs in this preflight. No actual game input.
    lead=Q/'leads/188'/(study['clip']+'.json')
    query=D/'game'/study['query']
    assert sha(lead)==study['lead'] and sha(query)==study['querySha']
    candidate=read(lead)
    assert candidate['id']==study['clip'] and all(candidate[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in candidate['formats'] and not candidate['approved']
    assert candidate['id'] in {r['id'] for r in read(query)['items']}
    assert set(spec['gameCandidates'])=={'G1','G2'}
    assert all(t['confirmed'] is False and t['clip']==study['clip'] for t in spec['gameCandidates'].values())
    env=inventory()
    demos=check(188,spec,env)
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
        checks188.expected(row)
        for lang in ('ko','en'):
            guide.layout(row,lang)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=sha(file),model=MODEL,assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),support={k:sha(P/k) for k in (
                 'score188.py','native_square.py','checks188.py','guide188.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='A21',additionalReferences=['B48','C38'],
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(188,'window188',prepare,score,guide,checks188,model)
