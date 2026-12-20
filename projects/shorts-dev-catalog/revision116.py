"""Episode 116. Read-only, offline script revision. Does not create or lock a plan.

check recomputes the review facts from existing JSON and the CPU pose model.
preview prints the revised 64 cues with the proposed source attribution and holds.
This module never imports a capture, playback, ASR or narration driver.
"""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

P=Path(__file__).resolve().parent
D=Path('D:/YamyamProduction/shorts-dev-catalog/v1')
Q=D/'review'
BASE=P/'drafts/116-pilot.json'
STUDY=P/'trials/116-revision-v1.json'
BASE_SHA='484042b5e48de6954a4ca1f0c8e8fbdaacbd8d67ecf95c3ff485c9b96e098084'
REV_SHA='5795a090c9667f03a938edc7655bec36e36e81b2377e148aa3bde0d296bfe542'
ORIGINAL='e646e6be17ece785b9d7fdd32720ae03cedc4a976619e551e6a004d7b705ed5a'
REVISED='264cdd5770aa6eb4fb081dae2f3e3ee1106e30ba1d37e9509fcf80309f30f66f'
IDS=(1,2,3,4,5,26,27,28,29,30,31,32,57,58,59,60,61,62,63,64)
OLD,CLIP='eisC5bdRlPs','FZysTBC5850'
HOLDS=('selected','confirmed','humanApproved','uploaded','publicUseConfirmed',
       'visualApproval','continuousPlayback','continuousReview','sourceAudio','videoComplete')


def require(ok,message):
    if not ok:
        raise ValueError(message)


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def pinned(path,expected):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==expected,'Changed source '+path.name)
    return json.loads(raw)


def original():
    return pinned(BASE,BASE_SHA)


def record():
    return pinned(STUDY,REV_SHA)


def apply_lines(lines,changes=None):
    """Return a copy. Reject changed dialogue, reordered shots and partial edits."""
    if changes is None:
        changes=record()['changes']
    require(type(lines) is list and len(lines)==64 and type(changes) is list,
            'Expected 64 source cues and the bilingual replacement list')
    require([c['id'] for c in changes]==list(IDS),'Reordered or missing replacements')
    result=deepcopy(lines)
    for item in changes:
        i=item['id']
        require(type(i) is int,'An integer cue ID is required')
        row=result[i-1]
        require(set(item['before'])==set(item['after'])=={'ko','en'},'Both languages required')
        require(row==dict(id=i,shot=item['shot'],**item['before']),f'Source cue {i} differs')
        for lang,new in item['after'].items():
            require(type(new) is str and new and new==new.strip() and '\n' not in new and new!=row[lang],
                    f'Invalid replacement at {i}')
            row[lang]=new
    require(digest(lines)==ORIGINAL,'Changed source lines')
    require(digest(result)==REVISED,'Unreviewed wording')
    return result


def _guarded(start,stop,earlier):
    for item in earlier:
        lo,hi=(Fraction(str(item[k])) for k in ('start','end'))
        require(lo<hi and (stop<=lo or start>=hi),'Overlap with earlier game window')


def game_evidence(rev,field,frames,lines):
    """All times use the recorded presentation sequence, never average FPS seeks."""
    for doc in (rev,field,frames):
        require(doc['n']==116 and doc['clip']==CLIP and doc['priorClip']==OLD and
                doc['localReviewOnly'] and all(doc[k] is False for k in HOLDS),'Wrong selection status')
        for k in ('source','evidence','draft','manifest','shotsSha','credit'):
            require(doc[k]==field[k],'Wrong '+k)
    require(field['framesSha']==rev['framesSha'] and field['candidate']==rev['candidate'] and
            field['method']==frames['method'] and frames['guardFrames']==rev['guardFrames']==6,
            'Wrong field evidence')
    require(frames['sourceRehashed'] and frames['decoded'] and digest(frames['shots'])==rev['shotsSha'],
            'Different extraction log')
    clock=frames['clock']
    ticks=clock['packetPts']
    require(clock['timeBase']==rev['clock']==field['clock']==[1,30000] and
            len(ticks)==clock['packetCount']==field['checks']['packetCount']==18502 and
            clock['demuxOrderSha']==field['checks']['demuxOrderSha'] and
            not clock['repeatedPts'] and all(type(x) is int and x==1001*k for k,x in enumerate(ticks)),
            'Wrong presentation clock')
    base=Fraction(*clock['timeBase'])
    ranges=[]
    readings={}
    for name,ids in (('G1',[1,2]),('G2',[27,28])):
        item=rev['gameCandidates'][name]
        target=field['recommendedForReview'][name]
        key=item['candidate']
        require(key==target['candidate']==name+'b' and item['hold'] and not item['confirmed']
                and item['clip']==CLIP,'Candidate must remain on hold')
        shot=frames['shots'][key]
        require(shot['shot']==name and not shot['confirmed'] and shot['cues']==ids==item['cues'] and
                shot['viewport']==item['viewport']==field['shots'][key]['viewport'],'Wrong camera or cues')
        start,end=item['local']
        a,b=item['frames']
        require([start,end]==target['local'] and [a,b]==target['frames'] and
                a-start==b-end==shot['firstFrame'] and [start-6,end+6]==item['guardedLocal']
                and 0<=start-6<start<end<end+6<=len(shot['pts']),'Missing boundary context')
        require(shot['pts'][start-6:end+6]==ticks[a-6:b+6] and
                item['pts']==[ticks[a],ticks[b]]==[target['startPts'],target['stopPts']] and
                item['lastPts']==ticks[b-1]==target['lastPts'] and item['count']==target['count']==b-a and
                abs(float((ticks[b]-ticks[a])*base)-item['duration'])<1e-10,'Invalid half-open range')
        for hashes,edges in (('fullFrameHashes','firstAndLastRGB'),('pixels','firstAndLastCropRGB')):
            h=shot[hashes]
            require([h[start],h[end-1]]==target[edges] and all(h[j]!=h[j-1] for j in range(start-5,end+6)),
                    'Changed RGB records')
        for label,suffix in (('wide','wideSha'),('detail','detailSha'),('review','sheet'),('edges','edgesSha')):
            require(field['sheets'][shot[label]]==shot[suffix],'Recorded sheet differs')
        require(item['detail']==[[j,shot['pts'][j]] for j in shot['detailIndices'] if start<=j<end] and
                [p[0] for p in item['detail']]==target['detail'],'Missing detail timestamps')
        lo,hi=ticks[a-6]*base,ticks[b+6]*base
        _guarded(lo,hi,frames['excluded'])
        require(all(hi<=l or lo>=h for l,h in ranges),'Candidate ranges overlap')
        ranges.append((lo,hi))
        cursor=start
        require(len(item['suggestedSplit'])==2,'Both cues need a proposed interval')
        for cue,part in zip(ids,item['suggestedSplit'],strict=True):
            x,y=part['local']
            line=lines[cue-1]
            require(line['id']==cue==part['cue'] and line['shot']==name and x==cursor and x<y<=end and
                    part['pts']==[shot['pts'][x],shot['pts'][y]],'Bad cue split')
            duration=(shot['pts'][y]-shot['pts'][x])*base
            readings[str(cue)]=dict(seconds=round(float(duration),6),sourceFrames=y-x,
                koSyllables=sum('가'<=ch<='힣' for ch in line['ko']),
                enCharacters=len(line['en']),enCharsPerSecond=round(float(len(line['en'])/duration),2))
            cursor=y
        require(cursor==end,'Missing tail')
    return readings


def archive(rev,field,frames):
    """Check document hashes and exclusions. Neither media nor image files are opened."""
    manifest=pinned(P/'trials/field-windows-v1.json',rev['manifest'])
    entry=manifest['episodes']['116']
    require(not manifest['gameSelected'] and entry['clip']==CLIP and entry['priorClip']==OLD and
            entry['credited']==rev['credit'] and entry['source']==rev['source'] and
            entry['evidence']==rev['evidence'],'Source no longer matches field list')
    require(sha256((P/'scene_windows.py').read_bytes()).hexdigest()==field['method'],'Changed extractor')
    meta=pinned(D/'game'/CLIP/'evidence.json',rev['evidence'])
    stream,=meta['probe']['streams']
    require(meta['id']==CLIP and meta['sha256']==rev['source'] and not meta['publicUseConfirmed'] and
            all(meta[k]==v for k,v in rev['credit'].items()) and stream['codec_type']=='video' and
            [stream['width'],stream['height']]==frames['dimensions']==[1920,1080],'Wrong original metadata')
    for survey in entry['survey']:
        pinned(Q/survey['timing'],survey['sha256'])
    prior=[]
    for k,pin in field['checks']['earlierPlans'].items():
        old=pinned(P/f'plans/{int(k):03}.json',pin)
        for name,shot in old['gameShots'].items():
            if shot['clip']==CLIP:
                prior.append(dict(n=int(k),shot=name,start=shot['start'],end=shot['end']))
    require(len(prior)==14 and sorted(prior,key=digest)==sorted(entry['avoid'],key=digest)==
            sorted(frames['excluded'],key=digest),'Changed earlier usage')


def transitions(last_tick=60):
    """Boundary ticks are tied to cue 57's span, not to absolute output frames."""
    import score116 as score
    require(type(last_tick) is int and last_tick>0,'Invalid cue clock')
    def first(test):
        lo,hi=0,last_tick
        while lo<hi:
            mid=(lo+hi)//2
            if test(score.pose(57,mid,last_tick)):
                hi=mid
            else:
                lo=mid+1
        return lo
    exit_tick=first(lambda r:not r['submit'][3])
    behind=first(lambda r:r['behind'][3])
    require(0<exit_tick<behind<=last_tick,'Two distinct events must fit')
    return dict(lastTick=last_tick,firstOmitted=exit_tick,fullyBehind=behind)


def demo_evidence(rev,review,proof):
    bound=proof['inputs']
    for path,pin in [('pilot116.py',bound['driver']),('reeds116.py',bound['model']),
                     ('score116.py',bound['timeline']),*bound['support'].items()]:
        require(sha256((P/path).read_bytes()).hexdigest()==pin,'Changed pilot source '+path)
    import score116 as score
    require(proof['sampledOnly'] and not any(proof[k] for k in
            ('finalCapture','humanApproved','gameplayReviewed','drawCallsMeasured','flags')),
            'Wrong approval or unresolved pilot flags')
    require(review['sheetHashes']==proof['sheets'] and review['guideFrames']==proof['guideFrames'] and
            review['vertices']==proof['vertices']==183984 and bound['plan']==BASE_SHA and
            bound['study']==rev['lead'] and proof['phoneWidth']==375,'Wrong pilot record')
    rows=score.pilot_rows()
    checks=proof['checks']
    require(len(rows)==len(checks)==len(proof['frames'])==review['checks']==220,'Incomplete sample set')
    for i,(r,observed) in enumerate(zip(rows,checks,strict=True)):
        require([observed[k] for k in ('frame','id','view','tick')]==[i,r['id'],r['view'],r['tick']] and
                observed['labels']==list(score.labels(r)) and f'{i:05}.png' in proof['frames'],
                'Wrong screen timing or captions')
        for j,panel in enumerate(observed['panels']):
            require(panel['maxPosition']<=.00010 and panel['maxBrightness']<=.00020,'Wrong calibration')
            for mark in panel['marks']:
                expected=score.stem(r,mark['x'],panel=j)
                require(len(expected)==len(mark['positions']) and
                        all(math.dist(a,b)<=.00010 for a,b in zip(expected,mark['positions'])),
                        'Pilot and recorded stem disagree')
    def tips(i,j=0):
        return [round(100*(p['positions'][-1][0]-p['x']),3) for p in checks[i]['panels'][j]['marks']]
    scenes=rev['demonstrations']
    for i,x in zip(scenes['D1']['frames'],scenes['D1']['peakCentres'],strict=True):
        values=tips(i)
        require(rows[i]['rings']==[0.] and rows[i]['probeX']==scenes['D1']['centres'] and
                max(values)==40 and rows[i]['probeX'][values.index(40)]==x,'Wrong initial wave')
    for i,want in zip(scenes['D6']['frames'],scenes['D6']['rootMidTipCm'],strict=True):
        blade=checks[i]['panels'][0]['marks'][0]['positions']
        require([round(100*blade[k][0],3) for k in (0,2,4)]==want,'Wrong root, middle or tip')
    for i,j in zip(scenes['D7']['frames'],scenes['D7']['focus'],strict=True):
        require(rows[i]['focus']==j and len(set(tips(i)))==1 and len(set(tips(i,1)))>1,
                'Wrong panel or wind pattern')
    for item in scenes['D13']['sequence']:
        i=item[0]
        r=rows[i]
        require(item==[i,r['id'],r['tick'],r['partial'][3],r['submit'][3],r['behind'][3],
                       r['groups'],r['triangles'],checks[i]['panels'][0]['vertices']],
                'Wrong patch visibility event')
    boundary=transitions()
    require(boundary==dict(lastTick=60,firstOmitted=25,fullyBehind=52),'Changed timing')
    for tick in range(61):
        r=score.pose(57,tick)
        require((r['submit'][3],r['behind'][3])==(int(tick<25),int(tick>=52)),
                'Unexpected change in patch D')
        after=score.pose(58,tick)
        require(not after['submit'][3] and after['behind'][3],'Patch D no longer behind')
    for i,values in zip(scenes['D14']['frames'],scenes['D14']['tipCm'],strict=True):
        require(tips(i)==values and rows[i]['speed']==(2 if i<210 else -2),'Wrong reverse crest')
    return boundary


def proposal():
    """A standalone review packet. The frozen pilot and lead stay on their original clip."""
    rev=record()
    draft=original()
    field=pinned(P/'trials/116-field-review-v1.json',rev['fieldStudy'])
    review=pinned(P/'trials/116-pilot-review-v1.json',rev['pilotStudy'])
    lead=pinned(P/'trials/116-lead.json',rev['lead'])
    require(rev['sourceLines']==ORIGINAL and draft['clip']==lead['id']==OLD and
            rev['lead']==draft['study']==field['lead'] and draft['game']==rev['game'] and
            draft['status']=='draft' and all(v['clip']==OLD for v in draft['gameCandidates'].values()),
            'Wrong original game')
    require(review['fieldStudy']==rev['fieldStudy'] and rev['draft']==review['draft']==field['draft']==BASE_SHA
            and review['pilot']==rev['pilot'] and review['proof']==rev['proof'] and
            rev['titleCandidate']==field['titleCandidate'] and not review['locked'] and not rev['scriptLocked']
            and not rev['voiceTimed'] and not rev['finalCapture'],'Wrong study links')
    lines=apply_lines(draft['lines'],rev['changes'])
    frames=pinned(Q/rev['candidate'],rev['framesSha'])
    archive(rev,field,frames)
    timing=game_evidence(rev,field,frames,lines)
    events=demo_evidence(rev,review,pinned(Q/rev['pilot'],rev['proof']))
    # This is intentionally separate from the old lead and from production plans.
    return dict(rev,revisionSha=REV_SHA,lines=lines,revisedLinesSha=REVISED,
                suggestedTiming=timing,trialClock=events)


def main(args):
    if args not in ([],['check'],['preview']):
        raise SystemExit('Use check or preview')
    result=proposal()
    if args==['preview']:
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
    else:
        print('CPU only',len(result['lines']),'cues',len(result['changes']),'revised',
              'candidate frames',*(g['count'] for g in result['gameCandidates'].values()),
              '116/D13',result['trialClock'],'unlocked')


if __name__=='__main__':
    main(sys.argv[1:])
