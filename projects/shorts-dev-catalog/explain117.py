"""No answer appears on the instruments before the corresponding spoken phrase.
The two 1080-by-540 sensor panels are unmarked Unity outputs. All measurements
use native coordinates before resizing. Caption timing is handled separately.
"""
from math import radians,cos,sin
from PIL import Image,ImageDraw
import score117 as score
from guide117 import INK,WHITE,MINT,GOLD,CORAL,text,arrow


def labels(view,c):
    """c is the last cue whose selected whole-word onset has occurred."""
    if view==1:
        return '같은 풍차  ·  같은 순간','두 점을 8배 확대' if c<5 else '순간을 찍은 점|잠깐 열린 셔터'
    if view==2:
        return ('노란 점 한 바퀴' if c<8 else '한 바퀴  ·  사진 24장',
                '같은 날개 끝을 확대' if c<9 else '한 장 간격은 1/24초')
    if view==3:
        return ('이웃한 두 사진의 중심' if c<11 else '중심 사이 15°',
                '첫 사진|다음 사진' if c<12 else '첫 사진의 흔적|다음 사진')
    if view==4:
        return ('셔터가 열려 있는 동안' if c<16 else '한 장 간격 1/24초  ·  열린 시간 1/48초',
                '순간|빛을 모은 결과' if c<17 else '순간|날개가 간 길 7.5°')
    if view==5:
        return ('두 순간을 따로 그리면' if c<21 else '초당 30장  ·  순간만 그리기',
                '첫 번째 점|그 다음 점' if c<22 else '중심 사이 간격 12°')
    if view==6:
        return ('같은 속도로 도는 두 날개' if c<28 else '순간만 그리기|모션 블러',
                '각 점을 따라가며 8배 확대' if c<26 else '또렷한 점|짧은 흔적')
    if view==7:
        return ('차 옆의 별을 보세요' if c<33 else '카메라 고정  ·  차만 이동',
                '별|기둥' if c<34 else '별은 오른쪽으로|기둥은 제자리')
    if view==8:
        return ('카메라도 차를 따라가면' if c<36 else '차와 카메라가 같은 속도',
                '별|기둥' if c<36 else '별은 제자리|'+('기둥' if c<37 else '기둥은 왼쪽으로'))
    if view==9:
        return '실패 실험  ·  화면 전체를 똑같이 흐리기','별 끝 5배 확대|기둥 5배 확대'
    if view==10:
        if c>=45:
            return '같은 순간의 별을 5배 확대','전체를 흐리면|움직인 만큼만'
        return ('별과 기둥을 따로 재기' if c<42 else '셔터가 열린 1/60초 동안',
                ('별' if c<44 else '별 0픽셀')+'|'+('기둥' if c<43 else '기둥 왼쪽 16픽셀'))
    if view==11:
        return ('두 날개가 초당 한 바퀴' if c<49 else '초당 30장|초당 60장',
                '지금 점과 다음 점을 비교' if c<50 else '간격 12°|간격 6°')
    if view==12:
        return ('둘 다 초당 60장' if c<51 else '초당 한 바퀴|초당 두 바퀴',
                '다음 점은 어디일까요?' if c<52 else '간격 6°|간격 12°')
    if view==13:
        return ('다음 장까지의 시간을 원으로' if c<57 else '다음 장까지 절반만 열기',
                '한 장 간격|노란 점의 흔적' if c<59 else '셔터 각도 180°|노란 점의 흔적')
    if view==14:
        return ('셔터 각도 180°  ·  같은 회전 속도',
                ('왼쪽' if c<61 else '30장/초  ·  1/60초')+'|'+('오른쪽' if c<62 else '60장/초  ·  1/120초'))
    if view==15:
        return ('30장/초  ·  셔터 '+('180°' if c<64 else '90°')+'|60장/초  ·  셔터 180°',
                '한 장 안의 흔적은?' if c<65 else '같은 노출 시간 1/120초')
    if view==16:
        return '차는 같은 속도  ·  셔터만 바꾸기','위는 별  ·  아래는 기둥의 흔적'
    raise ValueError(view)


def ring(d,x,y,r,col=MINT):
    box=(x-r,y-r,x+r,y+r)
    d.ellipse(box,outline=INK,width=9)
    d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline=col,width=5)


def frame(d,x,y,w,h,col):
    d.rounded_rectangle((x+4,y+4,x+w-5,y+h-5),10,outline=col,width=6)


def sweep(d,phase,open_half):
    x,y=276,764
    box=(x-134,y-134,x+134,y+134)
    d.ellipse(box,fill=INK,outline=WHITE,width=5)
    if open_half:
        d.pieslice(box,0,180,fill='#117762',outline=MINT,width=6)
    a=radians(phase*360-90)
    d.line((x,y,x+119*cos(a),y+119*sin(a)),fill=GOLD,width=8)
    d.ellipse((x-10,y-10,x+10,y+10),fill=WHITE)


def gap(d,x,step):
    # Same circumference scale in both panels. Zero is fixed on the left.
    # These angular ticks are a ruler, independent of the tracking loupe below.
    d.rounded_rectangle((x-195,579,x+195,715),12,fill=INK)
    for k,word in enumerate(('지금','다음')):
        text(d,x-98+196*k,610,word,GOLD if k==0 else MINT,33,172,False)
    start=x-120
    d.line((start,682,x+120,682),fill=WHITE,width=4)
    for i in range(13):
        u=start+20*i
        d.line((u,682,u,682+(15 if i%6==0 else 7)),fill=WHITE,width=3)
    d.ellipse((start-11,647,start+11,669),fill=GOLD)
    u=start+20*step
    d.ellipse((u-12,646,u+12,670),outline=MINT,width=6)


def marks(d,row,c,lanes,view):
    if view==13:
        d.rectangle((60,552,488,983),fill=INK)
        sweep(d,row['phase'] if row['id']!=56 or c>=56 else 0,c>=57)
        return
    if view==4:
        phase=0 if c<16 else .5 if c<17 else 1
        x=708+1024*sin(radians((phase-.5)*lanes[1]['sweep']))
        d.polygon([(x,727),(x-16,698),(x+16,698)],fill=GOLD)
        text(d,708,640,('열림','중간','닫힘')[int(phase*2)],GOLD)
        return
    if view==6 and c>=24:
        frame(d,60 if c<26 else 492,60,432,432,MINT if c<26 else GOLD)
    for j,lane in enumerate(lanes):
        x=276+j*432
        if view in (1,2,3) or (view==5 and c>=22) or (view==11 and c>=50) or (view==12 and c>=52):
            px,py=lane['tipXY']
            ring(d,x+.8*(px-270),60+.8*py,22)
        if (view==11 and c>=49) or (view==12 and c>=51):
            gap(d,x,lane['step'])
        if (view==3 and c>=11 and j==0) or (view==5 and c>=22 and j==0) or (view==11 and c>=49) or (view==12 and c>=51):
            a=lane['center']-90
            d.arc((x-179,97,x+179,455),a,a+lane['step'],fill=GOLD,width=8)
            b=radians(a+lane['step'])
            ring(d,x+179*cos(b),276+179*sin(b),12,GOLD)
        if (view==1 and c==5 and j==1) or (view==3 and c>=12 and j==0):
            frame(d,x-216,552,432,432,GOLD)
        if (view==14 and c>=61+j) or (view==15 and c>=65):
            text(d,x,640,f"날개가 간 길 {lane['sweep']:g}°",GOLD,36,410)


def post_marker(row):
    if row['id']!=37:
        raise ValueError('Only the tracking pass has this post')
    return 988-32*(row['tick']//2)


def car(d,row,c,lanes):
    view=row['view']
    lane=lanes[0]
    if view==16:
        for j,l in enumerate(lanes):
            x=204+288*j
            if c>=66+j:
                value=abs(l['postTravel'])
                text(d,x,766,f"흔적 {value:g}픽셀" if value else "번짐 없음",MINT,34,265)
            if c==69:
                frame(d,x-144,552,288,191,GOLD)
            if j:
                d.line((x-144,552,x-144,983),fill=INK,width=6)
        return
    if view==7:
        ring(d,60+.8*lane['star'],308,46,GOLD)
        if c>=34:
            arrow(d,60+.8*lane['star']-34,228,68)
    if view==8 and c>=36:
        ring(d,492,308,46,GOLD)
        # A post repeats every 288 sensor pixels. Follow one unwrapped post,
        # dropping its mark before it leaves instead of jumping to the next one.
        if c>=37:
            x=60+.8*post_marker(row)
            if 146<x<906:
                arrow(d,x+34,98,-68)
    if view==9 and c>=40:
        frame(d,60,552,432,432,CORAL)
    if view==10:
        if 42<=c<45:
            d.rounded_rectangle((304,414,680,475),8,fill=INK)
            d.line((320,444,664,444),fill=WHITE,width=7)
            d.line((406,444,578,444),fill=MINT,width=20)
            for u in (320,664):
                d.line((u,426,u,462),fill=WHITE,width=6)
        if c>=45:
            frame(d,60,552,432,432,CORAL)
            frame(d,492,552,432,432,MINT)
        else:
            if c>=43:
                arrow(d,740,595,4*lane['postTravel'])
            if c>=44:
                ring(d,276,595,14)


def source_cue(i,spoken):
    if i in (45,46):
        return 43
    if i==63 or (i==64 and not spoken):
        return 61
    return i


def panel(rgb,row,spoken,*,cue=None,wrong=None):
    if rgb.size!=(1080,1080) or rgb.mode!='RGB' or type(spoken) is not bool:
        raise ValueError('Need an unmarked RGB pilot and a whole-word state')
    lanes=score.validate(row)
    i=row['id'] if cue is None else cue
    view=score.VIEWS[i]
    if i in (45,46):
        if row!=score.pose(43,30):
            raise ValueError('Use D10 at the same instant as the D9 still')
    elif source_cue(i,spoken)!=row['id']:
        raise ValueError('Wrong exposure for this cue')
    c=i if spoken else i-1
    if c<score.CUES[view-1][0]:
        c=0
    out=Image.new('RGB',(984,984),INK)
    d=ImageDraw.Draw(out)
    for k,head in enumerate(labels(view,c)):
        y=60+492*k
        out.paste(rgb.crop((0,540*k,1080,540*(k+1))).resize((864,432),Image.Resampling.LANCZOS),(60,y))
        if '|' in head:
            left,right=head.split('|')
            for x,s in ((276,left),(708,right)):
                text(d,x,y-32,s,WHITE,36,410,False)
        else:
            text(d,492,y-32,head,WHITE,36,850,False)
    if view!=16:
        d.line((492,552,492,983),fill=INK,width=6)
    if view==10 and c>=45:
        if wrong is None or wrong.size!=rgb.size or wrong.mode!='RGB' or row['lanes']!=score.pose(40,30)['lanes']:
            raise ValueError('Comparison requires D9 and D10 with equal shutter and centre time')
        for x,src in ((60,wrong),(492,rgb)):
            out.paste(src.crop((0,540,540,1080)).resize((432,432),Image.Resampling.LANCZOS),(x,552))
    if row['road']:
        car(d,row,c,lanes)
    else:
        marks(d,row,c,lanes,view)
    return out
