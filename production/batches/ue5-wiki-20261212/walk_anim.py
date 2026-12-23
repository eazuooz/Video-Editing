"""Show the preview and its per-instance control from the same wiki video frame."""
from PIL import Image
from opening import tx, box, ln, ivory
from visuals_gap import motion_state

BLEND = (25, 26)
STATES = (37, 38)
CLIPS = BLEND + STATES
GOLD, MINT = '#FFDA73', '#7DDFBF'
BG, SUB = '#14191D', '#B2C3CC'


def cue(row, i):
    return row['cues'][i][0] / (row['frames'] - 1)


# A different picture for one guide step, or a repaired copy of the scene's
# own capture. Key (scene, step index), or (scene, None) for every step of
# the scene that has no entry of its own.
#   cap   capture number of this lesson, or the stem of another registered one
#   crop  box in capture pixels
#   zoom  show the crop alone on the dark page at this scale, full frame.
#         Without it the picture is staged like the scene: graph patch, dock or full.
#   wipe  boxes cleared back to the empty graph (a state the wiki did not capture)
# The rects in visuals_gap.ANIM stay in the pixels of the capture named here.
PAGE = '#16191D'
SEQUENCER = dict(cap='5.1-71', crop=(0, 0, 1160, 267), zoom=1.6)
EVENTS = dict(cap=8, crop=(330, 395, 1000, 745))
BROWSER = dict(cap=12, crop=(0, 612, 1418, 1188))
ENTRY = dict(cap=46, wipe=[(166, 44, 745, 146)])
ENTRY_IDLE = dict(cap=46, wipe=[(399, 44, 745, 146)])
VARIABLES = dict(cap=30, crop=(0, 620, 560, 1197))
DETAILS = dict(cap=30, crop=(1725, 90, 2241, 600))
SHOTS = {
    (2, None): SEQUENCER,
    (4, 0): SEQUENCER, (4, 1): SEQUENCER, (4, 2): dict(cap=1, zoom=2.6),
    (5, 3): dict(cap=3),
    (7, 0): dict(cap=3), (7, 1): dict(cap=4, zoom=3.0), (7, 2): dict(cap=4, zoom=3.0),
    (8, 0): EVENTS, (8, 1): EVENTS, (8, 2): dict(cap=8, crop=(0, 0, 700, 96)),
    (9, None): dict(cap=37, crop=(0, 0, 553, 515)), (9, 4): dict(cap=9, crop=(140, 36, 940, 640)),
    (11, 0): dict(cap=5), (11, None): BROWSER,
    (12, None): dict(cap=13),
    (14, 2): dict(cap=54, crop=(322, 566, 975, 686)),
    (17, None): dict(cap=23, crop=(0, 0, 720, 398)),
    (20, None): dict(cap=26), (21, None): dict(cap=28), (24, None): dict(cap=34),
    (22, 0): VARIABLES, (22, 1): VARIABLES, (22, None): DETAILS,
    (29, 0): dict(cap=40, crop=(520, 10, 1000, 200)), (29, 1): ENTRY, (29, 2): ENTRY,
    (29, None): ENTRY_IDLE,
    (31, 0): dict(cap=54, crop=(322, 100, 975, 164)), (31, 1): ENTRY_IDLE,
    (33, 0): dict(cap=46), (33, None): dict(cap=49),
    (40, None): EVENTS,
}
# The wiki's redrawn graphs mark every pose pin with a white square and carry
# the label '1:1 줌'. The editor captures show a small figure and 'Zoom 1:1'.
PINS = {13: [(166, 94)], 20: [(167, 98), (523, 148), (148, 249)],
        26: [(167, 98), (482, 110), (661, 110), (482, 142), (891, 174), (148, 249)]}
PINS[28] = PINS[34] = PINS[26]
LABEL = {20: 797, 26: 1118, 28: 1118, 34: 1118, 49: 909}
CLEAN = {46: (150, 20)}       # an empty row and column of that capture's grid


def repaired(cap, pic, snap):
    if cap in LABEL:
        x = LABEL[cap]
        edge = pic.crop((x - 4, 7, x - 3, 30))
        pic.paste(edge.resize((pic.width - x - 2, 23)), (x - 1, 7))
    if cap in PINS:
        # The real pin of False Pose in 5.4-27, as a mask on the node's own grey.
        mark = snap('5.4', 27).crop((352, 249, 377, 274)).convert('L')
        mark = mark.point(lambda v: min(255, max(0, (v - 40) * 2))).resize((18, 18), Image.Resampling.LANCZOS)
        for x, y in PINS[cap]:
            ends = Image.new('RGB', (1, 2))
            ends.putpixel((0, 0), pic.getpixel((x + 8, y - 2)))
            ends.putpixel((0, 1), pic.getpixel((x + 8, y + 17)))
            pic.paste(ends.resize((18, 18), Image.Resampling.BILINEAR), (x - 1, y - 1))
            pic.paste(Image.new('RGB', (18, 18), '#FFFFFF'), (x - 1, y - 1), mark)
    return pic


def wiped(cap, pic, boxes):
    import numpy as np
    row, col = CLEAN[cap]
    a = np.asarray(pic).astype(int)
    for l, t, r, b in boxes:
        a[t:b, l:r] = a[row:row + 1, l:r] + a[t:b, col:col + 1] - a[row, col]
    return Image.fromarray(a.clip(0, 255).astype('uint8'))


def shot(n, idx, snap, focus):
    spec = SHOTS.get((n, idx)) or SHOTS.get((n, None))
    if not spec:
        return None
    cap = spec['cap']
    pic = repaired(cap, snap('5.4', cap).copy(), snap)
    if 'wipe' in spec:
        pic = wiped(cap, pic, spec['wipe'])
    l, t, r, b = spec.get('crop') or (0, 0, *pic.size)
    pic = pic.crop((l, t, r, b))
    dx, dy = -l, -t
    zoom = spec.get('zoom')
    if zoom:
        page = Image.new('RGB', (round(1920 / zoom), round(914 / zoom)), PAGE)
        ox, oy = (page.width - pic.width) // 2, (page.height - pic.height) // 2
        page.paste(pic, (ox, oy))
        pic, dx, dy = page, dx + ox, dy + oy
    if focus:
        focus = (focus[0] + dx, focus[1] + dy, focus[2] + dx, focus[3] + dy)
    return pic, focus, bool(zoom)


def take(n, row, u):
    # 60 Hz timeline. Actual Flag rises at 132 and falls at 334.
    if n == 25:
        start = cue(row, 2)
        marks = [(0, 9), (start, 121), (start + .10*(cue(row, 3)-start), 132),
                 (cue(row, 3), 222), (1, 312)]
    elif n == 26:
        marks = [(0, 312), (cue(row, 1)*.44, 334), (cue(row, 1), 385), (1, 461)]
    elif n == 37:
        marks = [(0, 4), (1, 116)]
    elif n == 38:
        marks = [(0, 116), (cue(row, 1)*.35, 132), (cue(row, 2), 238), (1, 330)]
    elif n == 1:
        marks = [(0, 66), (cue(row, 1)*.24, 132), (cue(row, 1), 301),
                 (cue(row, 2), 350), (1, 461)]
    else:
        marks = [(0, 75), (cue(row, 1)*.26, 132), (cue(row, 1), 334), (1, 461)]
    for (a,x),(b,y) in zip(marks,marks[1:]):
        if u <= b:
            return round(x+(y-x)*(u-a)/(b-a))
    return marks[-1][-1]


def blend(n,row,u,pic,graph,marker):
    # The wiki clip shows a state machine. Reuse ONLY the two native-size
    # observations; show the blend-node wiring separately as an illustration.
    checked,_ = motion_state(pic)
    c = GOLD if checked else MINT
    im = Image.new('RGB',(1920,1080),BG)
    tx(im,(34,69),'Anim Preview Editor',30,ivory)
    tx(im,(379,69),'AnimGraph    /    Blend Poses by bool',34,ivory)
    tx(im,(1881,69),'Edit Selected Instance',27,ivory,'rm')
    ln(im,[(37,120),(1883,120)],'#46535A',2)
    im.paste(pic.crop((4,134,319,355)),(34,222))
    im.paste(pic.crop((978,452,1275,649)),(1586,222))
    tx(im,(34,175),'프리뷰',28,SUB)
    tx(im,(1586,175),'현재 인스턴스',28,SUB)
    tx(im,(189,511),'걷기' if checked else '대기',47,c,'mm')
    tx(im,(1733,511),'Flag   ON' if checked else 'Flag   OFF',40,c,'mm')
    pane=graph.crop((554,68,1710,645))
    x,y=379,129
    im.paste(pane,(x,y+46))
    # Remove the baked-in trace of Walk before drawing the selected input.
    box(im,(x+322,y+178,x+390,y+211),'#242424',0)
    ln(im,[(x+319,y+195),(x+391,y+195)],'#656C70',2)
    points=[]
    for i in range(41):
        v=i/40
        a,b = (319+72*v,195) if checked else (308+83*v,412-166*(3*v*v-2*v*v*v))
        points.append((round(x+a),round(y+b)))
    ln(im,points,c,6)
    marker(im,(x+78,y+113,x+319,y+252) if checked else (x+104,y+329,x+307,y+466),c)
    tx(im,(x+430,y+548),'True Pose   →   Walk' if checked else 'False Pose   →   Idle',38,c)
    if n==25 and u<cue(row,2):
        marker(im,(1589,248,1741,275),MINT)
    else:
        marker(im,(1595,341,1738,368),c)
    if n==25:
        if cue(row,2)<u<cue(row,3):
            marker(im,(148,336,235,419),GOLD)
        label = 'Flag 켜기' if u>=cue(row,2) else 'Edit Selected Instance'
        note = '지금 미리 보는 캐릭터에만 적용' if u>=cue(row,3) else '오른쪽 체크와 왼쪽 발을 함께 보세요'
        msg = '현재 인스턴스에서 값을 바꿔 보세요' if u<cue(row,2) else '같은 그래프에서 들어오는 포즈가 바뀝니다'
    elif u<cue(row,1):
        label,note = 'Flag 끄기','대기 자세로 돌아옵니다'
        msg = '체크를 풀면 아래쪽 False Pose로 바뀝니다' if checked else 'False Pose가 연결된 아래쪽 선을 보세요'
    else:
        # The recording is not a timed comparison. Only animate the inputs
        # for the viewer to try, keeping the actual preview on the left.
        change = cue(row,2)
        restore = cue(row,4)+.36*(1-cue(row,4))
        value = '0.0' if u<change else '0.3' if u<restore else '1.0'
        marker(im,(x+438,y+275,x+650,y+375),GOLD)
        for a,b in [(604,299),(611,352)]:
            box(im,(x+a-21,y+b-14,x+a+21,y+b+14),'#101416',2,GOLD,2)
            tx(im,(x+a,y+b),value,20,GOLD,'mm')
        label,note = 'Blend Time','두 방향의 전환 시간을 함께 바꿔 보세요'
        msg = ('먼저 0초   ·   Flag를 켜고 끄며 무릎을 보세요' if u<change else
               '이번에는 0.3초   ·   같은 동작을 다시 시험해 보세요' if u<cue(row,4) else '실습 후 두 값 모두 1초로 복원')
    tx(im,(960,818),msg,36,ivory,'mm')
    return im,label,note
