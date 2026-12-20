"""GE23. Real inventory and timer readouts, independent illustrated cleaning examples."""
from pathlib import Path
from math import cos, sin, pi
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((16,21,19,22,20,21,20,19,21,21,20,23,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
CREDIT="슬라임 랜처 2   ·   Marie Moonflower"
NOTICE="비공식 해설  ·  © Monomi Park LLC"
DIRT="#845b42"
SKY="#abe2eb"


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


def progress(i,a,b):
    return clamp((i-a)/max(1,b-a))


def stare(f,x,y,r):
    f.dot(x,y,"#111619",r+4,True)
    f.dot(x,y,WHITE,r,True)


def play(title,grab,key,t):
    f=Frame(title,CREDIT)
    pic(f,grab(key,t),83,170,1104,621)
    f.text(1511,753,NOTICE,29,M)
    return f


def counter(f,grab,t,x,y,w):
    pic(f,grab("bounce",t),x,y,w,round(w*203/360),(656,862,1016,1065))


def one(i,grab):
    k=step("01",i,.29,.48,.77)
    t=min(8.34,3.9+i/60)
    if i>=267:
        t=4.70 if k<2 else 7.21
    f=play("한 마리만 더 데려갈까요?",grab,"bounce",t)
    if i>=267:
        stare(f,548,722,59)
    if i<267 or k<2:
        f.text(1505,277,"첫 번째 칸",53,Y)
        counter(f,grab,t,1261,371,492)
    else:
        for j,t in enumerate((4.70,7.21)):
            counter(f,grab,t,1323,198+j*290,370)
        f.arrow(1499,417,1499,469,G,7)
    f.note("한 번만 더 하다 보니 밤이 된 적 있나요?" if k==3 else "담기 전과 후의 수량을 보세요.")
    return f


def corral(i,grab):
    k=step("02",i,.25,.49,.68,.82)
    t=min(17.51,10.81+i/60)
    if i>=403:
        t=15.08 if k<3 else 17.02
    f=play("승부가 없는 이 순간에도",grab,"bounce",t)
    if i<403:
        f.text(1513,254,"가방에서 우리로",50,G)
        counter(f,grab,t,1277,354,491)
    else:
        for j,(ts,label) in enumerate(((12.75,"4"),(14.16,"2"),(15.08,"빈 칸"))):
            counter(f,grab,ts,1239,197+180*j,288)
            f.text(1653,279+180*j,label,54,G if j==2 else WHITE)
    f.note(("방금 모은 슬라임을 풀어 줍니다.","빈 가방 앞에 작은 목장이 남았습니다.","승부를 볼 때는 큰 보상을 기대하죠.","정리하는 것만으로도 기분이 좋다면?","일이 놀이가 되는 순간을 찾아봅시다.")[k])
    return f


def glass(f,x,y,w,clean,corner=False):
    # Exactly 4 columns and 3 rows. A two-pane stroke never wraps onto another row.
    h=3*w//4
    f.d.rectangle((x-9,y-9,x+w+9,y+h+9),fill=M)
    f.d.rectangle((x,y,x+w,y+h),fill=SKY)
    f.dot(x+.83*w,y+.17*h,Y,.094*w)
    for dy,c in ((.05,"#70b4ad"),(.24,"#397e6e")):
        pts=[(x+q*w,y+(v+dy)*h) for q,v in ((0,.45),(.17,.27),(.39,.56),(.63,.33),(.78,.57),(1,.39))]
        f.d.polygon(pts+[(x+w,y+h),(x,y+h)],fill=c)
    size=w//4
    for j in range(12):
        px,py=x+(j%4)*size,y+(j//4)*size
        if j>=clean:
            f.d.rectangle((px,py,px+size,py+size),fill=DIRT)
            for n in range(3):
                a=px+size*(.21+.20*n)
                b=py+size*(.29+.21*((j+n)%3))
                f.line(a,b,a+.16*size,b-.11*size,"#b88760",max(3,w//73))
        f.d.rectangle((px,py,px+size,py+size),outline=BG,width=max(3,w//85))
    if corner:
        f.dot(x+w*.934,y+h*.922,DIRT,w*.034)
        f.dot(x+w*.934,y+h*.922,Y,w*.071,True)
    f.line(x-19,y+h+13,x+w+19,y+h+13,M,13)


def tasks(i):
    f=Frame("다 끝난 모습부터 떠오른다","직접 그린 작업 예시")
    k=step("03",i,.22,.46,.70)
    for j,(x,title) in enumerate(((339,"자동차 정비"),(960,"방 꾸미기"),(1579,"고압 세척"))):
        f.text(x,234,title,49,Y if k==j or k==3 else M)
    for r,c in ((159,GRID),(126,M),(98,"#3c5752"),(43,WHITE)):
        f.dot(339,497,c,r)
    for n in range(5):
        a=2*pi*n/5
        f.dot(339+72*cos(a),497+72*sin(a),BG,15)
    f.line(701,652,1219,652,WHITE,10)
    f.d.rounded_rectangle((766,392,1154,532),26,fill="#468274")
    for x in (768,963):
        f.d.rounded_rectangle((x,488,x+182,585),18,fill=G)
    for x in (727,1108):
        f.d.rounded_rectangle((x,454,x+86,606),14,fill="#76ab9d")
        f.line(x+43,606,x+43,644,M,13)
    glass(f,1387,352,384,round(12*progress(i,cue("03",3,.46),cue("03",4,.7))))
    for x,label in ((339,"카 메카닉 시뮬레이터"),(960,"하우스 플리퍼"),(1579,"파워워시 시뮬레이터")):
        f.text(x,730,label,37)
    f.note(("닳은 부품을 갈아 끼웁니다.","정리한 방에 가구를 놓습니다.","때를 벗기면 바탕이 드러납니다.","완성된 모습을 미리 그려 볼 수 있죠.")[k])
    return f


def last(i):
    f=Frame("저 한 칸만 마저 닦고 싶다","가상 유리 닦기")
    k=step("04",i,.25,.42,.62,.8)
    clean=11 if k<2 else 12
    glass(f,240,221,704,clean)
    if clean==11:
        f.dot(855,659,Y,100,True)
    f.text(1401,297,("남은 얼룩","남은 얼룩","창문 너머","다른 작업이라면","익숙한 일")[k],52,M)
    f.text(1401,488,("한 칸","바로 여기","환한 풍경","나만의 방","내 기억")[k],75,Y)
    f.text(1401,657,("저절로 떠오른 완성 모습","닦고 싶은 자리가 보입니다.","닦아 본 경험이 떠오릅니다.","벽에 어떤 색을 칠할까요?","빈자리를 상상으로 채웁니다.")[k],38,WHITE)
    return f


def cookie(f,x,y,r):
    f.dot(x,y,"#ac683f",r)
    f.dot(x,y,"#e7b266",.91*r)
    for a,b in ((-.45,-.25),(.12,-.56),(.41,.26),(-.32,.48),(0,0)):
        f.dot(x+a*r,y+b*r,"#624233",.115*r)


def baking(i):
    f=Frame("무엇으로 쿠키를 굽게 될까요?","쿠키 클리커   ·   개념도")
    k=step("05",i,.22,.46,.72)
    a=cue("05",3,.46)
    b=cue("05",4,.72)
    count=min(3,1+int(3*progress(i,a,b))) if i>=a else 0
    for j,name in enumerate(("직접 클릭","할머니","공장","차원문")):
        x=290+449*j
        f.text(x,272,name,50,Y if j==count else WHITE if j<count else M)
        if j:
            f.arrow(x-275,479,x-181,479,G if j<=count else GRID,7)
        if j>count:
            f.text(x,493,"?",79,GRID)
        elif j==0:
            cookie(f,x,483,87)
        elif j==1:
            for offset in (-62,57):
                cookie(f,x+offset,486,66)
        elif j==2:
            for u in range(3):
                for v in range(3):
                    cookie(f,x+95*(u-1),486+95*(v-1),43)
        else:
            for r,c in ((139,"#7378b9"),(110,"#bab9f4"),(96,BG)):
                f.dot(x,483,c,r)
            cookie(f,x,483,63)
    f.note(("한 번에 하나씩","내 손으로 만드는 쿠키","할머니부터 공장과 차원문까지","생산량이 커질수록 다음 풍경이 궁금해집니다.")[k])
    return f


def lab(i,grab):
    t=1.52+i/60 if i<555 else min(21.90,17.73+(i-555)/60)
    f=play("일해서 번 돈을 어디에 쓸까?",grab,"pink",t)
    f.text(1515,268,"목장" if i<555 else "제작기",57,Y)
    f.arrow(1515,353,1515,464,G,10)
    f.text(1515,567,"연구 공간" if i<555 else "장비 개선",56,G)
    f.note("목장 아래로 내려갑니다." if i<555 else "이동 구간 발췌   ·   다음 작업을 어떻게 바꿀까?")
    return f


def costs(i,grab):
    f=Frame("돈만 모으면 될까요?",CREDIT)
    k=step("07",i,.26,.49,.63,.8)
    if i<243:
        t=23.53+i/60
        pic(f,grab("pink",t),88,175,1104,621)
        f.text(1514,332,"자원 채집 장비",48,Y)
        f.text(1514,537,"제작 전",55,G)
    else:
        src=grab("pink",25.95)
        f.text(572,227,"제작 화면 확대",41,M)
        pic(f,src,161,285,518,151,(1540,58,1901,163))
        pic(f,src,159,480,914,260,(804,484,1457,670))
        f.text(1436,261,"비용과 보유액",44,M)
        f.text(1436,379,"450 − 250 = 200",61,Y)
        if k>=2:
            f.text(1436,520,"재료   ·   Cotton Plort",40,M)
            f.text(1436,636,"0 / 10",68,G)
    f.text(960,846,"녹화 시점의 가격과 조건   ·   "+NOTICE,34,M)
    return f


def wipes(i):
    f=Frame("첫 일당으로 밀대를 바꿨다면?","가상 실험   ·   유리 12칸")
    a=cue("08",2,.2)
    b=cue("08",3,.44)
    c=cue("08",4,.6)
    d=cue("08",5,.82)
    counts=(int(12*progress(i,a,b)),int(6*progress(i,c,d)))
    for j,x in enumerate((282,1126)):
        f.text(x+256,225,("한 칸짜리","두 칸짜리")[j],50,Y if not j else G)
        glass(f,x,296,512,counts[j]*(1+j))
        f.text(x+256,762,str(counts[j])+"번",56,WHITE)
    f.note("한 번에 닦는 폭을 두 배로   ·   12번에서 6번으로" if i>=d else "같은 크기의 창을 닦습니다.")
    return f


def automate(i):
    f=Frame("남겨 두고 싶은 손동작은?","가상 설계 비교")
    k=step("09",i,.24,.44,.74)
    glass(f,268,238,640,12,k in (1,2))
    f.text(1378,323,("전부 자동으로","마지막 얼룩","넓은 곳은 밀대로","쿠키 공장이라면")[k],52,M)
    if k!=3:
        f.text(1378,528,("직접 닦기 0번","내가 지울까?","구석은 직접")[k],62,Y)
    else:
        for x in (1232,1378,1524):
            cookie(f,x,528,57)
    f.note(("저절로 깨끗해집니다.","한 군데를 지우는 맛도 사라집니다.","넓은 면과 모서리를 나눠 봅니다.","자동으로 돌아가는 것 자체가 보상이 되기도 합니다.")[k])
    return f

def chest(i,grab):
    f=Frame("같은 시간에 무엇을 보여 줄까요?","유니티   ·   독립 실험")
    frame=min(576,60+i)
    k=step("10",i,.23,.37,.63,.81)
    if frame==576:
        frame=419 if k>=3 else 314
    src=grab("chest",frame/60)
    for j,x in enumerate((80,983)):
        f.text(x+429,222,("빈 방","다음 목표가 보이는 방")[j],46,G if j else M)
        left=41+958*j
        pic(f,src,x,283,856,389,(left,370,left+880,770))
    if 120<=frame<420:
        for x in (82,985):
            f.line(x,729,x+847,729,GRID,14)
            f.line(x,729,x+847*(frame-119)/300,729,Y,14)
    if k>=3:
        f.note("조작 정지   ·   양쪽 모두 300프레임   /   60fps = 5초")
    elif frame>=420:
        f.note("두 쪽 모두 다시 움직입니다.")
    else:
        f.note("오른쪽에는 상자와 빨간 보석이 보입니다." if frame>=228 else "문 너머를 살펴보세요.")
    return f


def another(i,grab):
    f=Frame("끝낸 일 바로 옆에 다음 일",CREDIT)
    k=step("11",i,.22,.42,.66,.8)
    t=min(21.52,16.98+i/60)
    pic(f,grab("bounce",t),85,269,848,477)
    f.text(509,206,"완료   ·   슬라임 데려오기",45,Y)
    if k:
        pic(f,grab("pink",26.20),986,269,848,477,(792,121,1860,722))
        f.text(1410,206,"다음   ·   자원 채집 장비",45,G)
    else:
        f.text(1410,510,"이제 뭘 해 볼까요?",52,M)
    f.text(960,835,"서로 다른 시점 발췌   ·   "+NOTICE,35,M)
    return f


def stop(i):
    f=Frame("그만둘 자리도 설계합니다.","가상의 작업 마감 화면")
    k=step("12",i,.21,.48,.69,.87)
    glass(f,222,233,664,11 if k<2 else 12)
    f.text(1360,299,("벌써 이 시간?","오늘 할 일","열두 칸 완료","다음은?","한 건 해냈습니다")[k],60,Y)
    if k>=3:
        for j,t in enumerate(("다음 주문","퇴근하기")):
            y=500+164*j
            f.d.rounded_rectangle((1104,y-58,1616,y+58),17,outline=G,width=6)
            f.text(1360,y,t,50)
    elif k==0:
        f.dot(1360,551,WHITE,115,True)
        f.line(1360,551,1360,469,Y,9)
        f.line(1360,551,1427,583,WHITE,10)
    else:
        f.text(1360,522,"11 / 12" if k==1 else "12 / 12",89,G)
    f.note("다음 일을 고르기 전에 오늘의 결과를 먼저 봅니다.")
    return f


def recap(i):
    f=Frame("일이 놀이가 되는 순간","오늘의 정리")
    for j,x in enumerate((188,748,1308)):
        glass(f,x,273,408,(5,12,12)[j],j==2)
        f.text(x+204,676,("결과를 보이고","수고를 덜고","재미를 남기고")[j],47,Y if not j or i>=cue("13",2,.44) else M)
        if j<2:
            f.arrow(x+452,426,x+516,426,G,7)
    f.note("마지막 한 칸처럼, 다시 직접 하고 싶은 일이 있나요?")
    return f


def render(scene,u,grab):
    n=round(REFERENCE_SECONDS[scene]*60)
    assert n>=MIN[scene]
    i=round(u*n)
    filmed={"01":one,"02":corral,"06":lab,"07":costs,"10":chest,"11":another}
    if scene in filmed:
        return filmed[scene](i,grab).im
    return {"03":tasks,"04":last,"05":baking,"08":wipes,"09":automate,"12":stop,"13":recap}[scene](i).im
