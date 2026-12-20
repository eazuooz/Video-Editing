"""GE13. An empty stretch, a growing purse and a new way to use the next field."""
from PIL import Image
from early import Frame, G, R, M, Y, WHITE, GRID

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1,12)),
                             (20,21,21,23,19,20,21,21,24,23,10)))
CUE_FRAMES = {}
CREDIT="젤다의 전설 브레스 오브 더 와일드  ·  Archive 64"
HADES="하데스 II  ·  Jamaiplays"
# Local presentation times as integer 60Hz ticks. The boss recording has stream commentary.
LIVE={"01":("hill",30,360,"정상에서 검을 얻는다면?"),
      "04":("hill",60,720,"어느 순간 상자가 보였나요?"),
      "05":("siren",990,750,"셋 중에 누구부터 노릴까?"),
      "06":("siren",1830,690,"바닥의 붉은 원과 그 사이"),
}


OCARINA="시간의 오카리나  ·  LongplayArchive"
FIELD_CREDIT="Archive 64  /  LongplayArchive"


def village_frame():
    # If the voice lingers on the sword, hold the reveal until the village cue.
    last=round(60*REFERENCE_SECONDS["09"])-390
    return max(720,min(cue("09",4,.5),last))


def audio_windows(scene):
    length=REFERENCE_SECONDS[scene]
    if scene=="08":
        return (("kokiri",0.,14/length,126,140),)
    if scene=="09":
        t=village_frame()/60
        return (("kokiri",0.,12/length,141.5,153.5),
                ("kokiri",t/length,(t+6.5)/length,193.5,200))
    if scene not in ("01","04"):
        return ()
    key,start,count,_=LIVE[scene]
    return ((key,0.,count/(60*length),start/60,(start+count)/60),)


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

def hallway(i,grab):
    if i<720:
        take=i//240
        frame=810+i%240
        speed=f"1배속  {take+1}/3"
        note=("노란 선을 넘으면 무엇이 기다릴까요?",
              "이 방에선 공격을 피할 필요가 없어요.",
              "오른쪽 상자까지 길이 열려 있습니다.")[take]
    else:
        frame=min(1020,900+(i-720)//2)
        speed="절반 속도" if i<960 else "정지"
        note="피할 자리를 찾던 눈이 상자를 찾습니다."
    f=Frame("전투 뒤에 비워 둔 방","Unity 직접 시연  ·  "+speed)
    f.pic(140,230,1640,339,grab("hall",frame/60),(50,320,1870,696))
    # The camera follows the actor. Mark room order independently of screen coordinates.
    for x,label,c in ((312,"이전 방",M),(922,"경계선",Y),(1520,"다음 상자 앞",G)):
        reached=frame>=(810 if c==M else 900 if c==Y else 1020)
        f.text(x,675,label,46,c if reached else M)
    f.arrow(512,676,743,676,Y if frame>=900 else GRID)
    f.arrow(1102,676,1302,676,G if frame>=1020 else GRID)
    f.note(note)
    return f


def ocarina(f,raw):
    # Retain the full 4:3 field and its rupee meter, without stretching.
    f.im.paste(raw.resize((928,696),Image.Resampling.BILINEAR),(93,175))


def compare(i,grab):
    if i<840:
        f=Frame("싸우지 않고 얻은 것은?",OCARINA+"  ·  1배속")
        raw=grab("kokiri",126+i/60)
        ocarina(f,raw)
        # The HUD disappears during the crawl cutscene. Keep its opening count as a reference.
        baseline=i<336
        f.text(1423,290,"구멍을 나오기 전" if baseline else "왼쪽 아래를 보세요",44,M)
        meter=grab("kokiri",126) if baseline else raw
        f.pic(1202,385,442,270,meter,(85,903,306,1038))
        f.text(1423,751,"출발할 때의 루피" if baseline else "지금 가진 루피",47,G)
        return f
    f=Frame("상자에 닿기 전, 벌써 두 루피",OCARINA+"  ·  1초 간격")
    for j,t in enumerate((134,135,136)):
        x=107+598*j
        raw=grab("kokiri",t)
        f.pic(x,218,480,360,raw,(0,0,1440,1080))
        f.pic(x+100,619,280,171,raw,(85,903,306,1038))
        if j<2:
            f.arrow(x+505,694,x+573,694,G,6)
    return f


def prep(i,grab):
    start=village_frame()
    if i<start:
        still=i>=720
        f=Frame("상자를 열어 보니",OCARINA+("  ·  정지" if still else "  ·  1배속"))
        raw=grab("kokiri",151 if still else 141.5+i/60)
        ocarina(f,raw)
        if i<540:
            f.text(1424,423,"이번에도",51,M)
            f.text(1424,549,"루피일까요?",60,Y)
        else:
            f.pic(1132,260,600,420,grab("kokiri",151),(456,196,1086,637))
            f.text(1432,766,"코키리의 검",50,G)
        return f
    still=i>=start+390
    f=Frame("잠시 뒤  ·  마을 풀밭에서",OCARINA+("  ·  정지" if still else "  ·  1배속"))
    raw=grab("kokiri",199.5 if still else 193.5+(i-start)/60)
    ocarina(f,raw)
    f.text(1424,267,"검을 쓸 곳이 생깁니다",48,G)
    f.text(1424,382,"풀밭에 들어올 때",36,M)
    f.pic(1254,425,340,208,grab("kokiri",193.5),(85,903,306,1038))
    f.pic(1254,654,340,208,raw,(85,903,306,1038))
    f.text(1182,756,"지금",34,Y)
    return f


def paths(i,grab):
    f=Frame("멀리 돌아온 보람이 남을까?", "가상 전투  ·  "+FIELD_CREDIT)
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
    f.pic(678,400,232,131,grab("kokiri",151),(240,250,1200,790))
    f.text(967,466,"검을 얻고 돌아왔다면?",40,Y,"l")
    return f


def finish(i,grab):
    f=Frame("다음 고개는 수월해지도록",FIELD_CREDIT)
    parts=(("hill",2.8,"고비에서 궁리하기",(235,54,1635,1034)),
           ("hill",7.9,"평지에서 챙기기",(314,54,1714,1034)),
           ("kokiri",151,"미리 준비해 두기",(215,181,1225,889)))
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
        f=hallway(i,grab)
    elif scene=="08":
        f=compare(i,grab)
    elif scene=="09":
        f=prep(i,grab)
    elif scene=="10":
        f=paths(i,grab)
    elif scene=="11":
        f=finish(i,grab)
    else:
        raise KeyError(scene)
    return f.im
