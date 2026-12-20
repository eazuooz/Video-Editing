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
        label,note,msg = 'Flag 끄기','대기 자세로 돌아옵니다','False Pose가 연결된 아래쪽 선을 보세요'
    else:
        # The recording is not a timed comparison. Only animate the inputs
        # for the viewer to try, keeping the actual preview on the left.
        change = cue(row,1)+.57*(cue(row,2)-cue(row,1))
        restore = cue(row,4)+.36*(1-cue(row,4))
        value = '0.0' if u<change else '0.3' if u<restore else '1.0'
        marker(im,(x+438,y+275,x+650,y+375),GOLD)
        for a,b in [(604,299),(611,352)]:
            box(im,(x+a-21,y+b-14,x+a+21,y+b+14),'#101416',2,GOLD,2)
            tx(im,(x+a,y+b),value,20,GOLD,'mm')
        label,note = 'Blend Time','두 방향의 전환 시간을 함께 바꿔 보세요'
        msg = '직접 비교     0초    →    0.3초' if u<cue(row,4) else '실습 후 두 값 모두 1초로 복원'
    tx(im,(960,818),msg,36,ivory,'mm')
    return im,label,note
