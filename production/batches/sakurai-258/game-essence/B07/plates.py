"""GE07. Use real game frames at their own timestamps, with annotations only on holds."""
from PIL import Image
from early import Frame, WHITE, G, GRID, M, Y, R

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1,13)),
                             (20,24,24,22,21,23,24,24,21,23,22,10)))
CUE_FRAMES = {}
CREDIT = {"flight":"Superflight  ·  Morkala", "ridge":"라이더스 리퍼블릭  ·  NCR Gameplay",
          "coast":"소닉  ·  PlayablePassion / LongplayArchive"}
# Start and duration in 60Hz output ticks. The wingsuit clips have no audio track.
TAKES = {"01":("flight",1830,600), "06":("ridge",44040,720), "07":("ridge",47520,780),
         "08":("coast",660,750), "11":("coast",1500,540)}
TITLES={"01":"넓은 하늘을 놔두고 왜 저 틈으로?", "06":"산봉우리와 가까운 비탈",
        "07":"일반 윙수트로 사면 가까이", "08":"어디서 떠오를 수 있을까?",
        "11":"바닷가에 경주 코스를 만든다면"}


def cue(scene,n,ratio):
    marks=CUE_FRAMES.get(scene,())
    return marks[n-1] if n<=len(marks) else round(60*REFERENCE_SECONDS[scene]*ratio)


def audio_windows(scene):
    if scene not in ("08","11"):
        return ()
    key,start,count=TAKES[scene]
    return ((key,0.,count/(60*REFERENCE_SECONDS[scene]),start/60,(start+count)/60),)


def footage(grab,key,t,title,tag="1배속"):
    f=Frame(title,CREDIT[key]+"  ·  "+tag)
    full=grab(key,t)
    f.im.paste(full.resize((1248,702),Image.Resampling.BILINEAR),(336,167))
    return f


def pair(f,left,right,labels):
    for j,(src,label) in enumerate(zip((left,right),labels)):
        x=87+j*920
        f.pic(x,190,824,464,src,(0,0,1920,1080))
        f.text(x+412,719,label,48,(G,Y)[j])


def passage(grab,detail=False):
    title="머리 위와 아래에 남은 공간" if detail else "어느 쪽으로 갈까요?"
    f=footage(grab,"flight",37,title,"정지")
    if detail:
        # A viewer aid, not hitboxes, flight telemetry or a measured world-space gap.
        f.text(181,344,"머리 위",45,Y)
        f.text(181,688,"아래쪽",45,G)
        f.arrow(282,344,906,433,Y)
        f.arrow(282,688,900,625,G)
        f.dot(948,538,WHITE,71,True)
    else:
        f.text(173,401,"탁 트인",44,G)
        f.text(173,482,"왼쪽",54,G)
        f.arrow(255,453,529,458,G)
        f.text(1748,402,"바위",44,Y)
        f.text(1748,483,"사이",54,Y)
        f.arrow(1640,465,1055,537,Y)
        f.dot(948,538,Y,74,True)
    return f.im


def stage(grab,i):
    if i<180:
        return footage(grab,"flight",47,"가까운 곳에 아무것도 없다면?","정지").im
    if i<660:
        return footage(grab,"flight",18+(i-180)/60,"벽이 시야에 들어옵니다").im
    f=Frame("거리를 가늠할 기준",CREDIT["flight"]+"  ·  다른 두 시점")
    pair(f,grab("flight",47),grab("flight",23),("주변에 여유가 있다","얼마나 가까울까?"))
    if i>=cue("02",7,.74):
        f.text(960,829,"바위 가까이 스치면 점수가 쌓입니다",45,WHITE)
    return f.im


def close_pass(grab,i):
    if i<540:
        return footage(grab,"flight",35.5+(i%180)/60,
                       ("날아가는 사람을 따라가세요","머리 위를 보세요","아래쪽 모서리를 보세요")[i//180],
                       f"1배속  {i//180+1}/3").im
    if i<768:
        return footage(grab,"flight",36+(i-540)//2/60,"가장 좁아지는 순간","절반 속도").im
    return passage(grab,True)


def bridge(grab,i):
    f=Frame("바다 위에 다리를 놓아 봅시다", "가상 비행 코스  ·  옆에서 본 모습")
    f.pic(89,223,568,420,grab("flight",37),(376,119,1556,992))
    f.text(373,734,"바위 사이의 틈",47,Y)
    f.arrow(681,485,779,485,M)
    # The horizontal plane of the water and the underside of a bridge bound the corridor.
    f.d.rectangle((831,705,1834,774),fill="#174b50")
    f.line(831,705,1834,705,G,7)
    f.text(1332,829,"수면",39,G)
    f.d.rectangle((1174,388,1486,458),fill=GRID,outline=M,width=5)
    f.text(1330,422,"다리 단면",40,WHITE)
    if i>=cue("04",3,.24):
        f.arrow(874,264,1791,264,M,7)
        f.text(1328,204,"위로 지나가기",41,M)
    if i>=cue("04",4,.43):
        f.arrow(873,579,1792,579,Y,10)
        f.text(1548,640,"아래로 통과",43,Y)
    if i>=cue("04",5,.55):
        f.line(1174,460,1486,460,R,8)
        f.arrow(1280,551,1280,477,R)
    if i>=cue("04",6,.71):
        f.arrow(1280,605,1280,694,G)
    return f.im


def space(grab,i):
    f=Frame("지면이 없는 곳에서 거리 만들기","우주 정거장  ·  위에서 본 경로")
    for n in range(2):
        x=85+919*n
        f.d.rectangle((x,190,x+828,638),outline=GRID,width=4)
        if n and i<cue("05",4,.42):
            f.pic(x+2,193,824,442,grab("flight",47),(0,0,1920,1030))
            f.text(x+414,722,"주변의 빈 공간",46,M)
            continue
        for k in range(32):
            f.dot(x+19+(337*k)%774,219+(k*71)%388,M,2)
        f.dot(x+722,415,R,36,True)
        f.dot(x+722,415,R,10)
        f.arrow(x+227,415,x+666,415,G if n else M,6)
        # Top view of a craft, with wing tips above and below the expected track.
        f.d.polygon([(x+115,397),(x+99,345),(x+130,345),(x+173,399),
                     (x+223,415),(x+173,431),(x+130,485),(x+99,485),(x+115,433)],
                    fill=Y)
        if n:
            for ya,yb in ((195,319),(510,632)):
                f.d.rectangle((x+382,ya,x+489,yb),fill=GRID,outline=G,width=6)
        f.text(x+414,722,"날개가 통과할 폭은?" if n else "멀리 있는 적",46,G if n else WHITE)
    if i>=cue("05",7,.78):
        f.text(960,827,"가까운 기둥 두 개가 통과할 틈을 만듭니다",43,Y)
    return f.im


def slope(grab,i):
    f=Frame("가까운 비탈과 먼 봉우리",CREDIT["ridge"]+"  ·  로켓 윙수트")
    pair(f,grab("ridge",736),grab("ridge",740),("가까운 비탈","먼 산봉우리"))
    f.arrow(758,268,720,432,Y,8)
    f.arrow(1601,277,1480,479,G,8)
    if i>=cue("06",6,.65):
        f.text(960,825,"운동 시차   ·   Motion Parallax",52,Y)
    return f.im


def speed(grab,i):
    f=Frame("숫자는 어느 쪽이 클까요?",CREDIT["ridge"]+"  ·  서로 다른 장비와 시점")
    for j,(t,label,v) in enumerate(((740,"로켓 윙수트",218),(804,"윙수트",166))):
        x=89+j*920
        src=grab("ridge",t)
        f.pic(x,183,821,462,src,(0,0,1920,1080))
        f.pic(x+520,670,272,183,src,(1654,828,1850,960))
        f.text(x+249,701,label,43,M)
        f.text(x+249,809,f"{v} km/h",58,(G,Y)[j])
    return f.im


def launch(grab,i):
    f=Frame("발판을 지나 바다 위로",CREDIT["coast"])
    pair(f,grab("coast",15),grab("coast",22),("별이 그려진 장치","다음에 닿을 부두"))
    f.text(960,818,"어디서 떠오르고, 어디로 내려올까?",47,WHITE)
    return f.im


def compare(grab,scene,i):
    if scene=="09":
        n=min(2,i//150)
        stamp=60+i%150 if i<450 else 161
        title=("누가 먼저 내려올까?","두 사람의 발을 보세요","출발선에서 얼마나 갔을까?")[n]
        tag=f"1배속  {n+1}/3" if i<450 else "착지  ·  정지"
    else:
        stamp=min(161,90+i//3)
        title="같은 낙하, 두 배의 가로 속도"
        tag="1/3배속" if stamp<161 else "착지  ·  정지"
    f=Frame(title,"Unity  ·  자체 점프 시연  ·  "+tag)
    src=grab("arc",stamp/60)
    target=scene=="10" and i>=cue("10",4,.36)
    for j,(a,speed,distance,c) in enumerate(((100,"1.3","1.56",G),(1014,"2.6","3.12",Y))):
        x=87+920*j
        f.pic(x,241,822,476,src,(a,275,a+822,751))
        f.text(x+411,201,"가로 속도  "+speed+" m/s",41,c)
        # Feet at source x=392,1306; landing trail ends 162/324 source pixels later.
        # One common scale, no horizontal stretch to make the difference look larger.
        base=x+292
        f.line(base,723,base,781,M,5)
        if target:
            for y in range(294,753,31):
                f.line(base+243,y,base+243,y+15,R,6)
            f.text(base+243,266,"목표",39,R)
        if (scene=="09" and i>=450) or (scene=="10" and stamp==161):
            f.arrow(base,761,base+162*(j+1),761,c,8)
            f.text(x+412,839,distance+" m 이동",48,c)
    return f.im


def course(grab,i):
    f=Frame("어떤 탈것으로 달릴까요?", "가상 해안 경주  ·  코스 제안")
    f.pic(90,222,658,462,grab("coast",15),(225,54,1690,1080))
    f.text(419,789,"어디서 떠오를까?",49,Y)
    x=828
    f.d.rectangle((x,528,1830,728),fill=GRID)
    f.line(x,528,1830,528,M,7)
    f.line(988,528,1144,449,Y,11)
    f.text(1492,258,"날개를 펴는 쪽",49,Y)
    f.arrow(1145,448,1741,319,Y,9)
    if i>=cue("11",3,.27):
        f.arrow(880,614,1765,614,G,8)
        f.text(1365,682,"지면에서 속도를 유지하는 쪽",42,G)
    return f.im


def closing(grab,i):
    f=Frame("비행에 꼭 필요한 세 순간", "오늘의 정리")
    samples=(("coast",15,(372,116,1470,931),"어디서 떠오를까?"),
             ("flight",37,(453,127,1470,882),"무엇을 스칠까?"),
             ("arc",161/60,(1092,245,1762,742),"어디로 내려올까?"))
    for j,(key,t,crop,title) in enumerate(samples):
        if i<cue("12",j+1,.22*j):
            continue
        x=86+605*j
        f.pic(x,261,539,400,grab(key,t),crop)
        f.text(x+270,752,title,46,(G,Y,WHITE)[j])
        if j:
            f.arrow(x-58,457,x-8,457,M,5)
    return f.im


ENDS={"01":lambda grab,i:passage(grab),"06":slope,"07":speed,"08":launch,"11":course}
SCENES={"02":stage,"03":close_pass,"04":bridge,"05":space,"12":closing}


def render(scene,progress,grab):
    total=round(REFERENCE_SECONDS[scene]*60)
    i=min(total-1,round(progress*total))
    if scene in TAKES:
        key,start,count=TAKES[scene]
        if i<count:
            return footage(grab,key,(start+i)/60,TITLES[scene]).im
        return ENDS[scene](grab,i)
    if scene in ("09","10"):
        return compare(grab,scene,i)
    return SCENES[scene](grab,i)
