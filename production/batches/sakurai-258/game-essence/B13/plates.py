"""GE13. Compare actual viewing times, preserving the original Unity pickup event."""
from PIL import Image
from early import Frame, G, R, M, Y, WHITE, GRID

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1,12)),
                             (20,21,21,23,19,20,23,17,21,23,10)))
CUE_FRAMES = {}
CREDIT="젤다의 전설 브레스 오브 더 와일드  ·  Archive 64"
HADES="하데스 II  ·  Jamaiplays"
# Local presentation times as integer 60Hz ticks. The boss recording has stream commentary.
LIVE={"01":("hill",30,360,"정상에서 검을 얻는다면?"),
      "04":("hill",60,720,"어느 순간 상자가 보였나요?"),
      "05":("siren",990,750,"셋 중에 누구부터 노릴까?"),
      "06":("siren",1830,690,"바닥의 붉은 원과 그 사이"),
      "09":("pepper",630,660,"설산에 가기 전, 잠깐 들른 냄비")}


def audio_windows(scene):
    if scene not in ("01","04","09"):
        return ()
    key,start,count,_=LIVE[scene]
    return ((key,0.,count/(60*REFERENCE_SECONDS[scene]),start/60,(start+count)/60),)


def cue(scene,n,ratio):
    frames=CUE_FRAMES.get(scene,())
    return frames[n-1] if len(frames)>=n else round(60*REFERENCE_SECONDS[scene]*ratio)


def live(grab,key,t,title):
    boss=key=="siren"
    f=Frame(title,(HADES if boss else CREDIT)+"  ·  1배속")
    raw=grab(key,t)
    if boss:
        # The streaming chat occupies the bottom strip. Keep the health bar and whole arena.
        raw=raw.crop((0,0,1920,1024))
    f.im.paste(raw.resize((1316 if boss else 1248,702),Image.Resampling.BILINEAR),
               (302 if boss else 336,167))
    return f


def hits(f,x,y,count,col):
    for j in range(4):
        cx=x+82*j
        f.dot(cx,y,col if j<count else GRID,32,True)
        if j<count:
            f.text(cx,y,str(j+1),34,WHITE)


def opening(i,grab):
    f=Frame("두 배 강한 검을 얻었는데…","가상 전투  ·  비교 예")
    f.pic(93,207,738,583,grab("hill",2.8),(295,47,1525,1019))
    f.text(462,835,"등반 장면  ·  Archive 64",34,M)
    for n,(label,c) in enumerate((("검을 얻기 전",G),("검을 얻은 뒤",Y))):
        if n and i<cue("01",4,.43):
            break
        y=304+245*n
        f.text(938,y,label,42,c,"l")
        hits(f,1321,y,4,c)
        f.text(1795,y,"4대",51,c,"r")
    if i>=cue("01",5,.57):
        f.text(1364,752,"내가 왜 산을 올랐지?",48,WHITE)
    return f


def graph(i):
    f=Frame("수치가 휘어도 네 번인 이유","가상 전투  ·  한 번에 같은 피해")
    bent=i>=cue("02",4,.46)
    f.text(458,221,"제곱으로 증가" if bent else "일정하게 증가",47,Y)
    f.line(142,705,818,705,M,4)
    f.line(142,705,142,300,M,4)
    for n in range(1,4):
        x=194+260*(n-1)
        f.line(x,340,x,700,GRID,3)
        f.text(x,762,str(n)+"단계",35,M)
    f.text(295,831,"적 체력",37,R)
    f.text(602,831,"공격력",37,G)
    for col,mult in ((R,4),(G,1)):
        points=[]
        for a in range(101):
            level=1+2*a/100
            scale=level**2/9 if bent else level/3
            points.append((194+5.2*a,705-98*mult*scale))
        f.d.line(points,fill=col,width=9)
        for a in (0,50,100):
            f.dot(*points[a],col,13)
    f.line(886,209,886,846,GRID,3)
    f.text(1362,225,"적 체력  ÷  공격력  =  횟수",44,WHITE)
    rows=[(40,10),(160,40),(360,90)] if bent else [(40,10),(80,20),(120,30)]
    for j,(health,attack) in enumerate(rows):
        if j and i<cue("02",j+2,.15*j):
            break
        y=355+j*170
        f.text(1086,y,str(health),53,R)
        f.text(1230,y,"÷",44,M)
        f.text(1382,y,str(attack),53,G)
        f.text(1512,y,"=",44,M)
        f.text(1697,y,"4대",53,Y)
    return f


def profile(i,grab):
    f=Frame("똑같은 오르막에 쉼터만 놓으면?", "등산로 설계")
    f.text(91,248,"일정한 비탈",43,M,"l")
    f.line(444,405,1324,192,M,7)
    if i>=cue("03",2,.19):
        for j in range(1,4):
            x=444+220*j
            y=405-53.25*j
            f.dot(x,y,Y,15)
            f.text(x,y-55,"쉼터",35,Y)
    f.pic(1408,187,397,246,grab("hill",2.8),(182,51,1730,1010))
    if i>=cue("03",4,.50):
        f.text(91,601,"굴곡진 산길",43,G,"l")
        pts=[(444,798),(589,635),(748,635),(839,677),(1056,519),(1166,641),(1324,585)]
        f.d.line(pts,fill=G,width=8)
        for (x,y),word in zip((pts[1],pts[2],pts[4]),("비탈","평지","고개")):
            f.dot(x,y,G,14)
            f.text(x,y-58,word,35,G)
        f.pic(1408,496,397,246,grab("hill",5),(182,51,1730,1010))
    f.text(1609,814,"Archive 64",32,M)
    return f


def loot(i,grab):
    f=Frame("등반할 때와 발이 땅에 닿은 뒤",CREDIT)
    for n,(time,label,col) in enumerate(((2.8,"벽에서는 남은 힘",G),(7.9,"평지에서는 보물상자",Y))):
        x=91+n*922
        f.pic(x,191,815,459,grab("hill",time),(0,0,1920,1080))
        cx=x+(376 if n==0 else 421)
        f.dot(cx,394 if n==0 else 455,col,54 if n==0 else 91,True)
        f.text(x+407,703,label,45,col)
    if i>=cue("04",5,.53):
        f.pic(505,756,478,115,grab("hill",10.2),(535,343,1376,545))
        f.text(1055,814,"폭탄 화살  ×  5",44,Y,"l")
    return f


def band(grab):
    f=Frame("드럼 앞에서 길이 막힌다면?",HADES+"  ·  정지 관찰")
    f.pic(96,224,962,513,grab("siren",19),(0,0,1920,1024))
    f.dot(455,441,G,88,True)
    f.dot(692,597,R,114,True)
    f.text(1129,298,"무대를 함께 쓰는 셋",44,WHITE,"l")
    f.text(1129,435,"드럼  ·  보컬  ·  기타",46,G,"l")
    f.text(1129,590,"겹치는 바닥 공격",48,R,"l")
    f.note("공격할 빈틈을 만들려면 누구부터 노릴까요?")
    return f


def pearl(grab):
    f=Frame("내가 고른 순서로 고비 넘기",HADES+"  ·  전략 예")
    f.pic(98,260,690,388,grab("siren",17),(0,0,1596,898))
    f.text(443,719,"드럼부터 공략해 본다면",43,G)
    f.arrow(839,455,1004,455,M)
    f.text(1402,260,"승리 보상",45,M)
    f.dot(1402,460,Y,112,True)
    f.dot(1402,460,WHITE,77)
    f.dot(1375,424,G,17)
    f.text(1402,667,"진주",58,Y)
    f.text(1402,763,"보상 설명도",34,M)
    return f

def test(grab,idx,tag,note,answer=False):
    f=Frame("빨간 물건을 챙길 틈이 있을까?", "Unity 직접 시연  ·  "+tag)
    for n,(label,col) in enumerate((("발사 유지",R),("잠시 중단",G))):
        x=90+n*923
        f.text(x+407,222,label,48,col)
        raw=grab("pause",(idx+n*720)/60)
        f.pic(x,317,814,260,raw,(296,342,1624,767))
        if answer:
            f.dot(x+407,468,col,67,True)
            f.text(x+407,683,"획득" if n and idx>=377 else "물건이 남아 있음",42,col)
        else:
            f.text(x+407,679,("피격 발생" if idx>=229 else "접근 중") if not n
                   else ("획득" if idx>=377 else "접근 중"),42,col)
    f.note(note)
    return f


def pickup(i,grab):
    if i<1260:
        take=i//420+1
        note=("양쪽 모두 왼쪽 인물이 출발합니다.","같은 명령으로 가운데까지 이동합니다.",
              "빨간 물건이 먼저 사라지는 쪽을 보세요.")[take-1]
        return test(grab,i%420,f"1배속  {take}/3",note)
    return test(grab,419,"정지","두 사람의 출발 위치와 이동 명령은 같습니다.",True)


def compare(i,grab):
    if i<252:
        return test(grab,336+i//3,"1/3배속","물건을 줍는 순간을 다시 보세요.")
    return test(grab,377,"같은 순간  ·  시작 후 6.28초",
                "싸움이 쉬어 가는 동안 보상을 챙깁니다.",True)


def prep(grab):
    f=Frame("미리 들른 곳이 다음 길을 바꿉니다",CREDIT)
    f.pic(90,254,799,451,grab("pepper",18.5),(463,237,1467,804))
    f.pic(1029,254,799,451,grab("hill",2.8),(0,0,1920,1080))
    f.arrow(916,475,1000,475,Y)
    f.text(489,784,"요리 효과  ·  추위 가드 5분",46,G)
    f.text(1428,784,"나중에 만나는 설산",46,Y)
    return f


def paths(i,grab):
    f=Frame("멀리 돌아온 보람이 남을까?", "레벨 스케일링  ·  가상 전투")
    f.text(167,464,"입구",47,M)
    f.dot(280,464,M,19)
    f.line(280,464,475,302,R,8)
    f.line(280,464,475,642,G,8)
    f.text(551,237,"경비병도 강화",44,R)
    f.text(551,740,"경비병은 유지",44,G)
    f.arrow(473,302,882,302,R)
    f.arrow(473,642,882,642,G)
    f.text(1198,302,"체력 80  ÷  공격력 20",46,WHITE)
    if i>=cue("10",4,.37):
        hits(f,1514,302,4,R)
        f.text(1634,399,"4대",46,R)
    if i>=cue("10",6,.60):
        f.text(1198,642,"체력 40  ÷  공격력 20",46,WHITE)
        hits(f,1514,642,2,G)
        f.text(1634,742,"2대",46,G)
    f.pic(421,400,232,131,grab("hill",10.2),(0,0,1920,1080))
    f.pic(678,400,232,131,grab("pepper",18.5),(0,0,1920,1080))
    f.text(967,466,"준비의 보람을 검에 적용하면?",40,Y,"l")
    return f


def finish(i,grab):
    f=Frame("다음 고개는 수월해지도록",CREDIT)
    parts=(("hill",2.8,"고비에서 궁리하기",(235,54,1635,1034)),
           ("hill",7.9,"평지에서 챙기기",(314,54,1714,1034)),
           ("pepper",18.5,"미리 준비해 두기",(320,92,1580,974)))
    active=2 if i>=cue("11",3,.5) else int(i>=cue("11",2,.23))
    for j,(key,t,word,crop) in enumerate(parts):
        x=91+j*595
        f.pic(x,250,548,384,grab(key,t),crop)
        if j==active:
            f.line(x,641,x+548,641,Y,12)
        f.text(x+274,742,word,44,Y if j==active else WHITE)
    return f


def render(scene,progress,grab):
    i=min(round(60*REFERENCE_SECONDS[scene])-1,round(60*REFERENCE_SECONDS[scene]*progress))
    if scene in LIVE:
        key,start,count,title=LIVE[scene]
        if i<count:
            return live(grab,key,(start+i)/60,title).im
    if scene=="01":
        f=opening(i,grab)
    elif scene=="02":
        f=graph(i)
    elif scene=="03":
        f=profile(i,grab)
    elif scene=="04":
        f=loot(i,grab)
    elif scene=="05":
        f=band(grab)
    elif scene=="06":
        f=pearl(grab)
    elif scene=="07":
        f=pickup(i,grab)
    elif scene=="08":
        f=compare(i,grab)
    elif scene=="09":
        f=prep(grab)
    elif scene=="10":
        f=paths(i,grab)
    elif scene=="11":
        f=finish(i,grab)
    else:
        raise KeyError(scene)
    return f.im
