"""Follow the same mini-game through setup, scoring, and the last exercise."""
from PIL import ImageDraw
from opening import tx, box, ln, ramp, ivory

GOLD = '#FFDD71'
MINT = '#74E0BC'
DARK = '#0F252B'
LEFT, RIGHT = (33, 27, 280, 124), (1642, 27, 1892, 124)
CLIPS = {18: 38, 35: 38, 44: 48, 45: 48}
GRAPHS = {39, 43, 47, 48}


def cue(row, i):
    return row['cues'][i][0] / (row['frames'] - 1)


def at(row, i, u):
    return (u - cue(row, i)) / ((cue(row, i+1) if i+1 < len(row['cues']) else 1) - cue(row, i))


def take_frame(n, row, u):
    # Only show what the capture actually did. The return trip is an exercise.
    if n == 1:
        # Actual reading with 100 ms lead. Keep counts 1/2/3 on the words
        # 하나, 둘, 셋. Scene 46 replays the final pickup at a slower pace.
        cuts = [(0, 63), (21/650, 74), (53/650, 141), (76/650, 207), (286/650, 250), (1, 343)]
    elif n == 18:
        cuts = [(0, 18), (cue(row, 3), 104), (1, 137)]
    elif n == 35:
        cuts = [(0, 22), (cue(row, 1)*.66, 61), (cue(row, 2), 95), (1, 151)]
    elif n == 44:
        cuts = [(0, 28), (cue(row, 1)*.84, 74), (cue(row, 2), 111), (1, 134)]
    else:
        cuts = [(0, 190), (cue(row, 1)*.62, 207), (cue(row, 2), 227), (1, 249)]
    for (start, a), (end, b) in zip(cuts, cuts[1:]):
        if u <= end:
            return round(a + (b-a)*(u-start)/(end-start))
    return cuts[-1][1]


def demo(n, row, im, u, f, highlight):
    if n == 18:
        if u < cue(row, 3):
            # The camera advances, so the three positions are time-dependent.
            keys = [(18, 382, 453, 810, 342, 1588, 396),
                    (60, 379, 456, 807, 348, 1586, 396),
                    (90, 399, 468, 801, 354, 1565, 402),
                    (120, 464, 495, 794, 366, 1513, 414),
                    (137, 535, 520, 793, 375, 1473, 426)]
            a, b = next((a,b) for a,b in zip(keys,keys[1:]) if a[0] <= f <= b[0])
            p = (f-a[0])/(b[0]-a[0])
            for i in (1, 3, 5):
                x, y = [round(a[j]*(1-p)+b[j]*p) for j in (i, i+1)]
                q = ramp(f, 24+(i-1)*6, 34+(i-1)*6)
                if q <= 0:
                    continue
                h = round(21*q)
                for color, width in [(DARK, 14), (GOLD, 7)]:
                    ln(im, [(x-h, y-28-h), (x, y-28), (x+h, y-28-h)], color, width)
            return 'Sphere Move', '서로 다른 세 곳에서 같은 플레이어를 추적'
        highlight(im, LEFT)
        highlight(im, RIGHT)
        return '다음 단계', '시간과 개수를 언제 멈출까?'
    if n == 35:
        items = cue(row, 1) <= u < cue(row, 2)
        highlight(im, RIGHT if items else LEFT)
        return ('ITEM', '줍지 않으면 그대로') if items else ('TIME', '게임이 진행되는 동안 증가')
    if n == 44:
        if f < 74:
            highlight(im, (650, 460, 816, 729), MINT)
            return '첫 번째 원뿔', '닿기 전에는 0개'
        highlight(im, RIGHT)
        if u < cue(row, 2):
            return 'ITEM  1', '첫 번째 원뿔을 획득'
        # The player continues moving in the recording. Mark the place to
        # test, never animate a return path as though one had been recorded.
        x, y = round(709 - .45*(f-111)), round(698+.24*(f-111))
        draw = ImageDraw.Draw(im)
        for a in range(0, round(360*ramp(at(row, 2, u), 0, .46)), 24):
            for color, w in [(DARK, 12), (MINT, 6)]:
                draw.arc((x-84,y-36,x+84,y+36), a, a+18, fill=color, width=w)
        if at(row, 2, u) > .44:
            box(im,(x+117,y-39,x+516,y+39),DARK,8)
            tx(im,(x+316,y),'다시 밟아 볼 자리',35,MINT,'mm')
        return '직접 확인', '돌아와도 1개가 유지될까요?'
    if f < 207:
        highlight(im, RIGHT)
        return '세 번째 원뿔', '닿기 직전'
    if u >= cue(row, 2):
        highlight(im, (1185, 378, 1383, 629), MINT)
        highlight(im, LEFT)
        return '3개 ≠ 4개', '하나 남았으므로 게임은 계속 진행'
    highlight(im, RIGHT)
    return 'ITEM  3', '세 번째 원뿔을 획득'


MOVE = (0, 16, 1336, 557)  # Sphere Move in 7.4-15 up to the multiply node


def place(w, h):
    """Scale and corner of a graph picture, as walk_frames.stage puts it."""
    f = min(2.24, 1800/w, 715/h)
    return f, (1920-round(w*f))//2, 152+(758-round(h*f))//2


def inside_hit(src, whole):
    """7.4-36 wires a level Sphere into Target, but inside Sphere Hit the
    node receives the function's Actor input (7.4-06, scene 7). Take the
    level reference away and let both wires arrive from the left."""
    im = src.copy()
    assert im.size == (1210, 348) and whole.size == (1752, 485)
    dx = 1357  # the same node in 7.4-06
    im.paste(whole.crop((43+dx, 153, 281+dx, 202)), (43, 153))   # body without the wire across it
    im.paste(whole.crop((42+dx, 99, 70+dx, 111)), (42, 99))      # connected exec pin
    im.paste(im.crop((0, 64, 42, 128)), (0, 112))                # loop left of the node
    tile = im.crop((240, 200, 256, 216))
    for x in range(128, 224, 16):                                # lower edge and its shadow
        im.paste(tile, (x, 200))
    im.paste(im.crop((932, 216, 1146, 280)), (36, 216))          # the Sphere reference
    px = im.load()
    for x in range(42):
        shade = min(1, px[x, 120][0]/34)
        for y, ink in [(103, (107,)*3), (104, (246,)*3), (105, (246,)*3), (106, (107,)*3),
                       (135, (11, 133, 187)), (136, (14, 123, 171))]:
            px[x, y] = tuple(round(v*shade) for v in ink)
    box(im, (44, 222, 300, 264), DARK, 6)
    tx(im, (172, 243), 'Actor 입력  →  Target', 20, GOLD, 'mm')
    return im


def clear_labels(src, clean):
    """7.4-41 draws its red boxes through the Msg Value labels and pins. The
    same node is whole in 7.4-36: take label, pins and box from there and
    keep each node's own text field."""
    im = src.copy()
    assert im.size == (867, 520) and clean.size == (1210, 348)
    for dy, narrower in [(-2, 0), (243, 7)]:
        field = src.crop((500, 112+dy, 612, 133+dy))
        im.paste(clean.crop((861, 86, 1032, 146)), (467, 86+dy))
        im.paste(clean.crop((1032, 86, 1072, 146)), (638-narrower, 86+dy))
        im.paste(field, (500, 112+dy))
    return im

def patch(n, idx, src, other, get):
    """The capture one step shows, corrected where the wiki picture and the
    narration disagree. Returns the picture and whether it is a reference."""
    if (n, idx) == (24, 2):
        # 7.4-22 is the tick row without the temporary Set. Its first call is
        # enough here and reads twice as large as the whole row.
        return src.crop((0, 0, 830, 352)), other
    if other:
        return src, other
    # Dense pictures: show the rows or the half a step talks about, at about
    # twice the size. The rects in visuals7 are in thousandths of these cuts.
    if n == 13:
        return src.crop((0, 0, 1015, 440) if idx == 0 else (0, 425, 1015, 865)), other
    if n == 41:
        return src.crop((0, 0, 1060, 501)), other
    if n == 42:
        return src.crop((780, 0, 2060, 330)), other
    if n == 40:
        return clear_labels(src, get('7.4-36.png')), other
    if n == 36:
        return inside_hit(src, get('7.4-06.png')), other
    if n == 47:
        # The force now lives in Sphere Move and reads the Actor input. Its
        # own graph (scene 16) also still shows the starting value 10.
        return get('7.4-15.png').crop(MOVE), other
    return src, other


def beat_times(n, row):
    """Match the gesture to its cue, including the two mentions of 'four'."""
    starts = {39: [0, 3, 4], 43: [0, 2], 47: [0, 2], 48: [0, 2, 4]}
    return [row['cues'][i][0]/60 for i in starts[n]]


def graph(n, row, im, u, j, cursor):
    if n == 39:
        # Under the corresponding getter, increment, setter and comparison.
        for i, (x, text, when) in enumerate([(444,'저장된 값  3',0), (842,'3 + 1',1),
                                              (1120,'4 저장',3), (1408,'4 == 4',4)]):
            if u < cue(row, when):
                continue
            box(im,(x-116,805,x+116,879),DARK,8)
            tx(im,(x,842),text,32,MINT if i>=2 else GOLD,'mm')
            if i:
                tx(im,([0,648,981,1262][i],842),'→',31,ivory,'mm')
        return cursor
    if n == 43:
        # The wiki shows the final disconnected state. Show the incoming
        # execution link before cutting it, without disturbing the Actor wire.
        a=(337,428)
        b=(749,428)
        p=at(row,2,u)
        if p<.57:
            ln(im,[a,b],ivory,5)
            d=ImageDraw.Draw(im)
            for x,y in (a,b):
                d.polygon([(x-7,y-9),(x-2,y-9),(x+8,y),(x-2,y+9),(x-7,y+9)],fill=ivory)
        if 0<=p<=1:
            if p>.49:
                radius=round(12+23*ramp(p,.49,.85))
                x,y=b
                ImageDraw.Draw(im).ellipse((x-radius,y-radius,x+radius,y+radius),outline=GOLD,width=4)
            return b
        return cursor
    if n==47:
        # Sphere Move (7.4-15) shows the three original value fields. Enter
        # 18 over them only when the narration reaches it.
        p=at(row,2,u)
        s,x0,y0=place(MOVE[2]-MOVE[0],MOVE[3]-MOVE[1])
        for i,(cx,axis) in enumerate([(1080,'X'), (1132,'Y'), (1185,'Z')]):
            x=x0+round((cx-MOVE[0])*s)
            y=y0+round((312-MOVE[1])*s)
            start=.31+i*.19
            active=start<=p<start+.19
            value='10.0' if p<start+.09 else '18.0'
            edge=GOLD if active else '#B8B8B8'
            box(im,(x-24,y-14,x+24,y+14),'#125B92' if active else '#212121',2,edge,2)
            tx(im,(x,y),value,17,ivory,'mm')
            if active:
                cursor=(x+10,y+7)
            xp=1207+208*i
            box(im,(xp,y+111,xp+191,y+186),DARK,8,edge,2 if active else 1)
            tx(im,(xp+28,y+147),axis,32,MINT)
            tx(im,(xp+159,y+147),value,33,GOLD if active else ivory,'rm')
        return cursor
    if j==1:
        # Placement exercise, not a fifth actor already in the source map.
        x,y=1012,670
        q=ramp(at(row,2,u),.02,.74)
        d=ImageDraw.Draw(im)
        for col,w in [(DARK,12),(GOLD,6)]:
            d.arc((x-53,y-19,x+53,y+19),-90,-90+round(360*q),fill=col,width=w)
            for dx in [-50,50]:
                ln(im,[(x+dx,y),(round(x+dx*(1-q)),y-round(143*q))],col,w)
        if q>.98:
            box(im,(x-198,y+54,x+198,y+129),DARK,8)
            tx(im,(x,y+90),'다섯 번째 배치 예시',34,GOLD,'mm')
        return (x+57,y-25)
    if j==2:
        # The equality node and its input in the same graph used in scene 39.
        x,y=1375,626
        p=at(row,4,u)
        if p>.24:
            box(im,(x-11,y-12,x+11,y+12),'#135789',2,GOLD,2)
            tx(im,(x,y),'5',17,ivory,'mm')
        box(im,(1195,785,1621,868),DARK,8)
        tx(im,(1408,826),'목표 개수     4   →   5' if p>.24 else '기존 목표     4',36,GOLD,'mm')
        return (x+15,y+7)
    return cursor
