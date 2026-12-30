"""#120. Attach complete 24 kHz words to 48 kHz cue edges, then animate on 60 fps.

Call mark(c, words, offset) after clock130.boundaries. For gameplay pass the
group to game120.attach_game. For Unity set c['clockFrames'] = ticks(c) and
use resolve(c, absolute_frame, lang) *before* selecting either camera.
"""
from functools import lru_cache

from clock130 import frame, require
import game120 as game
from revision_clock import marker
import token_cues120 as guide
from score120 import VIEWS


PLAN = game.PLAN
SOURCES = {
    **game.SOURCES,
    'game120.py':'717f404a8a748ba08cc9b6d778b91396f5d0e7e5364f7ecffd6eb35f677441ee',
    'trials/120.json':'d46fc7b646abfbe27e0a4376288c2e6ccca521657ce0570afc08c12c3b446be2',
    'trials/120-guide-review-v2.json':'9a863889ea32f4f92a6880a94a4146dae99a0e884776fcdc21bfeab80c0e4026',
    'token_cues120.py':'4bf6794132eeace42efd6150902bd8512dc31b5200f6df942507b67ed4431586',
    'guide120.py':'da07dc743dfac1f69c7fdd077d7246f528d1dad6586f99edb33c8dcc620c960e',
    'revision120.py':'7f7cc641770062b0b6a220a2781edf975289d6c0ad87e37908185edbfa7decaf',
    'score120.py':'2a28c420541216413f8d24655aef2391bc330ee8f61f6e64606e1dcfe56e3d55',
    'tokens120.py':'5af684a2060f1ccea8b1133a1074185d252d8a2c628d5a7e0d304ddcb3d109ce',
    'revision_clock.py':'dd9881226cb21dbfed4178eb273f63103ac85cee23e36aab0005b069c5636fd2',
    'clock130.py':'ea1a86503790ca7f67fa886678e5566c013772b084f09e76631036ba5ccc4058',
}
LINES = {row['id']:row for row in guide._lesson()}
PHRASES = {i:LINES[i]['spokenKo'] for i in VIEWS}
GAME_PHRASES = {i:c['spokenKo'] for i,c in LINES.items() if i not in VIEWS}


def _line(c):
    i = c['id']
    require(type(i) is int and i in LINES and all(c.get(k)==v for k,v in LINES[i].items())
            and c.get('endTick',60)==LINES[i].get('endTick',60),'Changed Tetris Effect cue')
    return i


def _events(c):
    i = _line(c)
    require(i in PHRASES, 'Expected a Unity line')
    headings = guide.marks(i)
    events = c.get('events')
    require(isinstance(events,list) and len(events)==len(headings),f'Missing event at {i}')
    for m,(phrase,tick) in zip(events,headings,strict=True):
        require(isinstance(m,dict) and m.get('tick')==tick and type(m['tick']) is int,
                f'Wrong token pose at {i}')
        game._word(dict(c,spokenKo=phrase,changes=m,anchorFrame=m['frame']))
    require(all(a['afterWord']<=b['firstWord'] and a['end48']<=b['start48'] and a['frame']<b['frame']
                for a,b in zip(events,events[1:])), f'Need distinct complete words at {i}')
    main, = [m for m in events if m['phrase']==PHRASES[i]]
    require(c['changes']==main and type(c['anchorFrame']) is int and c['anchorFrame']==main['frame'],
            f'Wrong principal marker at {i}')
    return events


def mark(c,words,offset):
    """The primary marker retains the exact lesson phrase, including 다시 넣고."""
    i = _line(c)
    first,stop = c['firstWord'],c['afterWord']
    require(type(offset) is int and offset>=0 and 0<=first<stop<=len(words)
            and ''.join(w for w,_,_ in words[first:stop])==game.clean(c['ko'])
            and all(type(a) is type(b) is int and 0<=a<b for _,a,b in words[first:stop])
            and all(a[2]<=b[1] for a,b in zip(words[first:stop],words[first+1:stop]))
            and (offset+2*words[first][1],offset+2*words[stop-1][2])==(c['start48'],c['end48']),
            f'Check native word boundaries at {i}')
    if i in GAME_PHRASES:
        main = marker(c,words,GAME_PHRASES[i],offset)
        game._word(dict(c,changes=main,anchorFrame=main['frame']))
        c.update(changes=main,anchorFrame=main['frame'])
        return
    events = [dict(marker(c,words,phrase,offset),tick=t) for phrase,t in guide.marks(i)]
    main, = [m for m in events if m['phrase']==PHRASES[i]]
    fields = dict(changes=main,anchorFrame=main['frame'],events=events)
    _events(dict(c,**fields))
    c.update(fields)


def ticks(c):
    """Interpolate only pose addresses. Keep answers behind the measured word edges."""
    events = _events(c)
    i,start,end = c['id'],c['captionStart'],c['captionEnd']
    last = LINES[i].get('endTick',60)
    knots = [(m['frame'],m['tick']) for m in events]
    if knots[0][0]>start:
        knots.insert(0,(start,0))
    elif knots[0][1]:
        # e.g. 8 starts with the return, 14 with one miss. Do not invent
        # an earlier start from a syllable inside a merged ASR word.
        require(i in (8,9,10,14,23,36,57,62), f'No visible lead to marker {i}')
    knots.append((end,last+1))
    out = [0]*(start-c['start'])
    for (a,p),(b,q) in zip(knots,knots[1:]):
        size = b-a
        require(size>0 and p<=q and (size>=2 or q-p<=1),f'Missing transition time at {i}')
        # Two phrases can share one pose, e.g. 68 switches the guide only.
        out.extend(p+max(0,q-p-1)*j//max(1,size-1) for j in range(size))
    out.extend([last]*(c['start']+c['count']-end))
    require(len(out)==c['count'] and out[-1]==last and all(
            out[m['frame']-c['start']]==m['tick'] for m in events),f'Dropped token event {i}')
    return out


@lru_cache(1024)
def _native(i,tick,arrived,lang):
    return guide.resolve(i,tick,arrived,lang)


def resolve(c,at,lang='ko'):
    """Return (native cue, native tick, guide lines). at is global and zero based."""
    j = at-c['start']
    require(type(at) is int and 0<=j<c['count']==len(c['clockFrames']), 'Outside animation')
    reached = tuple(m['phrase'] for m in _events(c) if m['frame']<=at)
    return _native(c['id'],c['clockFrames'][j],reached,lang)
