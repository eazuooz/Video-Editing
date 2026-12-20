"""Episode 135. Only an original canal experiment, with unconfirmed game questions."""
import json
from pathlib import Path
from decisions import check, inventory, unity
from production_scope import excluded
from series import D,O,P,Q,R,read,sha
from native_square import digest,main
import checks135 as checks
import guide135 as guide
import blocks135 as model
import score135 as score

root=Q/'135'
plan=P/'drafts/135-pilot.json'
staged=('Canal135.shader','Pilot135.cs','Canal135.cs')
PLAN='710ab9c1fa615bb5173562ca099dab5a8f77e370fd1625c9cc16417c8d421071'
MODEL='f06cd8974f8c11593eb235742673bdd5508ad44a24de6d6bfd190bfcdd3fc98d'
QUEUE='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'


def prepare():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    assert sha(plan)==PLAN and sha(P/'blocks135.py')==MODEL
    assert sha(P/'queue.json')==QUEUE
    assert 135 in read(O/'status.json')['remaining'] and 135 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/135.json', O/'135/captioned.mp4', P.parent/'shorts-dev-claude/records/135.json',
        D.parents[1]/'shorts-dev-claude/v1/output/135/captioned.mp4'))
    spec=read(plan)
    title=spec['title']
    tags=title.split()[-5:]
    assert len(title)<=100 and title.count('#')==len(set(tags))==5
    assert all(t.startswith('#') and len(t)>1 for t in tags)
    assert tags[-1]=='#'+spec['game'].replace(' ','') and title.split(' #')[0].endswith('이유는?')
    study_file=P/spec['candidateFile']
    study=read(study_file)
    assert sha(study_file)==spec['study'] and spec['status']=='draft'
    assert study['n']==spec['n']==135 and study['code']=='B90'
    assert study['fullAudioReviewedByAssistant'] and not study['continuousReferencePlayback']
    assert spec['study']=='30398a49d2371121af037f9f6399cba8585ba13ddaadc82014980a6a71e1129c'
    assert study['game']==spec['game'] and title.startswith(study['title']+' #')
    ref=study['reference']
    assert ref['check']==spec['refmap']['B90']
    assert sha(root/'reference-survey.json')==ref['survey']
    assert sha(root/'ref-B90-64.jpg')==ref['sources']['sheet']
    assert sha(Q/'reference/asr/B90.json')==ref['sources']['transcript']
    assert ref['pcm']==ref['sources']['audio']
    # Metadata pins only. No game decoder, media acquisition or clip selection.
    clip=study['clip']
    assert clip==spec['clip']=='0sLNBBkcyhY' and not spec.get('gameShots')
    assert not any(study[k] for k in ('selected','gameTrialsComplete','publicUseConfirmed','humanApproved'))
    assert set(spec['gameCandidates'])=={r['shot'] for r in spec['lines'] if r['shot'][0]=='G'}
    assert all(g['clip']==clip and not g['confirmed'] and g['observe'] for g in spec['gameCandidates'].values())
    query=D/'game'/study['query']
    lead=Q/'leads/135'/(clip+'.json')
    assert sha(query)==study['querySha'] and sha(lead)==study['lead']
    assert any(item['id']==clip for item in read(query)['items'])
    meta=read(lead)
    assert meta['id']==clip and all(meta[k]==v for k,v in study['credit'].items())
    assert study['formatCandidate'] in meta['formats']
    assert not meta['approved']
    media=study['existingMedia']
    prev=P/'plans/061.json'
    assert media['prior']==61 and not media['selected']
    assert sha(prev)==read(P/'delivery/061.json')['planSha']
    shots=read(prev)['gameShots']
    assert len(shots)==len(media['avoid'])==6
    assert set(shots)=={s['shot'] for s in media['avoid']}
    assert media['inspectSeconds']==spec['inspectSeconds']==[10,530]
    lo,hi=media['inspectSeconds']
    for s in media['avoid']:
        old=shots[s['shot']]
        assert s['n']==61 and old['clip']==clip and old['sha256']==media['file']
        assert (old['start'],old['end'])==(s['start'],s['end'])
        assert hi<=s['start'] or lo>=s['end']
    evidence=D/'game'/clip/'evidence.json'
    assert sha(evidence)==media['evidence'] and read(evidence)['sha256']==media['file']
    assert read(evidence)['id']==clip
    experiment=study['experiment']
    assert experiment['source']==MODEL and sha(P/'test_blocks135.py')==experiment['tests']
    assert experiment['results']==model.report()==score.MODEL
    env=inventory()
    demos=check(135,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==17 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {l['id']:int(l['shot'][1:]) for l in spec['lines'] if l['shot'][0]=='D'}==score.VIEWS
    selection=spec['assetSelection']
    assets={name:sha(R/name) for name in selection['inputs']}
    assert assets==selection['sha256']
    assert all(d['assets']==selection['active'] for d in demos)
    props=[Path(p).relative_to(unity) for p in selection['active']]
    assert len(assets)==2 and [p.name for p in props]==['EA_Wehicule_Boat_01a.fbx']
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
             support={k:sha(P/k) for k in ('score135.py','native_square.py','checks135.py','guide135.py')},
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},font=sha(guide.FONT),
             settings=digest(settings),score=digest(data),count=len(rows),source='B90',
             gameplayIncluded=False,gameAndReferenceMediaRehashed=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


if __name__=='__main__':
    main(135,'canal135',prepare,score,guide,checks,model)
