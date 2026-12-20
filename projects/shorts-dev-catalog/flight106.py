"""106. Map the reviewed silent excerpts to CFR60 without changing their picture order.

Each independent cut starts at its own first PTS. Pick the packet on screen at
the centre of each 60 Hz output exposure, using half-open [pts, next_pts).
The first excluded packet closes the last interval. No packet durations, audio,
blends, rate estimate or phase carried from a previous excerpt enter the map.
"""
from bisect import bisect_right
from fractions import Fraction
from hashlib import sha256
import json
import math

from series import P, Q


STUDY = P/'trials/106-observation-v2.json'
STUDY_SHA = '70678cd9d49543b2ff4f320ada1f2709fc18c40df626a8f468a281ea8fce505c'
LOG = Q/'106/contact-470b24e09964e3a1/frames.json'
LOG_SHA = '1bafad37fb0658076adbde4cf165e919b8959e7e4bf8efe7f3f6096b862cec2a'
FPS, SCALE, RATE = 60, 1000, 24000
SAMPLES = RATE//FPS
GAMES = ('G1','G2','G3')
INSERTS = {'G1':(1,2),'G2':(35,),'G3':(56,57,58)}
TOTALS = {'G1':180,'G2':150,'G3':432}


def _read(path,pin):
    data = path.read_bytes()
    if sha256(data).hexdigest()!=pin:
        raise ValueError('Changed 106 evidence '+path.name)
    return json.loads(data)


def _exact(a,b):
    # A float or Boolean in a packet list must not pass as an integer.
    return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)


def _evidence():
    study,log = _read(STUDY,STUDY_SHA),_read(LOG,LOG_SHA)
    review = study['frameReview']
    if (review['sha256']!=LOG_SHA or Q/'106'/review['path']!=LOG
            or log['scale']!=SCALE or review['ticksPerSecond']!=SCALE
            or study['source']!=log['source'] or study['evidence']!=log['evidence']
            or study['study']!=log['study'] or study['draft']!=log['plan']
            or review['count']!=sum(TOTALS.values())
            or set(log['shots'])!=set(GAMES) or set(review['shots'])!=set(GAMES)):
        raise ValueError('Mismatched packet log and observation')
    return study,log


def _map(name,shot,notes):
    pts = shot['pts']
    size = TOTALS[name]
    start,stop = notes['beginPts'],notes['endPts']
    times = pts+[stop]
    dup = [i for i in range(1,size) if shot['pixels'][i-1]==shot['pixels'][i]]
    if (shot['shot']!=name or tuple(shot['cues'])!=INSERTS[name]
            or not (len(pts)==size==notes['stop']-notes['first'])
            or shot['firstFrame']!=notes['first'] or shot['endExclusive']!=notes['stop']
            or shot['viewport']!=notes['crop'] or shot['after'][0]!=stop
            or (pts[0],shot['startPts'],shot['stopPts'])!=(start,start,stop)
            or any(type(t) is not int for t in times)
            or any(b-a not in (16,17) for a,b in zip(times,times[1:]))
            or any(pts[a['index']]!=a['pts'] for a in notes['anchors'])
            or not dup==shot['adjacentEqualCrops']==notes['adjacentEqual']==([80] if name=='G1' else [])):
        raise ValueError((name,'Changed interval, cue, crop, marker or original repeat'))
    # Units of 1/120000 second. A centre exactly at stop is outside the cut.
    boundaries = [2*FPS*(p-start) for p in times]
    order = [bisect_right(boundaries,c)-1 for c in range(SCALE,boundaries[-1],2*SCALE)]
    errors = [FPS*(p-start)-i*SCALE for i,p in enumerate(times)]
    peak = max(map(abs,errors))
    if order!=list(range(size)) or 2*peak>=SCALE:
        raise ValueError((name,'A source frame would be lost, repeated or on a half-frame tie'))
    # All errors below are in thousandths of a 60 Hz frame, source minus output.
    # A nominal 60000/1001 estimate would give +432 for G3. The measured
    # interval gives +420 and a peak of 440. Only measured packet PTS drive order.
    return order,dict(frames=len(order),ticks=stop-start,endMilliFrames=errors[-1],
                      maxAbsMilliFrames=peak,adjacentEqualCrops=dup)


def indices(name,cut):
    """One local source index per output frame. The cut must be a full frames.json shot."""
    study,log = _evidence()
    if name not in GAMES or not _exact(cut,log['shots'][name]):
        raise ValueError((name,'Changed shot or packet evidence'))
    return _map(name,cut,study['frameReview']['shots'][name])[0]


def _windows():
    study,log = _evidence()
    result,stats = {},{}
    for name in GAMES:  # Teaching order, intentionally not chronological source order.
        shot = log['shots'][name]
        order,stats[name] = _map(name,shot,study['frameReview']['shots'][name])
        result[name] = [shot['pts'][i] for i in order]
    if len({t for clip in result.values() for t in clip})!=sum(TOTALS.values()):
        raise ValueError('Overlapping gameplay packets')
    return result,stats


def packets():
    """Fresh G1, G2, G3 lists of original millisecond PTS, with no source audio."""
    return _windows()[0]


def report():
    return _windows()[1]


def timeline_clips(name,take,limits):
    """Validate lock106's one-cut take against both pinned files before cue assembly."""
    study,log = _evidence()
    if name not in GAMES or not _exact(limits,log):
        raise ValueError('Unknown or changed 106 source')
    shot = log['shots'][name]
    notes = study['frameReview']['shots'][name]
    part = dict(window=name,pts=shot['pts'],viewport=notes['crop'],anchors=notes['anchors'])
    expected = dict(clip=study['clip'],sha256=study['source'],start=shot['start'],end=shot['end'],
                    frames=TOTALS[name],cuts=[part],observation=notes['observation'],limits=notes['scope'],
                    localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    if not _exact(take,expected):
        raise ValueError((name,'Changed 106 game take'))
    order,_ = _map(name,shot,notes)
    return [shot['pts'][j] for j in order]


def validate(cues):
    """Check ordered game cue slices in a timeline. Demonstrations may separate cuts."""
    clips = packets()
    offsets = dict.fromkeys(GAMES,0)
    expected = [(name,i) for name in GAMES for i in INSERTS[name]]
    seen = []
    previous = None
    for cue in cues:
        name = cue['shot']
        if name.startswith('D'):
            if 'sourcePts' in cue or 'sourceOffset' in cue:
                raise ValueError('Gameplay in a demonstration')
            previous = None
            continue
        if name not in GAMES:
            raise ValueError('Unknown 106 shot')
        i,n = cue['id'],cue['count']
        off = offsets[name]
        if (type(i) is not int or type(n) is not int or not 0<n<=TOTALS[name]-off
                or type(cue['sourceOffset']) is not int or cue['sourceOffset']!=off
                or cue['scale']!='1/1000' or not _exact(cue['sourcePts'],clips[name][off:off+n])
                or cue.get('sourceAudio',False) is not False or cue.get('crossfade',0)
                or off and (previous is None or previous['shot']!=name)):
            raise ValueError((name,i,'Missing, altered or replayed game packets'))
        if previous is not None and 'start' in previous and 'start' in cue:
            if cue['start']!=previous['start']+previous['count']:
                raise ValueError((name,i,'Gap or overlap between game cues'))
        offsets[name] += n
        seen.append((name,i))
        previous = cue
    if seen!=expected or offsets!=TOTALS:
        raise ValueError('Expected complete G1, G2, G3 in teaching order')


def word_edges(raw,samples,lead=0):
    """Cover every positive word with full CFR slots, within an intact 24 kHz take.

    Return the cue100 edge/word format. A sub-frame word still occupies a slot.
    Neighbouring words may share a display frame. No PCM is trimmed or stretched.
    """
    if type(lead) is not int or lead<0 or type(samples) is not int or samples<=0:
        raise ValueError('Invalid lead or sample count')
    words = []
    previous = 0
    for i,word in enumerate(raw['words']):
        text = word['text'].strip()
        if not any(ch.isalnum() for ch in text):
            continue
        a,b = word['timestamp']
        if (any(type(t) not in (int,float) or not math.isfinite(t) for t in (a,b))
                or not previous<=a<b<=samples/RATE+.0001 or a>=samples/RATE):
            raise ValueError(('Check the full word timing',i,text))
        previous = b
        # Preserve exact decimal edges (for example, 4.15 s ends on frame 249).
        start = math.floor(Fraction(str(a))*FPS)
        end = min((samples+SAMPLES-1)//SAMPLES,math.ceil(Fraction(str(b))*FPS))
        if start>=end:
            raise ValueError(('Word outside the cue',i,text))
        words.append((i,text,lead+start,lead+end))
    if not words:
        raise ValueError('No timed words')
    return dict(start=words[0][2],end=words[-1][2],release=words[-1][3]),words
