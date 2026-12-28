"""Graphics review. Compare what players see to contact, lighting and outcome."""
import json
from pathlib import Path

from PIL import ImageOps
from early import BG, G, GRID, M, R, WHITE, Y, CaptureFrame as Frame

PLAN=json.loads(Path(__file__).with_name('edit-blueprint.json').read_text(encoding='utf-8-sig'))
SHOTS={a['id']:a for a in PLAN['scenes']}
REFERENCE_SECONDS={s: (10 if s=='31' else 21) for s in SHOTS}
CUE_FRAMES={}
TAG={'zang':'스트리트 파이터 6', 'reach':'Unity  ·  사거리 실험', 'box':'Unity  ·  후속타 실험',
     'gardenoverview':'언리얼  ·  정원', 'meadowoverview':'언리얼  ·  네온 숲',
     'solid':'언리얼  ·  재질 비교', 'surface':'언리얼  ·  명암 비교',
     'fish':'모여봐요 동물의 숲', 'moon':'돌아온 마계촌', 'hunt':'몬스터 헌터 월드',
     'fire':'스플래툰 3  ·  새먼 런', 'goblu':'클레르 옵스퀴르  ·  33 원정대'}
FULL=(0,0,1920,1080)
MATCH=(0,0,1920,850)
LANES=(96,349,1824,755)


def audio_windows(scene):
    return ()


def item(f,raw,center,region,width,limit=530,y=455,gray=False):
    a,b,c,d=region
    scale=min(width/(c-a),limit/(d-b))
    w,h=round((c-a)*scale),round((d-b)*scale)
    x,top=center-w//2,y-h//2
    if gray:
        raw=ImageOps.grayscale(raw).convert("RGB")
    f.pic(x,top,w,h,raw,region)
    return x,top,scale


def stills(f,k,grab,times,labels,rect):
    for n,(t,txt) in enumerate(zip(times,labels)):
        center=360+n*600
        item(f,grab(k,t),center,rect,550,452,455)
        f.text(center,702,txt,39,(G,Y,WHITE)[n])


def halves(f,raw1,raw2,rect1,rect2,labels,gray=False):
    for i,(raw,rect) in enumerate(((raw1,rect1),(raw2,rect2))):
        x=510+i*900
        item(f,raw,x,rect,839,483,471,gray and i==1)
        f.text(x,205,labels[i],40,(G,Y)[i])


def timeline(f,k,grab,step):
    item(f,grab(k,10.4),532,FULL,883)
    f.text(1435,249,"가상의 공격 한 번",45,Y)
    start=1070
    last=1770
    for i,(label,end,c) in enumerate((('공격 판정',1440,R),('빛의 흔적',1485 if step==4 else 1710,G))):
        y=370+i*174
        f.text(start,y,label,40,c,'l')
        f.line(start,y+64,last,y+64,GRID,12)
        f.line(start,y+64,end,y+64,c,12)
    f.line(1440,392,1440,662,WHITE,4)
    f.text(1440,700,"판정 끝",34)
    f.note("남은 빛의 길이를 줄인 안" if step==4 else "공격이 끝난 뒤에도 빛이 남습니다.")


def comparison(f,s,grab,k,n):
    if s in ('03','10','31'):
        stills(f,k,grab,(25.9,26.2,27.94) if s!='10' else (26.2,27.6,27.94),
               ('다가오기','붙잡기','바닥에 충돌') if s!='10' else ('두 팔 사이','천장과 거리','충돌 위치'),MATCH)
        f.note({'03':'판단한 곳  →  결정적인 순간  →  남은 결과',
                '10':'화면을 당길 때와 넓힐 때를 나눕니다.',
                '31':'한 곳을 고친 뒤 표시 없이 다시 확인해 보세요.'}[s])
    elif s=='02':
        item(f,grab(k,27.94),620,MATCH,1050)
        for i,line in enumerate(('카메라를 더 가까이','파편을 더 크게','손이 더 잘 보이게')):
            f.text(1240,313+133*i,line,44,Y if n==i+2 else WHITE,'l')
        f.note('“타격감을 좀 더 살려 주세요.”')
    elif s=='04':
        f.text(473,228,'손잡이까지 전부?',45,G)
        f.text(1426,228,'창끝만?',45,Y)
        for x,c,length in ((142,G,622),(1095,Y,146)):
            f.line(x,449,x+545,449,WHITE,14)
            f.d.polygon([(x+536,413),(x+658,449),(x+536,485)],fill=WHITE)
            f.d.rectangle((x+668-length,386,x+668,512),outline=c,width=6)
            f.dot(x+186,665,c,19)
            f.arrow(x+186,625,x+186,524,c)
        f.note('바로 앞에 상대가 있다고 가정해 볼게요.')
    elif s=='05':
        t=5.7 if n<4 else 443/60
        item(f,grab(k,t),960,LANES,1710,487,463)
        f.text(508,208,'사거리 1.2',43,G)
        f.text(1410,208,'사거리 4.8',43,Y)
        f.note('342번 프레임  ·  두 번째 탄이 남은 쪽은?' if n<4 else '443번 프레임  ·  짧은 쪽에 먼저 접근')
    elif s=='06':
        raw=grab(k,4)
        halves(f,raw,raw,(840,359,1080,599),FULL,('가슴 부분 확대','플레이 화면'))
        f.note('발과 바닥이 만나는 지점을 찾아보세요.')
    elif s=='07':
        stills(f,k,grab,(6.2,7.8,10),('찌','물보라','물고기'),(514,249,1250,983))
        f.note('배경 효과를 추가해도 남겨 둘 작은 신호')
    elif s=='08':
        raw=grab(k,11.9)
        halves(f,raw,raw,FULL,(951,202,1827,650),('사냥 중','두 뿔의 끝'))
        if n>=1:
            f.dot(1166,480,G,85,True)
            f.arrow(1751,572,1700,478,Y)
        f.note('부서지는 순간을 놓쳐도 알아볼 수 있을까요?')
    elif s=='09':
        raw=grab(k,27.6)
        halves(f,raw,raw,MATCH,(658,106,1262,515),('천장과 함께','같은 장면 확대'))
        f.note('인물을 크게 만들수록 높이를 보여 주던 공간은 줄어듭니다.')
    elif s in ('11','12'):
        after=n>=2
        raw=grab(k,(106 if after else 102)/60)
        halves(f,raw,raw,(210,335,730,755),(1120,335,1640,755),
               ('그림과 함께 이동','받는 영역 유지'))
        for x,label,color in ((510,'1회',G),(1410,'2회' if after else '1회',Y)):
            f.text(x,753,'명중  '+label,40,color)
        f.note('두 번째 검사  ·  106번 프레임' if after else '처음 닿은 순간  ·  102번 프레임')
    elif s=='13':
        stills(f,k,grab,(9.8,10.4,10.65),('사격','명중','보상 확인'),(482,307,1438,969))
        f.note('주황색 알을 찾아보세요.')
    elif s=='14':
        timeline(f,k,grab,n)
    elif s in ('15','16'):
        stills(f,k,grab,(61.1,61.8,62.3),('웅크림','날개 펼치기','도약'),(275,0,1560,935))
        f.note('발이 떨어지기 전에 먼저 바뀌는 곳')
    elif s=='17':
        halves(f,grab(k,6.2),grab(k,11.12),FULL,FULL,('입질을 볼 때','잡은 물고기를 보여 줄 때'))
        f.note('표정은 어느 거리에서 읽히나요?')
    elif s in ('18','19'):
        a=grab(k,8.4)
        b=grab('surface',8.4)
        rect=(608,149,1312,939) if n<4 else FULL
        halves(f,a,b,rect,rect,('단색 재질','의상 재질') if s=='18' else ('색상 유지','흑백으로 확인'),s=='19')
        f.note('팔과 허리 사이의 틈을 보세요.' if n<4 else '실제 화면에서 같은 틈을 다시 확인합니다.')
    elif s in ('20','21','22'):
        for i,(env,x,color,rgb) in enumerate((('gardenoverview',510,G,(116,117,80)),('meadowoverview',1410,Y,(163,227,234)))):
            raw=grab(env,4)
            region=(832,346,1088,602) if s=='21' else FULL
            left,top,r=item(f,raw,x,region,842,471,451)
            f.text(x,196,('정원','네온 숲')[i],39,color)
            if s!='22' or n<3:
                cx=left+round((960-region[0])*r)
                cy=top+round((477-region[1])*r)
                w=max(13,round(8*r))
                f.d.rectangle((cx-w,cy-w,cx+w,cy+w),outline=Y,width=4)
                f.d.rectangle((x-223,715,x-156,765),fill=rgb)
                f.text(x+43,738,'R %d    G %d    B %d'%rgb,39)
        f.note('같은 위치  ·  4초에서 16 × 16픽셀 평균' if s!='22' or n<3 else '표시를 지우고 한눈에 찾을 수 있는지 확인합니다.')
    elif s=='23':
        raw=grab(k,27.94)
        halves(f,raw,raw,MATCH,MATCH,('작은 조각','큰 조각'))
        for x,r in ((510,9),(1410,45)):
            f.d.polygon([(x-r,442-r),(x+r,442-int(.74*r)),(x+r,442),(x-int(.64*r),442+r)],fill=BG,outline=Y,width=4)
        f.note('크기 비교용 도형  ·  한 조각만 바꿨습니다.')
    elif s=='24':
        raw=grab(k,15.75)
        item(f,raw,960,FULL,1090,594,480)
        f.arrow(934,673,690 if n<4 else 758,324 if n<4 else 479,Y,11)
        f.note('시선 유도 실험  ·  선 끝의 위치를 비교하세요.')
    elif s=='25':
        raw=grab(k,22.1)
        x,y,r=item(f,raw,960,(0,0,2560,1350),1110,593,474)
        if n>=3:
            f.d.rectangle((x+round(1995*r),y+round(1040*r),x+round(2540*r),y+round(1310*r)),outline=Y,width=5)
        f.note('빛이 사라지면 어떤 정보를 찾게 될까요?')
    elif s=='26':
        rect=(1995,1040,2540,1310)
        halves(f,grab(k,15),grab(k,24),rect,rect,('회복 전  ·  17 / 291','회복 후  ·  131 / 291'))
        f.note('같은 초상화 옆의 숫자를 읽습니다.')
    elif s in ('27','28'):
        raw=grab(k,62.3)
        halves(f,raw,raw,(508,49,991,429),(199,0,1612,995),('얼굴 중심','동작 중심'))
        f.d.rectangle((197,598,823,716),fill=BG)
        f.text(511,641,'달빛 아래',52,Y)
        f.text(1104,543,'달빛',43,Y)
        f.text(1104,603,'아래',43,Y)
        f.note('배너 배치 예시  ·  발밑에 남은 공간을 비교해 보세요.')
    elif s=='29':
        item(f,grab(k,25.9),627,MATCH,1026)
        f.text(1210,269,'잡기 직전',43,G,'l')
        f.text(1210,429,'어느 손이 먼저 나올까?',44,WHITE,'l')
        if n>=3:
            f.text(1210,589,'두 팔 사이를 더 열어 보기',42,Y,'l')
        f.note('다시 확인할 한순간을 지정합니다.')


def render(scene,progress,grab):
    s=scene
    plan=SHOTS[s]
    if s=='04':
        f=Frame(plan['caption'],'창의 유효 범위  ·  가상 예시')
        comparison(f,s,grab,None,0)
        return f.im
    clip=plan['clips'][0]
    key=clip['media']
    start,stop=clip['startSec'],clip['endSec']
    now=round(REFERENCE_SECONDS[s]*60*progress)
    t=now/60
    marks=CUE_FRAMES.get(s)
    phase=sum(now>=v for v in marks[1:]) if marks else min(4,int(progress*5))
    f=Frame(plan['caption'],TAG[key])
    span=stop-start
    comparison_only={'03','10','12','16','17','19','21','22','26','28','29','31'}
    repeats={'05':1, '08':2, '09':2, '11':3, '13':3, '15':3,'23':3,'24':2}
    loops=repeats.get(s,1)
    beat=loops*span
    if s=='18' and phase>=1:
        beat=0
    if s=='30':
        # Play without any pointers, including the positioning before the grab.
        start=20.4
        span=stop-start
        if t>=span:
            stills(f,key,grab,(25.9,26.2,27.94),('어느 순간이었나요?', '무엇을 봤나요?', '다음에 고칠 곳은?'), MATCH)
            f.note('처음 본 사람이 떠올린 순간부터 듣습니다.')
            return f.im
    if s in ('13','15'):
        beat=4*span
    if s in comparison_only or (s not in ('01','30') and t>=beat):
        comparison(f,s,grab,key,phase)
        return f.im
    speed='기본 속도'
    if s=='01':
        if t<span:
            stamp=start+t
        elif phase<4:
            stamp=start+((t-span)*.4)%span
            speed='0.4배속'
        else:
            stamp=26.2
            speed='정지  ·  팔과 몸 사이'
    elif s in ('13','15') and t>=2*span:
        stamp=start+(t-2*span)*.5
        speed='0.5배속'
    else:
        stamp=start+t%span
    rect={'zang':MATCH,'reach':LANES,'box':(0,332,1920,756),'goblu':(0,0,2560,1350)}.get(key,FULL)
    item(f,grab(key,min(stop-.01,stamp)),960,rect,1320,585,467)
    if s=='30':
        f.note('표시 없이 보기  ·  언제 잡힐 것 같았나요?')
    elif s=='01' and phase==4:
        f.note(speed)
    else:
        f.note(speed+'  ·  '+('처음 동작' if t<span else '같은 장면 다시 보기'))
    return f.im
