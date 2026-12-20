"""GE14 · Keep observed movement, recorded game state and a hypothetical input gate apart."""
from pathlib import Path
from math import cos, sin, pi
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((18,21,22,19,19,21,23,22,22,21,22,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
CREDIT="Celeste   ·   UltraPita"
JUMP=(1006,282,1696,692)
TIDE=(211,241,1711,796)


def audio_windows(scene):
    return []


def cue(s,k,fallback):
    frames=CUE_FRAMES.get(s,())
    return frames[k-1] if len(frames)>=k else round(REFERENCE_SECONDS[s]*60*fallback)


def step(s,i,*marks):
    return sum(i>=cue(s,k,t) for k,t in enumerate(marks,2))


def pic(f,src,x,y,w,h,crop=None):
    if crop:
        src=src.crop(crop)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def live(grab,t,label,sub):
    f=Frame("","")
    pic(f,grab("snow",t),0,0,1408,792)
    f.d.rectangle((1408,0,1919,823),fill=BG)
    f.text(1664,146,"셀레스트",48,Y)
    f.text(1664,234,"실제 플레이   ·   1배속",35,M)
    f.text(1664,408,label,49,G)
    f.text(1664,497,sub,44,WHITE)
    f.text(960,845,CREDIT,35,M)
    return f


def snow(s,i,grab):
    first=s=="01"
    if first and i<480:
        a,b=("위에 있는 딸기","어디서 뛸까요?") if i<300 else ("다시 왼쪽에서","다음 시도")
        return live(grab,119.5+i/60,a,b)
    if not first and i<732:
        a,b=("오른쪽 발판","다시 뛰어 보기") if i<516 else ("눈 쌓인 위쪽","딸기를 향해")
        return live(grab,129.8+i/60,a,b)
    f=Frame("다시 뛰어 보고 싶은 순간" if first else "같은 방에서 조금 더 멀리","셀레스트   ·   정지 비교")
    labels=("오른쪽 발판 끝","왼쪽에서 다시 도약" if first else "딸기보다 높은 곳까지")
    for j,t in enumerate((124.15,126.58 if first else 139)):
        x=88+j*916
        pic(f,grab("snow",t),x,211,824,464)
        cx,cy=((532,421),(235,366) if first else (476,84))[j]
        f.dot(x+cx,211+cy,(R,G)[j],38,True)
        f.text(x+412,747,labels[j],48,(R,G)[j])
    f.text(960,843,CREDIT,32,M)
    return f


def observe(i,grab):
    f=Frame("영상으로 볼 수 있는 것","셀레스트   ·   정지 화면")
    # Crops only illustrate visible states. They are not input availability timestamps.
    data=((124.15,"발판 끝",(855,529,1680,1073)),(124.79,"추락 효과",(922,519,1770,1080)),(126.26,"다시 등장",(0,495,865,1068)),(126.58,"다음 점프",(136,415,1000,987)))
    k=step("02",i,.25,.46,.65,.78)
    for j,(t,label,crop) in enumerate(data):
        x=67+j*451
        c=(M,R,Y,G)[j]
        pic(f,grab("snow",t),x,236,430,285,crop)
        f.line(x,521,x+430,521,c,6)
        f.text(x+215,586,label,46,c)
    f.text(960,731,("실패를 알아차린 때","언제부터 다시 움직일 수 있을까?","첫 입력이 가능한 시점은 따로 기록해야 합니다.")[min(k//2,2)],49,WHITE)
    f.text(960,849,CREDIT,33,M)
    return f


def budget(i):
    f=Frame("다음 점프까지의 기다림","가상 예시   ·   같은 구간 열 번")
    k=step("03",i,.29,.47,.59,.84)
    start=329
    unit=185
    for j,tx in enumerate(("순서대로","겹쳐서")):
        if j and k<3:
            break
        y=316+277*j
        f.text(176,y,tx,43,M)
        if j==0:
            for a,b,label,color in ((0,1,"실패 1초",R),(1,4,"결과창 3초",Y),(4,6,"로딩 2초",G)):
                f.d.rectangle((start+a*unit+2,y-53,start+b*unit-2,y+53),fill=color)
                f.text(start+(a+b)*unit/2,y,label,37,BG)
        else:
            for z,label in enumerate(("실패 표시","장면 복구")):
                y0=y-38+z*76
                f.d.rectangle((start,y0-33,start+unit,y0+33),fill=(R,G)[z])
                f.text(start+unit/2,y0,label,36,BG)
            f.text(start+unit+49,y,"결과창 생략   ·   복구와 연출을 동시에",40,M,"l")
        if k>=2+2*j:
            f.text(1646,y,"60초" if not j else "10초",64,(R,G)[j])
    f.note("1회 6초에서 1초로 줄어든다고 가정한 계산입니다." if k>=3 else "같은 점프를 열 번 시도한다면?")
    return f


def input_gate(i):
    f=Frame("내가 바꿀 수 있는 첫 순간","가상 상황   ·   실패 직후")
    k=step("04",i,.31,.51,.73)
    f.text(465,249,"자동 카메라",48,M)
    f.text(1434,249,"직접 넘기기",48,G)
    f.line(948,199,948,748,GRID,4)
    f.d.ellipse((181,386,758,601),outline=GRID,width=6)
    a=2*pi*min(1.,i/260)
    f.dot(469+287*cos(a),493+107*sin(a),Y,26,True)
    f.dot(469,494,WHITE,25)
    f.text(470,720,"화면이 움직여도 입력 대기",40,M)
    if k<3:
        f.d.rectangle((1116,358,1759,548),fill=GRID)
        f.text(1437,454,"발판 앞에서 점프하세요",44,WHITE)
        if k>=2:
            f.text(1434,680,"버튼으로 계속",42,G)
            f.arrow(1316,729,1551,729,G)
    else:
        f.line(1094,603,1760,603,M,8)
        f.d.rectangle((1395,526,1487,601),fill=GRID)
        u=clamp((i-cue("04",4,.73))/148)
        f.dot(1134+568*u,567-177*sin(pi*u),G,31)
        f.text(1435,721,"직접 뛰어 보기",47,G)
    f.note("다음 점프를 직접 해 보는 데까지 얼마나 기다릴까요?")
    return f


def jump(i,grab):
    if i<630:
        f=Frame("같은 턱을 다시 넘기","유니티   ·   1배속")
        pic(f,grab("jump",i/60),84,175,1090,647,JUMP)
        txt,c=next((t,c) for n,t,c in [(166,"첫 시도",M),(267,"멀리서 점프",Y),(301,"턱에 막힘",R),(424,"다시 접근",G),(600,"가까이서 점프",Y),(631,"목표 도착",G)] if i<n)
        f.text(1503,367,txt,54,c)
        f.text(1503,496,"어디서 뛰었나요?",41,WHITE)
        return f
    f=Frame("두 번째에는 더 가까이에서","유니티   ·   도약 시점 비교")
    for j,frame in enumerate((166,424)):
        x=83+920*j
        pic(f,grab("jump",frame/60),x,206,834,496,JUMP)
        f.text(x+417,763,("첫 도약","두 번째 도약")[j],52,(R,G)[j])
    return f


def measured(i,grab):
    f=Frame("출발로 돌아온 뒤, 다음 도약까지","유니티   ·   초당 60프레임")
    k=step("06",i,.2,.4,.55,.78)
    for j,(num,caption,c) in enumerate(((267,"턱에 막힘",R),(301,"다시 출발",G),(424,"두 번째 점프",Y),(600,"목표 도착",G))):
        x=74+j*449
        pic(f,grab("jump",num/60),x,222,424,252,JUMP)
        f.text(x+212,514,caption,44,c)
        f.text(x+212,591,f"{num} 프레임",39,M)
    for j,(duration,label,c) in enumerate((("34프레임","출발 위치 복귀",G),("123프레임","뛸 자리로 이동",Y))):
        if k>=1+j*2:
            x=513+j*449
            f.line(x-188,653,x+188,653,c,6)
            f.text(x,707,duration,42,c)
            f.text(x,775,label,39,WHITE)
    return f

def checkpoint(i):
    f=Frame("얼마나 멀리 되돌아가야 할까?","가상 설계   ·   반복할 구간")
    k=step("07",i,.2,.41,.61,.78)
    for j,(x,label,c) in enumerate(((1534,"떨어진 곳에서",R),(505,"처음부터",M),(1157,"점프 직전에",G))):
        y=269+j*190
        if j==1 and k<2 or j==2 and k<4:
            continue
        f.text(235,y,label,41,c)
        f.line(431,y,1349,y,GRID,19)
        f.line(1601,y,1794,y,GRID,19)
        f.line(1360,y+36,1590,y+36,R,6)
        f.dot(x,y-42,c,24)
        if j:
            f.arrow(x+38,y-42,1342,y-42,c,5)
        if not j:
            f.arrow(1563,y-42,1672,y-42,c,6)
    f.note("연습할 동작을 바로 앞에 남겨 둡니다." if k==4 else "잃는 것과 반복할 거리를 따로 정해 보세요.")
    return f


def feedback(i,grab):
    if i<210:
        return live(grab,127.2+i/60,"오른쪽 아래","떨어지는 자리")
    f=Frame("실패한 위치를 읽을 수 있게","셀레스트   ·   정지 비교")
    for j,(stamp,t) in enumerate(((128.15,"발판과 벌어진 틈"),(128.88,"입자가 퍼진 자리"))):
        x=87+894*j
        pic(f,grab("snow",stamp),x,201,850,408,(903,592,1918,1080))
        f.text(x+425,664,t,43,(R,G)[j])
    if i>=cue("08",3,.41):
        u=clamp((i-cue("08",3,.41))/60)
        f.line(451,755,899,755,GRID,15)
        f.line(451,755,451+448*u,755,G,15)
        f.text(1212,755,"내 게임의 실험값   ·   1초",41,Y)
    f.text(960,851,CREDIT,32,M)
    return f


def tide(i,grab):
    f=Frame("돌아올 때도 같은 자리일까요?","유니티   ·   복귀 실험")
    if i<720:
        pic(f,grab("tide",7.5+i/60),91,183,1738,643,TIDE)
        f.text(550,846,"저장한 출발점",39,R)
        f.text(1353,846,"현재 수위 위의 발판",39,G)
    else:
        for j,(t,label,c) in enumerate(((.2,"떠나기 전",M),(18.3,"돌아온 순간",G))):
            x=102+896*j
            pic(f,grab("tide",t),x,274,822,368,(345,248,1580,801))
            f.text(x+411,213,label,43,c)
        f.note("같은 위치라도 물에 잠겼다면, 발을 디딜 곳을 다시 찾습니다.")
    return f


def safe(i):
    f=Frame("부활 직후에 피할 여유가 있나요?","가상 전투   ·   등장 위치 비교")
    k=step("10",i,.19,.4,.61,.79)
    for j,(x,title,c) in enumerate(((388,"공격이 닿는 자리",R),(1266,"한 발 뒤로",G))):
        if j and k<3:
            continue
        f.text(x+95,251,title,44,c)
        f.line(x-278,590,x+485,590,GRID,9)
        f.d.polygon([(x+375,570),(x+432,466),(x+483,570)],fill=R)
        t=clamp((i-cue("10",4 if j else 2,.61 if j else .19))/152)
        px=x-180 if j else x+176
        jump=clamp((t-.52)/.46) if j else 0
        y=547-202*sin(pi*jump)
        f.dot(px,y,WHITE,33)
        bx=max(px if not j else x-253,x+(330 if j else 244)-600*t)
        f.dot(bx,551,Y,24)
        if not j and bx==px:
            f.dot(px,y,R,52,True)
        if j and k>=4:
            f.arrow(px-60,480,px-60,354,G,5)
    f.note("위치를 바꾸거나 잠깐 보호하면 직접 피할 기회가 생깁니다." if k>=3 else "첫 행동을 하기 전에 맞는다면?")
    return f


def recap(i,grab):
    f=Frame("다음 시도까지 지켜 줄 것","세 가지 확인")
    j=2 if i>=cue("12",2,.53) else 1 if i>=cue("12",2,.53)*.5 else 0
    key,t,box,w,h=(("snow",124.79,(900,533,1802,1080),984,597),("jump",301/60,JUMP,984,584),("tide",18.3,(991,256,1641,797),744,619))[j]
    pic(f,grab(key,t),578-w//2,511-h//2,w,h,box)
    for k,(label,c) in enumerate((("선명한 실패",R),("빠른 조작 복귀",Y),("피할 수 있는 자리",G))):
        f.text(1452,302+166*k,label,55,c if j==k else M)
    f.text(960,847,CREDIT if j==0 else "얌얌코딩   ·   유니티 시연",34,M)
    return f


def render(scene,u,grab):
    length=round(REFERENCE_SECONDS[scene]*60)
    assert length>=MIN[scene]
    i=round(length*u)
    if scene in {"01","11"}:
        return snow(scene,i,grab).im
    if scene in {"02","05","06","08","09","12"}:
        return {"02":observe,"05":jump,"06":measured,"08":feedback,"09":tide,"12":recap}[scene](i,grab).im
    return {"03":budget,"04":input_gate,"07":checkpoint,"10":safe}[scene](i).im
