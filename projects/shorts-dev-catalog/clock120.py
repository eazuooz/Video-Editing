"""Local #120 clock, after independent listening and source selection.

The caller must verify the listening record, recognition reviews and all
transcription edits. This stage rechecks selection metadata, whole-take bytes,
word boundaries, active levels and joins. No recording, rendering or writes.
"""
from itertools import groupby
import re

from clock130 import boundaries, digest, frame, native, require
import game120 as game
from game120 import attach_game
from heard130 import encode
from readback130 import compare
from series import D, P, sha
import ticks120 as motion
from ticks120 import GAME_PHRASES, PHRASES, mark, ticks
from voice130 import digest as fingerprint


PLAN = game.PLAN
SOURCES = {
    **motion.SOURCES,
    'ticks120.py':'4707eb2094dc1c5625717671dbd7d05306ea32fde6f67ae6c94c2cb4a1de5162',
    'readback130.py':'ab683d479f4ebe8493662358c013e04c0c6485f5a966f710d9aecaad33b8fc91',
    'heard130.py':'676b7859791e69ca685f7b8ad7fc532761e50c7448862873f3dd5a1333ac9522',
    'voice130.py':'8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
    'voice120.py':'7b329a307b3726e1654f22ea5d3f7cfecc85d7325ea7030e013edbe9abd010bb',
    'readback120.py':'05a6bf318e0875f26af2a6b2fa818048ba84e833e43c6075182c3670b86071ff',
    'pickup120.py':'be92663b7c19c754476667cc7935b0c03b92e465b07f3a8dbab1e7394c3f97e2',
    'trials/120-raw-listen-v1.json':'c6d79d7161bb14035679699afdedd818440faff44e893ed7c48ee790eb62062a',
}
IDS = [f's{i:02}' for i in range(1,20)]
LINES = list(range(1,69))
PICKUPS = ['s03','s04','s05','s09','s14','s16']
ORIGINAL = '2c75eb256bec3b94a67340c8c78db6c7e8cd68de173d3f015ee296050aa1c342'
BASE = game.binding.HOME/'vox-3d68d0dd21ff9fca'


def takes_plan():
    require(__debug__ and PLAN==motion.PLAN and
            all(sha(game.binding.local(P/name,P))==pin for name,pin in SOURCES.items()),
            'Changed Tetris Effect clock inputs')
    plan = game._read(game.binding.PLAN,PLAN)
    require(plan['lines']==list(motion.LINES.values()) and [c['id'] for c in plan['lines']]==LINES
            and set(PHRASES)=={c['id'] for c in plan['lines'] if c['shot'].startswith('D')}
            and set(GAME_PHRASES)==set(LINES)-set(PHRASES)
            and all(GAME_PHRASES[i]==phrase for phrase,i,_ in game.TARGETS.values()),
            'Changed shot order or speech marks')
    return plan


def _record(folder,pin,ids):
    def checked(name,expected):
        return game._read(game.binding.local(folder/name,D),expected)
    result = checked('result.json',pin)
    request = checked('request.json',result['inputSha'])
    book = checked('native/takes.json',result['takesSha'])
    require(result['n']==request['n']==120 and request['planSha']==PLAN
            and result['fingerprint']==fingerprint(request)
            and result['nativeRate']==48000 and result['asrRate']==24000
            and [r['id'] for r in result['items']]==[s['id'] for s in request['scenes']]==ids
            and set(book)==set(ids) and result['needsReview']==[k for k in ids if book[k]['off']>1]
            and all(book[s['id']]['text']==s['text'] for s in request['scenes']),
            'Unknown voice or take sequence')
    return result,request,book


def _origins(voice,rows):
    """Select only whole original rows or an independently selected subset of the six."""
    origins = voice['origins']
    require(set(origins)==set(IDS),'Missing source identity')
    first,doc,book = _record(BASE,ORIGINAL,IDS)
    source = {r['id']:(first,r) for r in first['items']}
    chosen = [k for k in IDS if origins[k]!=ORIGINAL]
    if chosen:
        require(set(chosen)<=set(PICKUPS) and len({origins[k] for k in chosen})==1
                and re.fullmatch('[0-9a-f]{64}',origins[chosen[0]]),'Unexpected replacement')
        request = dict(doc,scenes=[s for s in doc['scenes'] if s['id'] in PICKUPS],
                       predecessor=ORIGINAL,startAfter={k:book[k]['last'] for k in PICKUPS},
                       study=SOURCES['trials/120-raw-listen-v1.json'],driver=SOURCES['pickup120.py'])
        base = BASE.parent/('pickup-'+fingerprint(request)[:16])
        new,actual,retakes = _record(base,origins[chosen[0]],PICKUPS)
        require(request==actual and request['startAfter']==dict.fromkeys(PICKUPS,1),
                'Different pickup study')
        for item in new['items']:
            k = item['id']
            previous = source[k][1]
            require(retakes[k]['voice']==book[k]['voice'] and retakes[k]['seed']>book[k]['last']
                    and item['sha256']!=previous['sha256'] and item['asrSha']!=previous['asrSha'],
                    'Repeated or unrelated pickup '+k)
            if k in chosen:
                source[k] = new,item
    for item,row in zip(voice['items'],rows,strict=True):
        k = item['id']
        result,expected = source[k]
        require(item==expected and row['id']==k and
                (k in result['needsReview'])==('channelReadback' in row['holds']),
                'Unverified shot selection '+k)


def _checked(voice,report,gate):
    require(voice['n']==report['n']==gate['n']==120 and gate['plan']==report['plan']==PLAN
            and gate['voice']==digest(encode(voice)) and gate['audit']==digest(encode(report))
            and gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds']==[]
            and gate['listen']==report['listen'] and re.fullmatch('[a-f0-9]{64}',gate['listen'])
            and gate['listen']!=SOURCES['trials/120-raw-listen-v1.json']
            and gate['reviewed']==report['mapped']==LINES and gate.get('humanApproved',False) is False
            and [r['id'] for r in voice['items']]==[r['id'] for r in report['items']]==IDS,
            'Expected 19 listened takes and all 68 mapped cues')
    rows = [dict(r,holds=['channelReadback'] if 'channelReadback' in r['holds'] else [])
            for r in report['items']]
    joins = compare(rows)
    unresolved = set()
    for row,verified in zip(report['items'],rows,strict=True):
        key = row['id']
        require(row==verified and row['clip']==0 and row['secondMinusFirst']>=-5
                and abs(row['relativeDb'])<=5 and row['drops']==[]
                and set(row['holds'])<={'tail','channelReadback','longWordGap'},
                f'Check levels or listening flags at {key}')
        unresolved.update((key,flag) for flag in row['holds'])
    for rec in gate['resolutions']:
        pair = rec['shot'],rec['flag']
        require(pair in unresolved and rec['verified'] is True and rec['evidence'].strip(),
                'Missing or duplicate listening evidence')
        unresolved.remove(pair)
    require(not unresolved,'Unresolved listening flags')
    require(joins==report['joins'] and len(joins)==18 and all(not j['holds'] and
            abs(j['deltaDb'])<3 and 0<=j['naturalGapMs']<=650 for j in joins),'Recheck Tetris Effect joins')
    _origins(voice,rows)


def _coverage(job,plan):
    cues = job['cues']
    require(cues[0]['start']==0 and sum(c['count'] for c in cues)==job['frames']
            and all(a['start']+a['count']==b['start'] and a['end48']<=b['start48']
                    for a,b in zip(cues,cues[1:])), 'Missing picture or overlapping words')
    for c in cues:
        i = c['id']
        if i in PHRASES:
            positions = c['clockFrames']
            require(positions==ticks(c) and positions==sorted(positions)
                    and all(type(t) is int and 0<=t<=c.get('endTick',60) for t in positions),
                    f'Changed Unity timing at {i}')
            for event in c['events']:
                require(motion.resolve(c,event['frame'])[:2]==(i,event['tick']),
                        f'Hidden event at {i}')
        else:
            require('clockFrames' not in c and 'events' not in c,'Overlaid game shot')
    require(sum(len(c.get('events',[])) for c in cues)==68,'Missing speech landmark')
    game.index(job,plan,game._records(plan))


def build(selection):
    """Return job, (voice, report, edited word JSON bytes), and the untouched PCM concatenation."""
    voice,report,edits,files,gate = selection
    plan = takes_plan()
    _checked(voice,report,gate)
    require(set(files)==set(edits)==set(IDS),'Missing or unrelated voice input')
    shots,cues,audio = [],[],[]
    offset = 0
    blocks = groupby(plan['lines'],key=lambda c:c['shot'])
    for (name,lines),item,audit in zip(blocks,voice['items'],report['items'],strict=True):
        key = item['id']
        require(key==audit['id'] and name==item['shot']==audit['shot']
                and item['file']==f'native/{key}.wav' and item['asrFile']==f'asr/chunks/{key}-scene.wav',
                'Changed take '+key)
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
    require(len(shots)==19 and len(raw)==offset*2,'Truncated native assembly')
    count = sum(c['count'] for c in cues if 'sourcePts' in c)
    job = dict(n=120,plan=PLAN,voice=gate['voice'],audit=gate['audit'],gate=gate,
               rate=48000,samples48=offset,pcmSha=digest(raw),fps=60,frames=frame(offset),
               gameFrames=count,engineFrames=frame(offset)-count,shots=shots,cues=cues,paddingSamples=0,
               sourceAudio=False,localReviewOnly=True,humanApproved=False,videoComplete=False)
    _coverage(job,plan)
    return job,(voice,report,edits),raw
