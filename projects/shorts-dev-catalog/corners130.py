"""Inspect four silent CS2 windows for 130. No arguments reads metadata only."""
from fractions import Fraction
import os
from pathlib import Path
import sys

import scene_windows as field
from production_scope import excluded, production_order
from series import D, O, P, Q, R, W, disk, guard, read, reserve, sha, store

STORY = P/'drafts/130-story-v1.json'
PIN = '7370fcb29d85eb73c6438050e156dcb64043c37b0548ec8e0ca36d899c01e3dc'
METHOD = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
QUEUE = 'f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'
CLIP = 'Igctvn6Lfks'
SOURCE = D/'game'/CLIP
ROOT = Q/'130'
SURVEY = ROOT/'survey-Igctvn6Lfks-ca1e3b12b48f.json'
ACTIVE = W/'corners130-worker.json'
DRIVER = Path(__file__)
BASE = Fraction(1,15360)
WINDOWS = {'door':(18,151,160.5), 'hall':(34,285.75,295.25),
           'pillar':(61,514,522), 'wall':(62,522.5,530.5)}
require = field.require


def requests(story, survey):
    candidates = {v['index']:v for v in story['candidates']}
    require(len(candidates)==len(story['candidates'])==4 and len(survey['times'])==64,'Survey count')
    cuts = {}
    for key,(i,start,end) in WINDOWS.items():
        item = survey['times'][i]
        require(i in candidates and item['pts']==candidates[i]['sourcePts']
                and round(item['pts']*float(BASE),5)==item['t']==candidates[i]['seconds']
                and start+3.5<item['t']<end-3.5,'Wrong subject or context')
        cuts[key] = dict(shot=key,start=start,end=end,viewport=[420,0,1080,1080],
                         subjectPts=item['pts'],surveyIndex=i,confirmed=False)
    return cuts


def inputs():
    require(__debug__ and sha(STORY)==PIN and sha(P/'scene_windows.py')==METHOD,'Review inputs')
    story = read(STORY)
    require(sha(P/'drafts/130-pilot.json')==story['plan'] and story['n']==130
            and sha(P/'trials/130-reference-study.json')==story['sourceReview']
            and sha(SURVEY)==story['survey'] and sha(SURVEY.with_suffix('.jpg'))==story['sheet']
            and sha(SOURCE/'evidence.json')==story['gameEvidence'],'Source study changed')
    study = read(P/'trials/130-reference-study.json')
    survey = read(SURVEY)
    e = read(SOURCE/'evidence.json')
    require(e['id']==survey['id']==study['clip']==CLIP and e['name']=='game-avc-299.mp4'
            and e['sha256']==story['video']==survey['file'] and e['study']==story['sourceReview']
            and e['muted'] and e['localReviewOnly'] and not e['publicUseConfirmed']
            and all(e[k]==v for k,v in study['credit'].items())
            and Fraction(story['scale'])==Fraction(survey['scale'])==BASE,'Wrong clip or scope')
    return e,requests(story,survey)


def windows(items, clock):
    require(clock['timeBase']==[1,15360] and clock['streamStartPts']==0,'Clock changed')
    cuts = {}
    for name,item in items.items():
        cut = field.window(item,clock,list(cuts.values()))
        expected = list(range(int(item['start']/BASE),int(item['end']/BASE),256))
        require(cut['pts']==expected and item['subjectPts'] in expected,'Unexpected frame cadence')
        # Keep the full-frame grid and the 375 px detail grid aligned to the survey subject.
        i = expected.index(item['subjectPts'])
        cut['detailIndices'] = [0,*[i+d for d in (-120,-60,-30,-12,-6,0,6,12,30,60)],len(expected)-1]
        cuts[name] = cut
    return cuts


def eligible():
    status = read(O/'status.json')
    sibling = P.parent/'shorts-dev-claude'
    require(sha(P/'queue.json')==QUEUE and 130 in status['remaining']
            and status['remaining']==production_order(status['newReady'])
            and set(status['excludedClaude'])==set(excluded()),'Check scope')
    require(not any(p.exists() for p in (P/'plans/130.json',P/'delivery/130.json',O/'130',
            sibling/'records/130.json',D.parents[1]/'shorts-dev-claude/v1/output/130'))
            and not any(int(row['n'])==130 for row in read(sibling/'claims.json')['claims']),'Check sibling or prior work')
    for path in (P/'plans').glob('[0-9][0-9][0-9].json'):
        require(all(s['clip']!=CLIP for s in read(path).get('gameShots',{}).values()),'Check prior footage')


def idle(g, claimed=False):
    require(not (W/'remaining98.stop').exists() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(),
            'Stop request or editor lock')
    for path in W.glob('*-session.json'):
        record = read(path)
        require(g.ours(record) and not g.alive(record) and not g.alive(record.get('child')),
                'Another session or child may be active')
    owned = {ACTIVE,W/'worker.json'} if claimed else set()
    require(not any(p not in owned for p in W.glob('*worker.json')) and not any(W.glob('*-wait.json')),
            'Another worker or pending job')
    if claimed:
        for path in (*owned,g.LEASE):
            record = read(path)
            require(g.ours(record) and record['pid']==os.getpid() and g.alive(record),'Ownership changed')
    else:
        require(not g.LEASE.exists() and not g.busy_reason(),'Resources busy')


def capture(key,dest,g):
    import av
    e,items = inputs()
    src = SOURCE/e['name']
    require(src.resolve()==D.resolve()/src.relative_to(D) and sha(src)==e['sha256'],'Source changed')
    with av.open(str(src)) as media:
        video = field.stream(media)
        require(video.time_base==BASE and video.average_rate==60,'Wrong clock')
        clock = field.clock([p.pts for p in media.demux(video) if p.size],BASE,video.start_time)
    cuts = windows(items,clock)
    proof = dict(n=130,clip=CLIP,source=e['sha256'],method=METHOD,driver=key,story=PIN,
                 clock=clock,sourceAudio=False,sourceRehashed=True,decoded=True,**field.FLAGS)
    dest.mkdir()
    shots = {}
    with av.open(str(src)) as media:
        video = field.stream(media)
        video.thread_count = 2
        for name,cut in cuts.items():
            idle(g,True)
            shots[name] = field.inspect(media,video,name,cut,dest)
            print(name,len(cut['pts']),'frames',flush=True)
    eligible()
    require(sha(DRIVER)==key and inputs()==(e,items) and sha(src)==e['sha256'],'Changed during inspection')
    store(dest/'frames.json',dict(proof,shots=shots,shotsSha=field.digest(shots)))
    field.verify(dest,proof,cuts)
    print(dest/'frames.json',sha(dest/'frames.json'),flush=True)


def once(key):
    require(key==sha(DRIVER),'Use reviewed source')
    dest = ROOT/('corners-'+key[:16])
    disk()
    inputs()
    eligible()
    require(dest.resolve()==D.resolve()/dest.relative_to(D) and not any(ROOT.glob('corners-*')),
            'Check prior result or storage')
    g = guard()
    idle(g)
    worker = g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        with reserve('silent-corners-130'):
            idle(g,True)
            eligible()
            require(sha(DRIVER)==key and not any(ROOT.glob('corners-*')),'Already attempted or changed')
            capture(key,dest,g)
    finally:
        worker.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        _,items = inputs()
        eligible()
        print(sha(DRIVER),[(k,v['start'],v['end'],v['subjectPts']) for k,v in items.items()])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Read metadata first, then --once with reviewed SHA')
