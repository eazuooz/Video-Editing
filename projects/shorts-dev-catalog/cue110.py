"""Attic: clock intact takes and whole light-simulation exposures against actual words."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cue100 import pause
import flight110 as flight
import lock110 as lock
import narrate
from series import P, Q, W, read, sha, store

ROOT = Q/'110'
STEP = flight.SAMPLES
STORY = P/'drafts/110-story-v2.json'
STORY_SHA = 'a784355dfe81e90ea0ef5b28530d1e7ee3dd6cdce81ff8f7735ed4b22125d283'


def script():
    draft = flight._pinned(STORY,STORY_SHA)
    if any(sha(P/k)!=v for k,v in draft['inputs'].items()):
        raise ValueError('Recheck bilingual script sources')
    lock._lines(draft['lines'],True)
    lock._title(draft['title'],draft['game'])
    if draft['motion']!=flight.events() or draft['status']!='draft':
        raise ValueError('Recheck the live wall, window and grid states')
    return draft


def row_change(words):
    """Require a unique whole-word onset, including when the number is two words."""
    matches = []
    for j,(word_id,text,start,end) in enumerate(words):
        first = text.strip('.,?!…“”')
        if first in ('예순네','예순네줄','예순네줄로','64','64줄','64줄로'):
            matches.append((word_id,start))
        elif first=='예순' and j+1<len(words):
            rest = words[j+1][1].strip('.,?!…“”')
            if rest in ('네','네줄','네줄로'):
                matches.append((word_id,start))
    if len(matches)!=1:
        raise ValueError((52,'Check the spoken 64-row change',matches))
    return matches[0]


def motion(i,count,edges,words):
    if i in flight.HOLDS:
        return flight.clock_frames(i,count),{}
    # Keep the first and last moving poses within the spoken interval. The
    # intermediate 60 Hz ticks are native captures, never synthesized pixels.
    a,b = edges['start'],edges['release']-1
    if not (0<=a<b<count and b-a>=60):
        raise ValueError((i,'Not enough spoken frames for every native tick'))
    anchors = [(a,0),(b,60)]
    notes = {}
    if i==52:
        word,frame = row_change(words)
        anchors.insert(1,(frame,30))
        notes['changeTo64'] = dict(word=word,frame=frame)
    changes = []
    for (start,left),(stop,right) in zip(anchors,anchors[1:]):
        if stop-start<right-left:
            raise ValueError((i,'Too little time at the actual word edge',anchors))
        # First presentation of each simulation tick. No word or caption edge
        # is inferred from text length, pose durations or the English translation.
        for tick in range(1,right-left+1):
            changes.append(start+(tick*(stop-start)+right-left-1)//(right-left))
    clock = flight.clock_frames(i,count,changes)
    if i in (25,37,52,56):
        tick = {25:55,37:57,52:30,56:56}[i]
        notes['event'] = dict(tick=tick,frame=clock.index(tick))
    return clock,notes


def insert(name,durations,checks):
    ids = flight.INSERTS[name]
    counts = [durations[i] for i in ids]
    for j,i in enumerate(ids[:-1]):
        counts[j] += pause(checks[i-1],checks[i],durations[i],False)
    free = flight.TOTALS[name]-sum(counts)
    if free<0:
        raise ValueError((name,'Insufficient unaltered gameplay',-free))
    lead = min(free//2,5 if name=='G1' else 10)
    counts[0] += lead
    counts[-1] += free-lead
    return {i:(lead if j==0 else 0,counts[j]) for j,i in enumerate(ids)}


def build(plan,voice,audit,raw,log):
    lines = plan['lines']
    items,checks = voice['items'],audit['items']
    if (plan['n']!=110 or plan['status']!='locked' or plan['clip']!=log['clip']
            or len(lines)!=59 or set(plan['gameShots'])!=set(flight.GAMES)):
        raise ValueError('Expected the locked attic and both silent shots')
    durations = {}
    for i,(c,r,s,t) in enumerate(zip(lines,items,checks,raw,strict=True),1):
        samples = r['samples']
        if (c['id']!=i or r['id']!=i or s['id']!=i or c['shot']!=flight.LINES[i]
                or r['shot']!=c['shot'] or s['expected']!=c['ko']
                or s['sha256']!=r['sha256'] or t['audio_sha256']!=r['sha256']
                or t['scene']!=f'c{i:03}' or type(samples)!=int or samples<=0
                or r['sampleRate']!=24000 or round(s['seconds']*24000)!=samples
                or not 0<=s['firstActiveMs']<s['lastActiveMs']<=samples/24):
            raise ValueError((i,'Wrong take, checks or words'))
        durations[i] = (samples+STEP-1)//STEP
    times,clips = {},{}
    for name in flight.GAMES:
        clips[name] = flight.timeline_clips(name,plan['gameShots'][name],log)
        times.update(insert(name,durations,checks))
    cues = []
    shown = pos = 0
    offsets = dict.fromkeys(flight.GAMES,0)
    for i,(r,t) in enumerate(zip(items,raw,strict=True),1):
        name = r['shot']
        c = dict(id=i,start=shown,shot=name,file=r['file'],sha256=r['sha256'],samples=r['samples'])
        lead = times[i][0] if i in times else 0
        edges,words = flight.word_edges(t,r['samples'],lead)
        if i in times:
            count = times[i][1]
            off = offsets[name]
            c.update(sourceOffset=off,sourcePts=clips[name][off:off+count],
                     sourceAudio=False,scale='1/15360')
            offsets[name] += count
        else:
            following = checks[i] if i<59 else None
            count = durations[i]+pause(checks[i-1],following,durations[i],flight.LINES.get(i+1)!=name)
            clock,notes = motion(i,count,edges,words)
            lookup = {t:pos+j for j,t in enumerate(flight.ticks(i))}
            pos += len(lookup)
            c.update(clockFrames=clock,views=[[name,j,lookup[t]] for j,t in enumerate(clock)],
                     changes=notes)
        if not lead<=edges['start']<=edges['end']<edges['release']<=count:
            raise ValueError((i,'Word extends outside intact narration'))
        c.update(count=count,lead=lead,edges=edges,silence=count*STEP-r['samples'])
        cues.append(c)
        shown += count
    games = sum(offsets.values())
    job = dict(n=110,frames=shown,engineFrames=shown-games,nativeImages=pos,
               gameFrames=games,uniqueGameFrames=len({t for row in clips.values() for t in row}),
               cues=cues,shortages=[],scoreSha=flight.NATIVE_SHA,fullFrameLog=flight.LOG_SHA,
               finalClearFrames=cues[-1]['count']-cues[-1]['edges']['release'])
    flight.check_clock(job)
    return job


def packets():
    if not __debug__:
        raise ValueError('Use the checked interpreter')
    draft = script()
    plan,key = narrate.locked(110)
    voice = narrate.verify(110,key)
    pin = sha(narrate.proofpath(110,key))
    base = ROOT/('blind-'+pin[:20])
    audit = read(base/'audit.json')
    if (audit['voice']!=pin or audit['plan']!=key or plan['visualStudy']!=sha(lock.REVIEW)
            or plan['contactStudy']!=flight.STUDY_SHA or plan['title']!=draft['title']
            or any(any(a[k]!=b[k] for k in ('id','shot','ko','en'))
                   for a,b in zip(plan['lines'],draft['lines'],strict=True))
            or any(sha(base/k)!=v for k,v in audit['files'].items())):
        raise ValueError('Recheck the approved wording, take proofs and source studies')
    transcripts = []
    for i in range(1,60):
        name = f'asr/c{i:03}.json'
        transcripts.append(flight._pinned(base/name,audit['files'][name]))
    job = build(plan,voice,audit,transcripts,read(flight.LOG))
    job.update(plan=key,voice=pin,audit=sha(base/'audit.json'),flight=sha(P/'flight110.py'),
               implementation=sha(Path(__file__)),score='score-'+flight.NATIVE_SHA[:20]+'.jsonl',
               script=STORY_SHA)
    return job


def make():
    job = packets()
    data = ''.join(json.dumps(p,separators=(',',':'),allow_nan=False)+'\n' for p in flight.poses()).encode()
    target = W/job['score']
    if sha256(data).hexdigest()!=job['scoreSha'] or target.resolve()!=target:
        raise ValueError('Wrong light simulation')
    if not target.exists():
        with target.open('xb') as out:
            out.write(data)
    if sha(target)!=job['scoreSha']:
        raise ValueError('Other pose data')
    key = sha256(json.dumps(job,sort_keys=True,allow_nan=False).encode()).hexdigest()[:12]
    path = ROOT/('timing-'+job['voice'][:20]+'-'+key+'.json')
    if not path.exists():
        store(path,job)
    if read(path)!=job:
        raise ValueError('Existing timeline differs')
    return path


if __name__=='__main__':
    if len(sys.argv)==1:
        print(script()['title'],flight.report())
    elif len(sys.argv)==3 and sys.argv[1]=='--time' and sha(lock.PLAN)==sys.argv[2]:
        print(make())
    else:
        raise SystemExit('No arguments or --time with the locked plan SHA')
