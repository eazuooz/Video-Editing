"""#119 native state positions. Pass the untouched clock130.boundaries cue to
mark(c, words, offset), then use ticks(c) for Unity or game119.attach_game
for gameplay. offset is the take origin in 48 kHz samples. Positions address
state_map119's 61-entry route for that cue, not 120 Hz ticks or 60 Hz PTS.
"""
from clock130 import frame, require
from revision_clock import marker
from score119 import VIEWS
from speech_review import clean
import support119 as support


PLAN = '55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43'
SOURCES = {
    'plans/119.json':PLAN,
    'trials/119-arm-review-v1.json':'d7e95d9549502b7c3706c8e4d9f3c940d9038a9c194c4fcd56663241acd4c862',
    'trials/119-model-check-f45665188fb99102.json':'11c2599e5167ad128d2486ccaf5aa5c070bce15d386795a5c27c1cedd22d81a7',
    'score119.py':'77a4ada3b6ec901388d13eb893284508d9adac9e36d315f470d70dd8720f00b9',
    'prep119.py':'337afbdd442f8e1bf48c4952c9d6e2061e36df09130d68db368684d091377f2f',
    'state_map119.py':'e4c79708f0235be983afe0a5bd661532999a12a3081cae1d9fceb48ebc778f44',
    'arm119.py':'7002a82f57521ea67d9a9c2173c38eb38f5f400f54a3b45483335191c315939e',
    'guide119.py':'92c348dd5b9d8dbc020c05e96b0ffba467aec4f25d53841ab35ea62578461dca',
    'checks119.py':'745dae697ce7076a8e12a2fe327a20fd3856f45057954b6bf51daa33f8b492e7',
    'support119.py':'1fefb22fcda7b5e8fa944d34e125f76506d827b242c0000fb6dad4dd4bd708b4',
    'revision_clock.py':'dd9881226cb21dbfed4178eb273f63103ac85cee23e36aab0005b069c5636fd2',
    'clock130.py':'ea1a86503790ca7f67fa886678e5566c013772b084f09e76631036ba5ccc4058',
    'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
}
GAME_PHRASES = {1:'탭스',2:'쓰러질',3:'자세가',43:'몽둥이가',44:'위치도',66:'병사들',67:'다리'}
PHRASES = {
    4:'인형 둘을',5:'달리다가',6:'오른발이',7:'안 줍니다',
    8:'왼쪽은',9:'발이',10:'쏠려요',
    11:'발이',12:'안을',13:'머리엔',14:'팔다리엔',15:'겹친',
    16:'무게를',17:'떨어뜨려',18:'팔꿈치가',19:'굽혀지죠',
    20:'무릎에',21:'경첩만',22:'앞쪽으로도',
    23:'펴진 선을',24:'영 도로',25:'더 못 펴게',26:'멈추고',27:'뒤로는',
    28:'같은 자세로',29:'높이에서',30:'왼쪽엔',31:'오른쪽엔',
    **support.PHRASES,
    45:'상자를',46:'밀면',47:'옆으로만',48:'위를',49:'돌아가죠',50:'밀면',
    51:'밀면요',52:'첫 순간부터',53:'달라요',
    54:'관절로',55:'움직이는',56:'래그돌이라고',
    57:'속도는요',58:'옮기고',59:'지웠어요',60:'직전 두 자세로',61:'넘기니',62:'일 미터 반쯤',
    63:'같은 자세였죠',64:'받쳐지느냐에',65:'갈립니다',
}
# First visible state on the named word. Others begin at position zero.
# 7/55 cross into physics, 12 removes the skin, 46/48/50 start box motion.
# D4 shows both measured centres. D12 position 2 reuses pilot 157, not
# position 30 (pilot 161, tick 5, already reversed speed ordering).
HIT = {7:30,9:9,10:60,12:30,15:7,18:60,19:60,22:1,25:1,26:60,
       46:2,48:2,49:60,50:1,51:30,52:2,53:60,55:53,57:59,58:30,
       59:60,61:8,62:60,64:11,65:60}


def mark(c,words,offset):
    i = c['id']
    require(type(i) is int and (i in PHRASES or i in GAME_PHRASES), 'Unknown TABS line')
    phrase = PHRASES[i] if i in PHRASES else GAME_PHRASES[i]
    m = marker(c,words,phrase,offset)
    c.update(changes=m,anchorFrame=m['frame'])


def _edges(c):
    i,m = c['id'],c['changes']
    require(isinstance(m,dict) and m['phrase']==PHRASES[i] and all(type(c[k]) is int for k in
            ('firstWord','afterWord','start48','end48','start','count','captionStart','captionEnd','anchorFrame'))
            and all(type(m[k]) is int for k in ('firstWord','afterWord','start48','end48','frame'))
            and 0<=c['firstWord']<=m['firstWord']<m['afterWord']<=c['afterWord']
            and isinstance(m['words'],list) and len(m['words'])==m['afterWord']-m['firstWord']
            and all(isinstance(w,str) and clean(w) for w in m['words']), f'Invalid word record {i}')
    target = clean(m['phrase'])
    parts = [clean(w) for w in m['words']]
    require(clean(c['ko']).count(target)==1 and ''.join(parts).count(target)==1
            and target not in ''.join(parts[1:]) and target not in ''.join(parts[:-1]),
            f'Ambiguous word at {i}')
    a,b = frame(m['start48']),frame(m['end48'])
    require(0<=c['start48']<=m['start48']<m['end48']<=c['end48']
            and 0<=c['start']<=c['captionStart']==frame(c['start48'])<=c['anchorFrame']==m['frame']==a
            and a<b<=c['captionEnd']==frame(c['end48'])<=c['start']+c['count'], f'Invisible marker {i}')
    return a,b


def ticks(c):
    """One integer position per output picture. Never retime the audio."""
    i = c['id']
    require(type(i) is int and i in VIEWS and c['shot']==f'D{VIEWS[i]}', 'Expected a TABS Unity cue')
    if i in support.PHRASES:
        return support.ticks(c)
    a,b = _edges(c)
    start,end = c['captionStart'],c['captionEnd']
    hit = HIT.get(i,0)
    # Each interval is [output_start,output_stop). Only integer state
    # positions progress between the fixed whole-word edges. The next
    # event's position must never appear in an earlier interval.
    stops = []
    if a>start:
        stops.append((start,0))
    else:
        require(hit==0 or i==52, f'No lead for the event at {i}')
    stops.append((a,hit))
    if i in (9,15):
        # Stay on overlap (5) for the whole word. Only then show support (6).
        stops.append((b,14 if i==9 else 11))
    elif i==52:
        # Hold the exact first response while the phrase is being spoken.
        stops.append((b,3))
    stops.append((end,61))
    out = [0]*(start-c['start'])
    for (f,p),(g,q) in zip(stops,stops[1:]):
        length = g-f
        require(length>0 and p<=q and (length>=2 or q-p<=1), f'Check available frames at {i}')
        out.extend(p+max(0,q-p-1)*j//max(1,length-1) for j in range(length))
    out.extend([60]*(c['start']+c['count']-end))
    require(len(out)==c['count'] and out[a-c['start']]==hit and out[-1]==60, f'Missing event at {i}')
    return out
