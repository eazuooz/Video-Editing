"""119 D8/D9. First upward support in the recorded Unity experiments.

ticks(cue) takes revision_clock.marker output as cue['changes']. It schedules
model positions, never speech boundaries. For each position pass the requested
prep119.scheduled row and the native source's four camera records to panel.
The caller owns accepted voice, input pins and PNG validation.
"""
from math import dist
from PIL import Image, ImageDraw

import prep119 as prep
import state_map119 as states
from checks119 import check, project, vec
from guide119 import GOLD, INK, MINT, PAPER, ring, text

PHRASES = {32:'바닥', 33:'공 두 개를', 34:'닿고', 35:'한쪽', 36:'십팔 센티미터',
           37:'더 오래', 38:'인형도', 39:'오른발부터', 40:'왼발도', 41:'정강이를', 42:'몸이'}
# These are the investigation's proximity clocks. Support follows later.
STARTS = dict(levelBalls=32, stairs=34)
# Piece -> (first positive solver tick, tread). The shin on the stairs
# has a second, zero-impulse hit on the upper tread at the SAME instant.
FIRST = {'levelBalls': {0:(33,0), 1:(33,0)}, 'stepBalls': {0:(33,0), 1:(41,1)},
         'flat': {9:(35,0), 12:(36,0), 11:(48,0)}, 'stairs': {9:(35,0), 12:(36,0), 11:(55,1)}}


def _edges(c):
    i = c['id']
    check(type(i) is int and i in PHRASES and c['shot']==('D8' if i<38 else 'D9'), 'Wrong shot')
    m = c['changes']
    check(isinstance(m,dict) and m['phrase']==PHRASES[i] and PHRASES[i] in c['ko']
          and all(type(c[k]) is int for k in ('start','count','captionStart','captionEnd',
                  'firstWord','afterWord','anchorFrame','start48','end48'))
          and all(type(m[k]) is int for k in ('frame','start48','end48','firstWord','afterWord'))
          and 0<=c['firstWord']<=m['firstWord']<m['afterWord']<=c['afterWord']
          and isinstance(m['words'],list) and len(m['words'])==m['afterWord']-m['firstWord']
          and all(isinstance(w,str) and w.strip() for w in m['words']), 'Missing word evidence')
    words = [w.replace(' ','') for w in m['words']]
    target = PHRASES[i].replace(' ','')
    check(''.join(words).count(target)==1 and target not in ''.join(words[1:])
          and target not in ''.join(words[:-1]), 'Ambiguous or padded anchor')
    a,b = (m['start48']+799)//800, (m['end48']+799)//800
    check(0<=c['start48']<=m['start48']<m['end48']<=c['end48']
          and 0<=c['start']<=c['captionStart']==(c['start48']+799)//800
          and c['captionStart']<=c['anchorFrame']==m['frame']==a<b<=c['captionEnd']
          and c['captionEnd']==(c['end48']+799)//800<=c['start']+c['count'], 'Invisible word')
    return a,b


def ticks(c):
    """One 0..60 position per picture. The two shin impacts straddle the named word."""
    a,b = _edges(c)
    i = c['id']
    start = c['captionStart']
    end = c['captionEnd']
    # (first output frame, first pose there). Adjacent real word edges are
    # fixed. Interpolate only the available Unity poses between these edges.
    stops = {34:[(a,60)], 37:[(a,13),(b,16)], 39:[(a,50)], 40:[(a,10)],
             41:[(a,19),(b,33)]}.get(i,[])
    knots = [(start,0), *stops, (end,61)]
    result = [0]*(start-c['start'])
    for (f,p),(g,q) in zip(knots,knots[1:]):
        count = g-f
        check(count>=1 and (count>=2 or p+1==q), f'Insufficient frames around cue {i}')
        result.extend(p+(q-1-p)*j//max(1,count-1) for j in range(count))
    result.extend([60]*(c['start']+c['count']-end))
    check(len(result)==c['count'] and result[0]==0 and result[-1]==60,'Bad support exposure')
    return result


def _first(archive,trial,item):
    t,tread = FIRST[trial][item]
    frames = archive[trial]
    check(prep.support((frames[k] for k in range(t+1)),item)==(t,tread), 'First impulse changed')
    hits = [(j,h) for j,h in enumerate(frames[t]['hits']) if h['item']==item and
            h['method']=='solver' and h['normal']['y']>0 and h['impulse']['y']>0]
    check(len(hits)==1 and hits[0][1]['tread']==tread, 'Ambiguous support')
    j,h = hits[0]
    return t,j,vec(h['point'])


def _point(cam,p):
    x,y = map(float,project(cam,p))
    check(25<x<515 and 25<y<515, 'Support guide clipped')
    return x,y


def _impact(cam,archive,item):
    t,j,p = _first(archive,cam['trial'],item)
    check(cam['time']>=t, 'Premature support')
    # Retained rings identify the FIRST strike in world coordinates. As
    # cameras move, reproject the recorded point, not the moving limb.
    xy = _point(cam,p)
    if cam['time']==t:
        check(dist(xy,cam['contacts'][2*j:2*j+2])<.08, 'Contact projection changed')
    return dict(xy=xy, tick=t, item=item, color=MINT)


def _step(cam,archive):
    upper,lower = [_first(archive,'stepBalls',j)[2] for j in (0,1)]
    check(abs(upper[1]-lower[1]-.18)<.001, 'Wrong step height')
    x = (upper[0]+lower[0])/2
    return [_point(cam,[x,p[1],0]) for p in (upper,lower)]


def describe(row,cameras,archive,lang,*,reached):
    """Describe guides without touching image data. Only lower views receive overlays."""
    i = row['id']
    check(i in PHRASES and lang in ('ko','en') and type(reached) is bool and len(cameras)==4,
          'Unknown support panel')
    expected,t = prep.scheduled(i,row['tick'],STARTS)
    check(row==expected,'Use requested pose on corrected clock')
    source = cameras[0]
    original = states.score.pose(source['id'],source['tick'])
    check(states.visual_key(row,t)==states.visual_key(original,t), 'Incompatible comparison')
    states.verify_camera(original,t,source['frame'],cameras)
    onset = {34:33,37:40,39:35,40:36,41:48}.get(i)
    if onset is not None:
        check(reached==(t>=onset), 'Guide and spoken landmark diverge')

    def label(ko,en):
        return ko if lang=='ko' else en

    labels = [label('평지','Flat'), label('계단','Stairs')]
    bracket = None
    rings = [[],[]]
    for col,cam in enumerate(cameras[2:]):
        trial = cam['trial']
        if i<38:
            for item,(when,_) in FIRST[trial].items():
                if t>=when:
                    rings[col].append(_impact(cam,archive,item))
            if t<32:
                line = label('같은 높이에서','Same initial height')
            elif t==32:
                line = label('충격 전','Before impact')
            elif not col:
                line = label('동시에 착지','Land together')
            elif t<41:
                line = label('왼쪽 공만 착지','Left ball first')
            else:
                line = label('약 0.067초 뒤','~0.067 s later')
            if col and (i==37 or (i==36 and reached)):
                labels[1] = label('18 cm 아래','18 cm lower')
                bracket = _step(cam,archive)
        elif i==42 and reached:
            xy = _point(cam,vec(archive[trial][t]['pieces'][0]['p']))
            check(dist(xy,cam['centres'][:2])<.08,'Wrong pelvis projection')
            rings[col].append(dict(xy=xy,tick=t,item=0,color=GOLD))
            line = label('골반을 따라가요','Follow the hips')
        elif i==42 or (i==41 and reached):
            if t<FIRST[trial][11][0]:
                line = label('정강이 충격 전','No shin impact yet')
            else:
                rings[col].append(_impact(cam,archive,11))
                line = label('한 단 아래 닿음','One step lower') if col else label('평지에 닿음','Shin hits floor')
        elif t>=35:
            item = 12 if t>=36 else 9
            rings[col].append(_impact(cam,archive,item))
            line = label('다음은 왼발','Then left foot') if item==12 else label('오른발 먼저','Right foot first')
        else:
            line = label('발이 닿기 전','Before landing')
        labels.append(line)
    return dict(time=t,labels=labels,bracket=bracket,rings=rings)


def panel(rgb,row,cameras,archive,lang,*,reached):
    check(rgb.mode=='RGB' and rgb.size==(1080,1080),'Need the native four views')
    guide = describe(row,cameras,archive,lang,reached=reached)
    tile = Image.new('RGB',(984,984),INK)
    pen = ImageDraw.Draw(tile)
    for j,s in enumerate(guide['labels']):
        col,side = j%2,j//2
        x,y = col*540,side*540
        part = rgb.crop((x,y,x+540,y+540))
        if side:
            draw = ImageDraw.Draw(part)
            if col and guide['bracket']:
                (u,v),(x1,y1) = guide['bracket']
                for ink,width in ((INK,12),(GOLD,6)):
                    draw.line([(u-13,v),(u+13,v)],ink,width)
                    draw.line([(u,v),(x1,y1)],ink,width)
                    draw.line([(x1-13,y1),(x1+13,y1)],ink,width)
            for mark in guide['rings'][col]:
                ring(draw,mark['xy'],mark['color'],20)
        tile.paste(part.resize((432,432),Image.Resampling.LANCZOS),(60+432*col,60+492*side))
        text(pen,276+432*col,29+492*side,s,PAPER if side else (MINT,GOLD)[col])
    for y in (60,552):
        pen.line((492,y,492,y+431),INK,width=5)
    return tile
