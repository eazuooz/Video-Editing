"""GE21. Compare existing play, an original paper mystery and an independent Unity test."""
from pathlib import Path
from math import cos, sin, pi
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((18,22,20,21,22,20,21,25,30,24,21,20,18,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
INK="대난투   ·   Super Smash Bros."
RUN="스플래툰 3   ·   Squid, Kid, Salmonid"
BOTH="Squid, Kid, Salmonid   /   Super Smash Bros."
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


def two(f,grab,x,y,left,right):
    for j,(media,t) in enumerate((("dynamo",left),("ink",right))):
        a=x+j*905
        pic(f,grab(media,t),a,y,838,471)
        f.text(a+419,y-53,("스플래툰 3    새먼 런","슈퍼 스매시브라더스 얼티밋")[j],42,(Y,BLUE)[j])


def first(i,grab):
    # At normal speed, introduce both actions before comparing the stills.
    cut=max(221,cue("01",3,.43))
    k=step("01",i,.18,.43,.62,.81)
    if i<cut:
        f=Frame("커다란 롤러, 어디서 보셨죠?",RUN)
        t=8.28+i/60 if i<220 else 10.71
        pic(f,grab("dynamo",t),88,171,1104,621)
        f.text(1511,318,"다이너모 롤러",52,Y)
        f.text(1511,488,"노랗게 칠한다",52)
        if i>=220:
            f.arrow(1112,715,940,688,Y,8)
        f.note("롤러를 든 손과 앞에 튀는 잉크를 보세요.")
    elif k<4 or i<cut+57:
        f=Frame("롤러를 들고 대전 무대에 서면?",INK)
        t=min(12.19,11.27+(i-cut)/60)
        if i>=cut+57:
            t=min(12.10,11.27+max(0,i-max(cut+57,cue("01",4,.62)))/265)
        pic(f,grab("ink",t),88,171,1104,621)
        f.text(1511,318,"잉클링의 기술",53,BLUE)
        f.text(1511,488,"상대를 묻는다",52)
        if t>11.98:
            stare(f,464,666,103)
        f.note("바닥에 남은 파란 길을 따라가 보세요.")
    else:
        f=Frame("달라진 쓰임새, 남아 있는 특징",BOTH)
        two(f,grab,88,263,10.71,11.45)
        f.note("두 게임에 남은 동작   ·   롤러로 칠하기")
    return f


def wish(i,grab):
    f=Frame("내 손으로 해 보고 싶었던 것",RUN)
    k=step("02",i,.27,.49,.76)
    t=min(8.69,4.75+i/60) if i<239 else min(7.87,6.15+max(0,i-cue("02",2,.27))/162)
    pic(f,grab("dynamo",t),88,178,1088,612)
    if t>=7.4 and t<7.9:
        stare(f,644,524,79)
    if k<2:
        f.text(1508,329,"자기 색 잉크",53,Y)
        f.arrow(1508,400,1508,534,G,8)
        f.text(1508,623,"잠수해 헤엄치기",47,G)
        f.note("여러분이라면 무엇부터 해 보시겠어요?")
    else:
        f.text(1508,302,"라이선스 게임",55,G)
        f.text(1508,456,"사용 허락을 받아",46)
        f.text(1508,542,"기존 작품을 게임으로",46)
        f.note("좋아했던 장면을 내 손으로 해 보는 즐거움")
    return f


def paper(f,x,y,label,active=False,seal=False):
    c=Y if active else M
    f.d.polygon([(x-118,y-137),(x+55,y-137),(x+118,y-74),(x+118,y+137),(x-118,y+137)],fill=c)
    f.d.polygon([(x+55,y-137),(x+118,y-74),(x+55,y-74)],fill=GRID)
    if seal:
        f.d.rectangle((x-100,y-32,x+100,y+64),outline=BG,width=5)
        f.line(x-100,y-32,x,y+26,BG,5)
        f.line(x+100,y-32,x,y+26,BG,5)
    else:
        for n in range(5):
            a=y-67+n*42
            f.line(x-80,a,x+(40 if not n else 80),a,BG,5)
            if n==2:
                f.line(x-55,a,x+65,a,BLUE if active else c,12)
    f.text(x,y+208,label,46,c)


def mystery(i):
    k=step("03",i,.2,.42,.59,.79)
    f=Frame("이미 범인을 아는 독자에게","가상 탐정 만화")
    paper(f,354,434,"지워진 장부",k in (1,2))
    f.arrow(539,440,704,440,M,7)
    f.dot(951,435,GRID,147)
    f.text(951,439,"?" if k<2 else "범인",91,Y)
    f.text(951,642,"마지막 장",45)
    f.arrow(1168,440,1320,440,M,7)
    f.d.rounded_rectangle((1377,327,1732,551),radius=19,outline=G,width=10)
    f.text(1555,439,"누가?" if k<4 else "알아요",57,G)
    f.text(1555,642,"게임의 첫 질문",45)
    f.note(("1980년대부터 이어진 고민","탐정 만화를 게임으로 옮긴다고 합시다.","만화가 끝날 때 독자는 범인을 압니다.","첫 문제에 답을 이미 알고 있다면?","게임을 시작하기 전에 정답이 공개됐습니다.")[k])
    return f


def evidence(f,i,start,choice):
    for j,(x,label) in enumerate(((460,"장부"),(960,"편지"),(1460,"영수증"))):
        paper(f,x,489,label,choice and i>=start+40 and j==0,j==1)
    x=960-int(500*progress(i,start,start+40)) if choice else 960
    if i>=start:
        f.d.polygon([(x-18,218),(x+18,218),(x+82,346),(x-82,346)],fill="#31687a")
        f.line(x-91,346,x+91,346,BLUE,9)
        f.dot(x,218,BLUE,22)
        f.text(1211,228,"푸른빛 한 번",43,BLUE)


def question(i):
    f=Frame("결말을 지키고 질문을 바꾼다면?","가상 탐정 만화")
    k=step("04",i,.24,.44,.62,.82)
    evidence(f,i,cue("04",3,.44),False)
    f.note(("주인공과 결말은 그대로","탐정만 쓸 수 있는 능력을 고릅니다.","빛이 닿으면 지운 글씨가 보입니다.","세 곳 중 한 곳에만 빛을 쓸 수 있다면?","범인을 맞히기에서 증거를 찾기로")[k])
    return f


def summon(i):
    f=Frame("소설에서 발견한 조작 하나","여신전생   ·   개념도")
    k=step("05",i,.21,.45,.63,.83)
    f.d.rounded_rectangle((204,271,868,641),22,outline=G,width=10)
    f.line(536,641,536,711,G,11)
    f.line(391,711,681,711,G,12)
    f.text(536,364,"소설 속 컴퓨터",51,G)
    f.text(536,491,"악마 소환" if k>=2 else "어떤 설정?",59)
    if k>=2:
        f.arrow(941,456,1170,456,Y,10)
    f.text(1491,254,"게임에서 고르는 동료",44)
    for j,letter in enumerate(("가","나","다")):
        x=1293+j*193
        color=Y if k>=3 and j==1 else M
        f.dot(x,460,color,73,True)
        f.text(x,460,letter,58,color)
    if k>=3:
        f.arrow(1486,665,1486,557,Y,8)
    f.note(("소설의 설정에서 시작한 게임","여신전생에서 이어지는 페르소나","컴퓨터로 악마를 부릅니다.","전투에 누구를 부를까?","읽던 능력이 내 선택으로 바뀝니다.")[k])
    return f


def fuse(i):
    f=Frame("한 번의 소환에서 이어진 고민","패미컴판 여신전생   ·   선택의 예")
    k=step("06",i,.2,.38,.63,.82)
    f.dot(334,449,R,112,True)
    f.text(334,449,"적",59,R)
    f.text(620,363,"교섭",47,G)
    f.arrow(493,449,741,449,G if k else GRID,9)
    f.dot(907,449,G,119,True)
    f.text(907,449,"동료",57,G)
    for j,(y,label,c) in enumerate(((294,"계속 함께 싸운다",G),(624,"합체로 새 동료를 얻는다",Y))):
        f.arrow(1055,425+48*j,1238,y,c if k>=2 else GRID,9)
        if k>=2:
            f.text(1535,y,label,45,c)
    f.note(("패미컴판에서 더한 규칙","대화로 동료를 얻습니다.","동료들을 합체할 수 있습니다.","지금 데려갈까, 새 동료를 얻을까?","선택 하나가 다음 선택을 부릅니다.")[k])
    return f


def release(i):
    f=Frame("팬의 달력으로 본 출시일","가상의 개봉 일정")
    k=step("07",i,.19,.41,.61,.8)
    f.line(151,481,1769,481,M,5)
    for x,label in ((234,"만화"),(643,"피규어"),(1072,"극장 개봉"),(1577,"팬 행사")):
        f.dot(x,481,G if x==1072 else M,18)
        f.text(x,388,label,46,G if x==1072 else WHITE)
    if k>=1:
        x=1072-round(293*progress(i,cue("07",4,.61),cue("07",4,.61)+65))
        c=Y if k<3 else R
        f.arrow(x,602,x,516,c,10)
        f.text(x,673,"게임 출시",54,c)
    f.note(("한 작품을 여러 방식으로 만납니다.","극장을 나온 날 바로 게임을 켠다면?","화면에서 본 기술을 내 손으로","개봉 전에 결말이 먼저 공개된다면?","같은 장면의 가치도 순서에 따라 달라집니다.")[k])
    return f


def movies(i):
    f=Frame("다시 보고 싶은 장면, 다시 하고 싶은 승부","나루티밋 스톰   ·   설계 제안")
    k=step("08",i,.16,.34,.55,.73,.86)
    for j,y in enumerate((366,628)):
        f.text(252,y,("첫 승부","재도전")[j],51)
        start=466
        for width,label,c in ((765 if not j or k<5 else 360,"명장면 연출" if not j or k<5 else "건너뛰기",Y),(505,"직접 조작",G)):
            f.d.rounded_rectangle((start,y-64,start+width,y+64),13,fill=c)
            f.text(start+width//2,y,label,52,BG)
            start+=width+32
    f.note(("전투와 이어지는 연출도 볼거리입니다.","아끼던 대결을 다시 만나는 기쁨","애니메이션과 게임을 비교하는 즐거움","같은 전투에 열 번 도전한다면?","첫 승부에는 장면을 충분히","재도전할 때는 조작으로 바로 돌아가도록")[k])
    return f


def pilots(i):
    f=Frame("조종석 밖의 모습은 누가 정할까?","원작의 설정과 새 동작")
    k=step("09",i,.15,.31,.45,.56,.72,.87)
    for j,(x,name,role) in enumerate(((417,"폭스","전투기 조종"),(1093,"캡틴 팔콘","레이싱"))):
        f.text(x,241,name,53,G)
        f.d.rounded_rectangle((x-222,340,x+222,502),28,outline=G,width=7)
        f.text(x,421,role,46)
        if j and k>=5:
            f.arrow(x,521,x,631,Y,9)
            f.text(x,704,"팔콘 펀치",49,Y)
        else:
            f.text(x,668,"맨손 기술은?",45,M)
    if k>=6:
        f.text(1610,288,"만약 총이",43,R)
        f.text(1610,365,"주무기였다면",43,R)
        f.arrow(1610,438,1610,572,R,9)
        f.text(1610,649,"원거리 전투?",46,R)
    f.note("알려진 특징은 지키고, 비어 있는 동작은 새롭게 상상합니다.")
    return f

def compare(i,grab):
    f=Frame("롤러가 만든 다음 기회",BOTH)
    k=step("10",i,.22,.43,.62,.82)
    # First play both in real time. Then revisit each weapon during its own line.
    if k==0:
        a=min(11.91,10.17+i/60)
        b=min(12.20,11.27+i/60)
    elif k==1:
        a=min(11.78,10.17+max(0,i-cue("10",2,.22))/205)
        b=11.39
    else:
        a=10.71
        b=min(12.08,11.27+max(0,i-cue("10",3,.43))/308)
    two(f,grab,88,263,a,b)
    if k>=3 and b>=12:
        stare(f,1294,652,72)
    f.note(("같은 계열의 도구, 다른 쓰임새","왼쪽   ·   다이너모 롤러를 휘둘러 앞에 칠하기","오른쪽   ·   롤러를 밀어 파란 길을 냅니다.","맞은 상대가 잠깐 땅에 묻힙니다.","칠하는 동작에서 다음 공격 기회까지")[k])
    return f


def swim(i,grab):
    f=Frame("무기에서 눈을 떼고 보세요",BOTH)
    k=step("11",i,.21,.44,.65,.8)
    if k==0:
        a=min(8.39,5.75+i/60)
        b=min(8.55,7.39+i/60)
    elif k==1:
        a=min(8.15,5.75+max(0,i-cue("11",2,.21))/111)
        b=7.52
    else:
        a=7.43
        b=min(8.27,7.39+max(0,i-cue("11",3,.44))/282)
    two(f,grab,88,263,a,b)
    if k>=3:
        for x,y in ((569,492),(1256,548)):
            stare(f,x,y,66)
    f.note(("잉크에 몸을 숨기는 순간","왼쪽   ·   자기 색 잉크를 따라 올라갑니다.","오른쪽   ·   폭발 사이로 잉크에 들어갑니다.","세로로 긴 잉크 게이지를 찾아보세요.","무기와 함께 익숙한 몸짓도 따라왔습니다.")[k])
    return f


def demo(f,src,x,y,w):
    pic(f,src,x,y,w,round(w*458/1760),(80,332,1840,790))


def power(i,grab):
    f=Frame("누구 손에 쥐여 줄까?","유니티   ·   능력과 아이템 실험")
    n=round(REFERENCE_SECONDS["12"]*60)
    b=max(229,min(cue("12",3,.43),n-454))
    a=max(0,min(cue("12",2,.2),b-229))
    if i<b:
        t=min(8.79,5+max(0,i-a)/60)
        f.text(960,231,"왼쪽만 쏘는 푸른빛" if i>=a else "가상 탐정 만화의 능력을 정한다면?",48,BLUE)
        demo(f,grab("boost",t),129,332,1662)
        f.note("인물에게 속한 능력")
    else:
        t=min(20.52,13+(i-b)/60)
        f.text(960,231,"둘 다 노릴 수 있는 물건",48,R)
        demo(f,grab("boost",t),129,332,1662)
        f.note("누구나 접근하는 공용 규칙" if i<cue("12",5,.8) else "탐정만의 특별한 능력은 어느 쪽일까요?")
    return f


def together(i,grab):
    k=step("13",i,.26,.51,.73)
    if k==0:
        f=Frame("능력은 남기고 단서는 나눈다","유니티   ·   독립 실험")
        for j,(t,label) in enumerate(((6.43,"푸른빛은 탐정만"),(17.33,"단서는 누구나"))):
            x=90+906*j
            box=(103,337,903,787) if not j else (560,337,1360,787)
            pic(f,grab("boost",t),x,288,835,470,box)
            f.text(x+417,226,label,46,BLUE if not j else R)
        f.note("공통 규칙과 고유 능력을 함께 둡니다.")
    else:
        f=Frame("다음 행동은 함께 결정합니다","가상 탐정 만화   ·   설계 예시")
        evidence(f,i,cue("13",3,.51),True)
        f.note("친구의 편지와 내가 찾은 장부" if k==1 else "한 번뿐인 푸른빛, 어디에 쓸까요?" if k==2 else "이미 읽은 결말에도 직접 찾은 증거가 남습니다.")
    return f


def recap(i,grab):
    f=Frame("팬의 손에 남길 것","Super Smash Bros.   /   유니티 실험")
    k=i>=cue("14",2,.47)
    pic(f,grab("ink",11.48),90,217,828,466)
    pic(f,grab("boost",6.43),1000,217,828,466,(106,337,906,787))
    f.text(504,742,"해 보고 싶었던 동작",49,BLUE)
    f.text(1414,742,"내가 내릴 결정",49,G if k else M)
    f.note("원작의 매력에 플레이어의 선택 하나를 더합니다.")
    return f


def render(scene,u,grab):
    n=round(REFERENCE_SECONDS[scene]*60)
    assert n>=MIN[scene]
    i=round(u*n)
    live={"01":first,"02":wish,"10":compare,"11":swim,"12":power,"13":together,"14":recap}
    if scene in live:
        return live[scene](i,grab).im
    return {"03":mystery,"04":question,"05":summon,"06":fuse,"07":release,"08":movies,"09":pilots}[scene](i).im
