"""GE23. Real inventory and timer readouts, independent illustrated cleaning examples."""
from pathlib import Path
from math import cos, sin, pi
import json

from functools import lru_cache
from PIL import Image, ImageDraw
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((32,21,19,22,20,21,20,19,21,21,20,23,10),1)}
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


@lru_cache(24)
def dirt(size,seed):
    """A tiling layer that can be peeled back in synch with the blade."""
    tile=Image.new("RGB",(size,size),"#77513b")
    d=ImageDraw.Draw(tile)
    for idx in range(62):
        # Irregular but stationary brush marks, even during a slow wipe.
        x=(17+idx*37+idx**2*7+seed*47)%size
        y=(23+idx*61+idx**2*5+seed*31)%size
        r=max(2,size*(11 if idx<15 else 3)//100)
        c=("#956a4b","#a17b53","#885c3d","#684837")[idx%4]
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
        if idx<15:
            d.line((x-r,y,x+r,y-r//2),fill=c,width=r)
    return tile


def blade(f,x,y,w):
    handle = min(65, max(37, w*.24))
    f.line(x+w*.5,y-3,x+w*.62,y-handle,BG,24)
    f.line(x+w*.5,y-3,x+w*.62,y-handle,Y,14)
    f.d.rounded_rectangle((x,y-10,x+w,y+6),radius=5,fill=BG)
    f.line(x+6,y-5,x+w-6,y-5,Y,11)


def wipe_view(f,grab,t,x,y,w,passes,width=1,limit=12):
    """Each complete vertical pass cleans one or two adjacent squares."""
    h=3*w//4
    s=w//4
    done=int(passes)*width
    # Lift the blade during the return stroke. Keep the cleared area unchanged.
    phase=passes-int(passes)
    touch=1 if done+width>=limit else .74
    movement=clamp(phase/touch)
    band=round(s*movement*movement*(3-2*movement))
    f.d.rectangle((x-9,y-9,x+w+9,y+h+9),fill=M)
    pic(f,grab("garden",t),x,y,w,h,(240,0,1680,1080))
    for j in range(12):
        px=x+(j%4)*s
        py=y+(j//4)*s
        # Traverse the middle row from right to left, so the tool never
        # has to fly across the whole window when moving between rows.
        rank=11-j if j//4==1 else j
        if rank>=done:
            offset=band if rank<done+width else 0
            if offset<s:
                tile=dirt(s,j%4)
                f.im.paste(tile.crop((0,offset,s,s)),(px,py+offset))
        f.d.rectangle((px,py,px+s,py+s),outline=BG,width=max(3,w//125))
    if 0<passes<limit/width:
        dx=4-width-done%4 if done//4==1 else done%4
        dy=(done//4)*s+band
        if phase>touch and (done+width)%4:
            lift=progress(phase,touch,1)
            lift=lift*lift*(3-2*lift)
            dx+=width*lift*(-1 if done//4==1 else 1)
            dy-=s*lift
        blade(f,round(x+dx*s),round(y+dy),s*width)
    f.line(x-19,y+h+13,x+w+19,y+h+13,M,13)
    return int(passes)+int(band==s)


def one(i,grab):
    cut=min(cue("01",4,.47),round(REFERENCE_SECONDS["01"]*60)-270)
    if i<cut:
        f=Frame("게임 속 청소는 왜 멈추기 어려울까?","가상 청소  ·  언리얼 정원")
        end=min(cue("01",3,.31),cut-60)
        strokes=11*progress(i,20,end)
        cleaned=wipe_view(f,grab,min(7.83,.1+i/60),160,189,800,strokes,limit=11)
        if strokes>=11:
            f.d.rectangle((760,589,960,789),outline=Y,width=9)
        f.text(1390,279,"닦은 칸",47,M)
        f.text(1390,450,f"{cleaned} / 12",94,Y)
        f.text(1390,640,"한 칸만 더?" if strokes>=11 else "밀대가 지나간 자리",55,G)
        return f
    k=sum(i>=cue("01",n,t) for n,t in ((5,.6),(6,.74),(7,.87)))
    i-=cut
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


def last(i,grab):
    f=Frame("저 한 칸만 마저 닦고 싶다","가상 유리 닦기")
    k=step("04",i,.25,.42,.62,.8)
    start=cue("04",2,.25)
    finish=cue("04",3,.42)
    clean=11+progress(i,start,finish)
    wipe_view(f,grab,min(7.83,.1+max(0,i-start)/60),240,221,704,clean)
    if i<=start:
        f.d.rectangle((768,573,944,749),outline=Y,width=9)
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
    f=play("일해서 번 돈을 어디에 쓸까?",grab,"pink",min(10.75,1.52+i/60))
    if i<max(554,cue("06",3,.52)):
        f.text(1515,268,"목장",57,Y)
        f.arrow(1515,353,1515,464,G,10)
        f.text(1515,567,"연구 공간",56,G)
        f.note("목장 아래로 내려갑니다.")
    else:
        f.text(1515,205,"청소 게임이라면?",47,M)
        f.text(1515,303,"첫 일당",53,Y)
        f.arrow(1515,370,1515,430,G,9)
        blade(f,1320,516,390)
        f.text(1515,604,"넓은 밀대",48,G)
        f.note("번 돈으로 다음 일의 수고를 줄입니다.")
    return f


def materials(f,x,y):
    for j in range(10):
        px=x+93*(j%5)
        py=y+94*(j//5)
        f.d.polygon([(px,py-36),(px+34,py),(px,py+36),(px-34,py)],fill=GRID)
        f.d.polygon([(px,py-24),(px+22,py),(px,py+24),(px-22,py)],fill=BG)


def costs(i):
    f=Frame("돈만 모으면 될까요?","슬라임 랜처 2   ·   녹화 수치로 계산")
    k=step("07",i,.26,.49,.63,.8)
    f.text(591,243,"자원 채집 장비",51,M)
    f.text(591,360,"가격  450",66,WHITE)
    f.d.rectangle((141,461,1041,557),fill=GRID)
    if k>=1:
        f.d.rectangle((141,461,641,557),fill=G)
        f.text(391,507,"보유  250",49,BG)
        f.text(840,507,"부족  200",49,Y)
        f.text(591,669,"450 − 250 = 200",57,Y)
    if k>=2:
        f.text(1478,243,"재료   ·   Cotton Plort",43,M)
        materials(f,1292,410)
        if k>=3:
            f.text(1478,663,"0 / 10",68,G)
    f.note("목장에서 필요한 재료를 더 찾습니다." if k>=4 else "제작 전 장비 화면을 읽어 옮긴 수치입니다.")
    return f


def wipes(i,grab):
    f=Frame("첫 일당으로 밀대를 바꿨다면?","가상 실험   ·   유리 12칸")
    a=cue("08",2,.2)
    b=cue("08",3,.44)
    c=cue("08",4,.6)
    d=cue("08",5,.82)
    counts=(12*progress(i,a,b),6*progress(i,c,d))
    for j,x in enumerate((282,1126)):
        f.text(x+256,210,("한 칸짜리","두 칸짜리")[j],50,Y if not j else G)
        cleaned=wipe_view(f,grab,2.13,x,300,512,counts[j],1+j)
        f.text(x+256,752,f"{cleaned}번",56,WHITE)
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
    if k>=3:
        f.text(1410,206,"청소 예시   ·   넓은 밀대",45,G)
        wipe_view(f,grab,2.13,1138,269,544,6,2)
        blade(f,1274,765,272)
    elif k:
        f.text(1410,206,"다음   ·   자원 채집 장비",45,G)
        f.text(1410,358,"200 더 모으기",55,Y)
        if k>=2:
            materials(f,1224,474)
            f.text(1410,689,"재료 10개 찾기",46,G)
    else:
        f.text(1410,510,"이제 뭘 해 볼까요?",52,M)
    f.text(960,835,"목장 실황과 자체 도식   ·   "+NOTICE,35,M)
    return f


def stop(i,grab):
    f=Frame("그만둘 자리도 설계합니다.","가상의 작업 마감 화면")
    k=step("12",i,.21,.48,.69,.87)
    start=cue("12",3,.48)
    end=min(start+120,cue("12",4,.69))
    wiped=progress(i,start,end)
    wipe_view(f,grab,min(7.83,.1+max(0,i-start)/60),222,233,664,11+wiped)
    f.text(1360,299,("벌써 이 시간?","오늘 할 일","마지막 한 칸" if wiped<1 else "열두 칸 완료","다음은?","한 건 해냈습니다")[k],60,Y)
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
        f.text(1360,522,"11 / 12" if wiped<1 else "12 / 12",89,G)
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
    filmed={"01":one,"02":corral,"04":last,"06":lab,"08":wipes,"10":chest,"11":another,"12":stop}
    if scene in filmed:
        return filmed[scene](i,grab).im
    return {"03":tasks,"05":baking,"07":costs,"09":automate,"13":recap}[scene](i).im
