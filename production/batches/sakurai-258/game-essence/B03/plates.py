"""GE03. Game UI is quoted in place. The vial, vines and payout tree are editorial examples."""
from PIL import Image
from early import Frame, G, GRID, M, R, Y, WHITE

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 14)),
                             (22, 23, 25, 25, 24, 22, 22, 23, 23, 24, 22, 24, 10)))
CUE_FRAMES = {}
# Real-time in/out in 60 Hz units. Pokémon's source rate is 30 fps.
TAKES = {"02": ("rescue", 6180, 690), "05": ("goblu", 90, 600),
         "06": ("goblu", 780, 750), "08": ("rescue", 5520, 540)}
LABELS = {"rescue": "구조대 DX  ·  LongplayArchive", "goblu": "33 원정대  ·  Zutch Korr"}
HALL = (730, 286, 1430, 706)
VIAL = ((-16,-66), (16,-66), (16,-34), (40,-12), (40,35),
        (28,48), (-28,48), (-40,35), (-40,-12), (-16,-34), (-16,-66))


def cue(scene, n, fallback):
    frames = CUE_FRAMES.get(scene, ())
    return frames[n-1] if n<=len(frames) else round(60*REFERENCE_SECONDS[scene]*fallback)


def audio_windows(scene):
    if scene not in TAKES:
        return ()
    key, start, length = TAKES[scene]
    return ((key, 0., length/(60*REFERENCE_SECONDS[scene]), start/60, (start+length)/60),)


def vial(f, x, y, color=R):
    f.d.line([(x+a,y+b) for a,b in VIAL],fill=WHITE,width=6,joint="curve")
    f.line(x-22,y-66,x+22,y-66,Y,10)
    f.d.polygon([(x-31,y+1),(x+31,y+1),(x+31,y+31),(x+22,y+40),
                 (x-22,y+40),(x-31,y+31)],fill=color)
    f.line(x-19,y+9,x-19,y+22,WHITE,6)


def hallshot(f,grab,stamp=534):
    f.pic(88,208,980,588,grab("hall",stamp/60),HALL)


def opening(grab,i):
    f = Frame("저 상자까지만 가 볼까?", "Unity 시연  ·  가상 던전")
    hallshot(f,grab)
    f.dot(961,473,Y,81,True)
    if i>=cue("01",2,.12):
        vial(f,1240,351)
        f.text(1540,343,"남은 물약  1병",60,R)
    if i>=cue("01",4,.34):
        f.line(1160,489,1815,489,GRID)
        f.text(1490,589,"여기서 돌아간다",53,G)
    if i>=cue("01",5,.49):
        f.text(1490,719,"더 깊이 들어간다",53,Y)
    return f.im


def approach(grab,i):
    # The map marker and the chest are in the recorded scene. Keep their UI in step.
    if i < 540:
        stamp = 420+i%180
        tag = f"Unity  ·  1배속  {1+i//180}/3"
        focus = i//180
    else:
        stamp = min(534,420+(i-540)//2)
        tag = "Unity  ·  "+("절반 속도" if stamp<534 else "정지")
        focus = 3
    f = Frame(("발걸음을 따라가 보세요", "흰 점이 현재 위치입니다", "상자 앞을 막는 건?",
               "상자까지 갔다가 돌아올 수 있을까?")[focus],tag)
    shot=grab("hall",stamp/60)
    # The source title described map design. Preserve only the scene and live map.
    f.pic(88,184,1110,666,shot,HALL)
    f.pic(1230,191,600,382,shot,(1430,226,1870,506))
    if focus==1:
        f.d.rectangle((1219,177,1841,584),outline=G,width=6)
    if focus>=2:
        f.dot(1075,484,Y,86,True)
    f.text(1530,670,("사람", "지도", "분홍색 공", "가정  ·  닿으면 피해")[focus],
           48,(G,G,Y,R)[focus])
    if focus==3 and i>=cue("03",7,.72):
        f.text(1530,783,"돌아갈 힘도 남을까?",48,WHITE)
    return f.im


def wager(grab,i):
    f = Frame("50을 더 얻으려면 무엇을 걸까?", "가상 던전  ·  마을에 도착해야 내 돈")
    f.pic(93,252,616,370,grab("hall",8.9),HALL)
    f.text(401,715,"지금 든 돈   100",56,WHITE)
    for n,(row,name,amount,c) in enumerate(((275,"지금 귀환","100",G),
                                            (487,"상자 열고 귀환","150",Y),
                                            (699,"도중에 쓰러짐","0",R))):
        if i < cue("04",3+n,.26+n*.15):
            break
        f.line(727,487,827,487,GRID,7)
        f.line(827,487,827,row,GRID,7)
        f.arrow(827,row,939,row,c)
        f.text(980,row,name,53,WHITE,"l")
        f.text(1770,row,amount,86,c,"r")
    if i>=cue("04",6,.69):
        f.text(1284,831,"얻을 돈  +50       잃을 돈  −100",48,Y)
    return f.im


def live(grab,scene,i):
    key,start,length = TAKES[scene]
    if i>=length:
        return DETAILS[scene](grab,i)
    f=Frame({"02":"새 방에서 챙긴 것","05":"가정  ·  귀환과 회복이 쉽다면?","06":"동료의 체력에 주목하세요",
             "08":"두 번의 공격, 화면 아래에 뜬 판정"}[scene],LABELS[key]+"  ·  1배속")
    raw=grab(key,(start+i)/60)
    w=round(raw.width*688/raw.height)
    x=(1920-w)//2
    f.im.paste(raw.resize((w,688),Image.Resampling.BILINEAR),(x,174))
    if scene=="05":
        f.d.rectangle((x,180,x+108,670),outline=G,width=5)
    if scene=="06" and (i<150 or i>=565):
        f.d.rectangle((x+round(.88*w),773,x+w-6,858),outline=Y,width=6)
    if scene=="02" and i>=556:
        f.d.rectangle((x+606,745,x+1070,818),outline=Y,width=6)
    if scene=="08" and 285<=i<=321:
        f.d.rectangle((x+604,746,x+1082,816),outline=Y,width=6)
    return f.im


def loot(grab,i):
    f=Frame("손에 든 것이 생기는 순간",LABELS["rescue"]+"  ·  정지")
    raw=grab("rescue",113)
    f.pic(88,195,1008,567,raw,(0,0,1920,1080))
    f.d.rectangle((577,656,997,733),outline=Y,width=5)
    f.pic(1160,302,673,149,raw,(945,857,1595,1001))
    f.text(1496,574,"금화  100  획득",60,Y)
    if i>=cue("02",7,.71):
        f.text(960,837,"다음 방엔 더 좋은 게 있을까?",49,G)
    return f.im


def orders(grab,i):
    f=Frame("어느 차례에 무엇을 할까?",LABELS["goblu"]+"  ·  정지")
    shot=grab("goblu",10)
    f.pic(87,204,1120,591,shot,(0,0,2560,1350))
    f.d.rectangle((87,204,170,595),outline=G,width=6)
    f.arrow(182,385,282,385,G)
    f.text(312,382,"행동 순서",46,G,"l")
    f.text(1510,320,"가정",42,Y)
    f.text(1510,407,"귀환과 회복은 쉽다",47,WHITE)
    f.line(1250,511,1770,511,GRID)
    f.text(1510,624,"이번 차례엔?",58,G)
    f.text(1510,726,"공격  /  회복",48,WHITE)
    return f.im


def health(f,grab,stamp,x,caption,color):
    f.text(x+409,228,caption,47,color)
    f.pic(x,293,818,405,grab("goblu",stamp),(1995,1040,2540,1310))
    f.d.rectangle((x+450,558,x+737,664),outline=color,width=6)


def healed(grab,i):
    f=Frame("빛이 내린 뒤, 오른쪽 동료의 체력",LABELS["goblu"]+"  ·  정지")
    shot=grab("goblu",24)
    f.pic(86,212,1010,533,shot,(0,0,2560,1350))
    f.d.rectangle((978,674,1090,743),outline=G,width=6)
    f.pic(1150,230,650,427,shot,(2200,1090,2550,1320))
    f.text(1475,757,"131  /  291",61,G)
    return f.im


def recovery(grab,i):
    f=Frame("회복 한 번의 가치",LABELS["goblu"]+"  ·  체력 확대")
    health(f,grab,15,87,"회복 전  ·  17",R)
    health(f,grab,24,1015,"회복 후  ·  131",G)
    f.arrow(923,487,997,487,Y)
    f.text(960,808,("상대를 바로 쓰러뜨릴 수 있었다면?" if i>=cue("07",3,.31)
                    else "131 − 17 = 114 회복"),51,Y)
    return f.im


def feedback(grab,i):
    f=Frame("상대를 쓰러뜨린 기술의 판정은?",LABELS["rescue"]+"  ·  정지")
    for j,(t,label,color) in enumerate(((97,"효과가 별로다",R),(100,"그래도 상대는 쓰러졌다",G))):
        if j and i<cue("08",6,.62):
            break
        x=88+925*j
        raw=grab("rescue",t)
        f.pic(x,186,814,390,raw,(0,0,1920,920))
        f.pic(x,583,814,144,raw,(940,859,1760,1004))
        f.text(x+407,808,label,50,color)
    return f.im


def learning(grab,i):
    f=Frame("같은 적을 다시 만난다면",LABELS["rescue"]+"  ·  세 장면")
    panels=((94,(60,214,870,799),"첫 만남",M),
            (97,(929,678,1454,1057),"효과가 약함",R),
            (100,(813,218,1525,732),"전투 끝",G))
    for j,(t,crop,title,color) in enumerate(panels):
        x=90+604*j
        f.pic(x,206,530,383,grab("rescue",t),crop)
        f.text(x+265,664,title,48,color)
        if j<2:
            f.arrow(x+538,399,x+596,399,Y)
    if i>=cue("09",4,.43):
        f.text(960,809,"다음 만남   →   다른 기술부터 시험해 볼까?",49,Y)
    return f.im


def vines(f,x,y):
    # Dry twigs indicate the hypothetical clue, outside the captured gameplay.
    for n in range(3):
        yy=y+38*n
        f.d.line([(x,yy),(x+60,yy-27),(x+108,yy-5),(x+148,yy-21),
                  (x+235,yy+17),(x+310,yy-17)],fill=Y,width=12,joint="curve")
        f.line(x+108,yy-5,x+128,yy-43,Y,7)
        f.line(x+237,yy+17,x+272,yy+27,Y,6)


def damage(grab,i):
    f=Frame("마른 덩굴을 보자마자 떠오르는 기술은?", "가상 전투  ·  단서와 결과")
    f.pic(90,206,570,342,grab("hall",8.9),HALL)
    vines(f,223,628)
    f.text(375,814,"단서  ·  마른 덩굴",43,Y)
    if i<cue("10",4,.32):
        f.text(1210,465,"어떤 공격을 해 볼까?",61,G)
        return f.im
    f.text(824,225,"적 체력  10",57,WHITE,"l")
    for j,(name,value,color) in enumerate((("칼",6,M),("불",12,Y))):
        if j and i<cue("10",6,.60):
            break
        y=381+j*243
        f.text(824,y,name,56,color,"l")
        f.line(952,y,1672,y,GRID,43)
        f.line(952,y,952+60*value,y,color,43)
        f.line(1552,y-46,1552,y+46,WHITE,6)
        f.text(1787,y,value,60,color,"r")
        f.text(952,y+101,("4 남음  ·  반격 한 번","쓰러짐  ·  반격 없음")[j],46,(R,G)[j],"l")
    if i>=cue("10",8,.88):
        f.text(1660,826,"물약 보존",43,G)
    return f.im


def bonus(grab,i):
    if i<cue("11",3,.25):
        f=Frame("약점을 맞힌 보상", "가상 전투")
        hallshot(f,grab)
        f.text(1455,332,"피해가 커진다",51,Y)
        f.text(1455,482,"또는",39,M)
        f.text(1455,627,"공격이 한 번 더?",56,G)
        return f.im
    f=Frame("페르소나5 더 로열  ·  1 MORE", "행동 순서 도식")
    # This timeline is a rule diagram, not a reconstruction of a game HUD.
    steps=(("약점 공격","상대를 맞힌다",4,Y),("다운","적이 넘어진다",4,R),
           ("1 MORE","내가 다시 행동한다",5,G))
    for j,(label,note,k,color) in enumerate(steps):
        x=341+611*j
        active=i>=cue("11",k,.37+.12*(k-4))
        f.dot(x,423,color if active else GRID,42,not active)
        f.text(x,290,label,66,color if active else M)
        f.text(x,552,note,45,WHITE if active else M)
        if j<2:
            f.arrow(x+71,423,x+534,423,color if active else GRID,8)
    if i>=cue("11",7,.7):
        f.text(960,775,"“그럼 다음 상대에겐 뭘 써 볼까?”",54,G)
    return f.im


def return_trip(grab,i):
    f=Frame("같은 상자, 달라진 선택", "Unity 시연  ·  가상 전투의 결과")
    hallshot(f,grab,min(534,420+i))
    f.text(1450,232,"처음 만났을 때",45,M)
    f.text(1450,336,"물약 한 병이면 될까?",51,R)
    if i>=cue("12",4,.38):
        f.line(1144,438,1779,438,GRID)
        f.text(1450,531,"불이 통한다는 걸 알 때",43,M)
        f.text(1450,641,"한 번에 끝낼 수 있다",50,G)
        f.text(1450,764,"상자까지 가 보자",54,Y)
    return f.im


def closing(grab,i):
    f=Frame("다음 방에 들어가기 전", "오늘의 정리")
    hallshot(f,grab)
    for j,(label,c) in enumerate((("무엇을 더 얻을까?",Y),("무엇을 잃을까?",R),
                                  ("배운 걸 써 볼까?",G))):
        if i>=cue("13",j+1,.18*j):
            f.dot(1180,317+172*j,c,15)
            f.text(1233,317+172*j,label,54,c,"l")
    return f.im


DETAILS = {"02":loot,"05":orders,"06":healed,"08":feedback}
SCENES = {"01":opening,"03":approach,"04":wager,"07":recovery,"09":learning,
          "10":damage,"11":bonus,"12":return_trip,"13":closing}


def render(scene,progress,grab):
    total=round(REFERENCE_SECONDS[scene]*60)
    i=min(total-1,round(progress*total))
    if scene in TAKES:
        return live(grab,scene,i)
    return SCENES[scene](grab,i)
