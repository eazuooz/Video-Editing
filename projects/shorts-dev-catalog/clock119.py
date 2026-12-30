"""TABS #119 edit clock from a separately checked, listened voice selection.

Only the selected whole takes are joined, in the locked order. Presentation
is 60 fps. clockFrames are Unity pose addresses (0..60), not elapsed seconds.
Game runs use native PTS at the fixed observed words, including the later
two-soldier cut. An overlong line is a hold, never a request to retime it.
"""
from itertools import groupby
import re

from clock130 import boundaries, digest, frame, native, require
import game119 as game
from game119 import attach_game
from heard130 import encode
from readback130 import compare
from series import P, sha
import ticks119 as motion
from ticks119 import GAME_PHRASES, PHRASES, mark, ticks


PLAN = '55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43'
SOURCES = {
    **motion.SOURCES, **game.SOURCES,
    'game119.py':'d288d10d1e16b3453fdcd7b302cf899f5906dcfa35785b42e101a752f737787f',
    'ticks119.py':'d02d81d1969d320e8c81d84c6cdaccf0b028729cbb8ce890cf4ef989e3ac5717',
    'readback130.py':'ab683d479f4ebe8493662358c013e04c0c6485f5a966f710d9aecaad33b8fc91',
    'heard130.py':'676b7859791e69ca685f7b8ad7fc532761e50c7448862873f3dd5a1333ac9522',
}
IDS = [f's{i:02}' for i in range(1,19)]
LINES = list(range(1,68))


def takes_plan():
    require(__debug__ and PLAN==game.PLAN==motion.PLAN
            and all(sha(game.binding.local(P/name,P))==pin for name,pin in SOURCES.items()),
            'Changed TABS clock inputs')
    plan = game._read(game.binding.PLAN,PLAN)
    require([c['id'] for c in plan['lines']]==LINES
            and set(PHRASES)=={c['id'] for c in plan['lines'] if c['shot'].startswith('D')}
            and set(GAME_PHRASES)==set(LINES)-set(PHRASES)
            and all(GAME_PHRASES[i]==phrase for phrase,i,_ in game.TARGETS.values())
            and all(m['phrase']==PHRASES[m['id']] for m in plan['guideEvidence']['landmarks']),
            'Different cue or observed event')
    return plan


def _checked(voice,report,gate):
    require(voice['n']==report['n']==gate['n']==119 and gate['plan']==report['plan']==PLAN
            and gate['voice']==digest(encode(voice)) and gate['audit']==digest(encode(report))
            and gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds']==[]
            and gate['listen']==report['listen'] and re.fullmatch('[a-f0-9]{64}',gate['listen'])
            and gate['reviewed']==report['mapped']==LINES
            and [r['id'] for r in voice['items']]==[r['id'] for r in report['items']]==IDS,
            'Expected the reviewed TABS selection, 18 takes and 67 cues')
    # Recompute recorded levels relative to these 18 takes and the gap across each join.
    # Only the original channel's readback flag exists before compare().
    rows = [dict(r,holds=['channelReadback'] if 'channelReadback' in r['holds'] else [])
            for r in report['items']]
    joins = compare(rows)
    unresolved = set()
    for row,verified in zip(report['items'],rows,strict=True):
        key = row['id']
        require(row==verified and row['clip']==0 and row['secondMinusFirst']>=-5
                and abs(row['relativeDb'])<=5 and not row['drops']
                and set(row['holds'])<={'tail','channelReadback','longWordGap'},
                f'Check native levels or listening flags at {key}')
        unresolved.update((key,flag) for flag in row['holds'])
    for rec in gate['resolutions']:
        pair = rec['shot'],rec['flag']
        require(pair in unresolved and rec['verified'] is True and rec['evidence'].strip(),
                'Missing or duplicate listening evidence')
        unresolved.remove(pair)
    require(not unresolved,'Unresolved listening flags')
    require(joins==report['joins'] and len(joins)==17 and all(not j['holds'] and
            abs(j['deltaDb'])<3 and 0<=j['naturalGapMs']<=650 for j in joins),'Recheck TABS joins')


def _coverage(job,plan):
    cues = job['cues']
    require(cues[0]['start']==0 and sum(c['count'] for c in cues)==job['frames']
            and all(a['start']+a['count']==b['start'] and a['end48']<=b['start48']
                    for a,b in zip(cues,cues[1:])), 'Missing picture or overlapping words')
    for c in cues:
        if c['id'] in PHRASES:
            positions = c['clockFrames']
            require(len(positions)==c['count'] and positions==sorted(positions)
                    and all(type(t) is int and 0<=t<=60 for t in positions),
                    f"Bad pose sequence at {c['id']}")
    # If a phrase is too short for a measured landing, do not omit that pose.
    for event in plan['guideEvidence']['landmarks']:
        c = cues[event['id']-1]
        require(set(event['positions']).intersection(c['clockFrames']),
                f"Missing measured state {c['id']}/{event['physicsTick']}")
    game.index(job,plan,game._records(plan))


def build(selection):
    """Return (job, (voice, report, edited word JSON bytes), original PCM bytes)."""
    voice,report,edits,files,gate = selection
    _checked(voice,report,gate)
    require(set(files)==set(edits)==set(IDS),'Missing or unrelated voice input')
    plan = takes_plan()
    shots,cues,audio = [],[],[]
    offset = 0
    blocks = groupby(plan['lines'],key=lambda c:c['shot'])
    for (name,lines),item,audit in zip(blocks,voice['items'],report['items'],strict=True):
        key = item['id']
        require(key==audit['id'] and name==item['shot']==audit['shot']
                and item['file']==f'native/{key}.wav','Changed take '+key)
        group,words = boundaries(list(lines),item,audit,edits[key],offset)
        for c in group:
            mark(c,words,offset)
        if name in plan['gameShots']:
            attach_game(group,plan['gameShots'][name])
        else:
            for c in group:
                c['clockFrames'] = ticks(c)
        audio.append(native(files[key],item))
        end = offset+item['samples']
        shots.append(dict(id=key,shot=name,start48=offset,end48=end,start=frame(offset),
                          count=frame(end)-frame(offset),cues=[c['id'] for c in group],
                          file=item['file'],sha256=item['sha256']))
        cues.extend(group)
        offset = end
    raw = b''.join(audio)
    require(len(shots)==18 and len(raw)==offset*2,'Truncated native assembly')
    count = sum(c['count'] for c in cues if 'sourcePts' in c)
    job = dict(n=119,plan=PLAN,voice=gate['voice'],audit=gate['audit'],gate=gate,
               rate=48000,samples48=offset,pcmSha=digest(raw),fps=60,frames=frame(offset),
               gameFrames=count,engineFrames=frame(offset)-count,shots=shots,cues=cues,paddingSamples=0,
               sourceAudio=False,localReviewOnly=True,humanApproved=False,videoComplete=False)
    _coverage(job,plan)
    return job,(voice,report,edits),raw
