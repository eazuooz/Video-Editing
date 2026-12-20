"""GR04. Fixed locomotive silhouette, source-verified scale and specular studies."""
from pathlib import Path
from functools import lru_cache
from math import sin, cos, pi
from random import Random
import json

from PIL import Image, ImageDraw, ImageFilter
from early import Frame, BG, M, Y, WHITE, GRID, G, clamp

HERE=Path(__file__).parent
PLAN=json.loads((HERE/"edit-blueprint.json").read_text("utf8"))
MEDIA=json.loads((HERE/"source-review.json").read_text("utf8"))["media"]
REFERENCE_SECONDS={"10":20,"11":20,"12":18,"13":18,"14":10,"01":17,"02":21,"03":21,"04":19,"05":17,"06":18,"07":17,"08":22,"09":22}
CUE_FRAMES={}
LIGHT="#ffe8a3"
ICE="#91dcf6"


def audio_windows(scene):
    return []


def cue(s,n):
    starts=CUE_FRAMES.get(s)
    if starts:
        return starts[n-1]
    return round((n-1)*REFERENCE_SECONDS[s]*60/len(CUES[s]))


CUES={b["id"]:b["cues"] for b in json.loads((HERE/"subtitle-pairs.json").read_text("utf8"))["scenes"]}


def at(s,i):
    return sum(i>=cue(s,n) for n in range(2,len(CUES[s])+1))


def change(i,start,duration=75):
    p=clamp((i-start)/duration)
    return p*p*(3-2*p)


def paste(f,src,x,y,w,h,rect=None):
    if rect:
        src=src.crop(rect)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,c,r,True)



DARK="#232c34"
STEEL="#49535b"
GLASS="#1a3b46"
RED="#f43728"
IRON="#a64432"
CREDIT="포르자 호라이즌 5   ·   C Δ I O"


@lru_cache(8)
def engine(mode):
    """An original side elevation. All changes are confined to the painted surfaces."""
    im=Image.new("RGBA",(860,390))
    d=ImageDraw.Draw(im)
    red=RED if mode==0 else IRON
    lower="#b51e1f" if not mode else "#70352a"
    stripe="#ffd076" if not mode else "#cfb780"
    steel="#88949e"
    # Axles, suspension, and coupling gear are fixed across all views.
    d.rectangle((10,252,850,282),fill=DARK)
    d.rectangle((32,211,828,275),fill="#354149")
    d.rectangle((64,275,801,317),fill="#161e25")
    for x in (116,202,289,572,659,745):
        for r,c in ((48,"#1c252b"),(43,steel),(36,DARK),(25,STEEL),(13,"#a0a1a0"),(6,DARK)):
            d.ellipse((x-r,325-r,x+r,325+r),fill=c)
    for x in (90,546):
        d.rounded_rectangle((x,283,x+224,310),7,fill="#63717a")
        for j in (18,72,132,205):
            d.ellipse((x+j-6,290,x+j+6,302),fill=DARK)
    # Carbody, a front cab with raked windscreen, and a long hood.
    d.rounded_rectangle((37,112,815,263),18,fill=lower)
    d.rounded_rectangle((38,113,814,231),16,fill=red)
    d.polygon([(54,148),(84,34),(294,34),(303,149)],fill=red)
    d.rounded_rectangle((72,24,309,50),13,fill=DARK)
    d.rounded_rectangle((76,24,306,35),7,fill=steel)
    for x in (528,658):
        d.rectangle((x,89,x+42,114),fill=STEEL)
        d.rectangle((x-6,83,x+48,94),fill=DARK)
    d.rounded_rectangle((354,100,746,122),6,fill=DARK)
    for window in [[(81,124),(97,60),(157,60),(157,124)],[(175,124),(175,60),(267,60),(267,124)]]:
        d.polygon(window,fill=GLASS,outline=DARK,width=5)
    d.polygon([(83,117),(98,63),(129,63)],fill="#7fa8ae")
    d.polygon([(180,117),(180,66),(230,66)],fill="#7fa8ae")
    d.line((168,48,168,260),fill=lower,width=4)
    d.line((281,55,281,255),fill=lower,width=4)
    d.line((44,216,809,216),fill=stripe,width=13)
    d.line((46,233,809,233),fill=stripe,width=4)
    d.rectangle((182,144,212,152),fill=steel)
    d.rectangle((35,263,818,272),fill=DARK)
    # Five removable access panels. Tint and deposits vary only on the last pass.
    tones=("#76828b","#747d84","#877c70","#767d7d","#78848e")
    for n,x in enumerate(range(320,770,90)):
        d.rounded_rectangle((x,134,x+82,194),5,fill=tones[n] if mode>=3 else steel,outline=lower,width=3)
        for j in range(3):
            d.line((x+15,152+10*j,x+66,152+10*j),fill=DARK,width=5)
        if mode>=3:
            for xx in (x+8,x+74):
                for yy in (143,185):
                    d.ellipse((xx-2,yy-2,xx+2,yy+2),fill="#d2c5aa")
            for m in range(1+n%3):
                xx=x+9+28*m
                d.line((xx,193,xx+1,208+8*((n+m)%2)),fill="#622f20",width=2)
    d.rounded_rectangle((40,158,85,186),6,fill=DARK)
    d.rounded_rectangle((45,161,68,182),4,fill=LIGHT)
    d.ellipse((778,155,797,176),fill="#ffbb80")
    for x in (47,780):
        for y in range(280,317,13):
            d.line((x,y,x+25,y),fill=steel,width=5)
    d.rectangle((349,277,499,331),fill=STEEL)
    for x in range(362,498,18):
        d.line((x,285,x,322),fill=DARK,width=4)
    if mode<2:
        sheen=Image.new("RGBA",im.size)
        dd=ImageDraw.Draw(sheen)
        dd.polygon([(42,181),(286,155),(801,132),(806,162),(327,184),(45,213)],fill=(255,240,202,148))
        dd.polygon([(93,117),(117,65),(267,65),(267,79)],fill=(255,248,206,104))
        im=Image.alpha_composite(im,sheen)
    else:
        d.line((177,115,220,67),fill="#d4eded",width=6)
        d.line((182,145,210,145),fill=LIGHT,width=4)
        d.line((183,150,202,150),fill="#53606a",width=3)
        d.line((41,212,158,212),fill=LIGHT,width=3)
        if mode>=3:
            rng=Random(104)
            for _ in range(1000):
                x=rng.randint(56,789)
                y=rng.triangular(205,262,260)
                r=rng.choice((1,1,1,2,3))
                d.ellipse((x-r,y-r,x+r,y+r),fill=rng.choice(("#966339","#845242","#a27952","#684336")))
    return im


def train(f,x,y,w,mode):
    h=round(w*390/860)
    f.d.rectangle((x,y,x+w,y+h),fill="#bfcac5")
    f.line(x,y+h-11,x+w,y+h-11,DARK,9)
    im=engine(mode).resize((w,h),Image.Resampling.LANCZOS)
    f.im.paste(im,(x,y),im)


def twins(s,i):
    k=at(s,i)
    f=Frame({"01":"두 대 중 어느 쪽이 더 커 보일까요?","07":"선명한 빨강과 차분한 빨강","13":"처음 본 두 기관차를 다시 보면"}[s],"직접 그린 기관차")
    modes=(0,3) if s=="01" else (0,1) if s=="07" else (0,(3,2,3,3)[k])
    for j,x in enumerate((80,981)):
        if s=="07":
            label=("쨍한 빨강","차분한 빨강")[j]
        elif s=="13":
            label=("완구 가게","오래된 역")[j]
        else:
            label=("왼쪽","오른쪽")[j]
        f.text(x+427,221,label,49,(Y,G)[j])
        train(f,x,307,854,modes[j])
        if s=="01" and k>=2 or s=="13" and k==0:
            for xx in (x+10,x+844):
                f.line(xx,707,xx,762,G,6)
            f.line(x+10,734,x+844,734,G,5)
        if s=="13" and k==2:
            ring(f,x+623,556,56,G)
    notes={"01":("두 기관차의 크기를 가늠해 보세요.","선반에 올려놓을 수 있을 것 같은 쪽은?","두 도면의 길이를 맞췄습니다.","차이는 표면에서 시작합니다."),
           "07":("다른 조건을 고정하고 색부터 고릅니다.","채도   ·   색이 얼마나 선명한가","선반 위라면?","오래된 역이라면?"),
           "13":("지붕과 바퀴, 전장을 맞췄습니다.","도색과 반사","자국이 차체에서 차지하는 크기","원하는 분위기가 기준입니다.")}
    f.note(notes[s][k])
    return f


def sight(i):
    k=at("02",i)
    f=Frame("실물과 모형이 똑같이 보이는 거리","가상의 크기   ·   위에서 본 배치")
    x,y=246,476
    for z in (226,726):
        f.line(x,y,1496,z,Y,6)
    f.dot(x,y,G,17)
    f.text(236,600,"카메라",44,G)
    f.line(1496,226,1496,726,WHITE,28)
    f.text(1659,472,"길이 10 m",42)
    f.text(1008,251,"거리 25 m",42,Y)
    if k>=1:
        f.line(371,451,371,501,G,16)
        f.line(377,443,519,294,G,4)
        f.text(539,255,"길이 1 m",43,G)
        f.text(594,660,"거리 2.5 m",42,G)
    if k>=2:
        f.text(1070,475,"1 ÷ 2.5 = 10 ÷ 25",55)
    f.note(("같은 방향에 물체를 세워 봅니다.","길이와 거리를 함께 10분의 1로","양 끝이 카메라에서 같은 방향에 걸립니다.","화면에서 보이는 크기는 같습니다.")[k])
    return f


@lru_cache(1)
def miniature():
    # A painted focus band for this example. Neither game shot is blurred.
    yard=Image.new("RGB",(1320,568),"#667869")
    d=ImageDraw.Draw(yard)
    for y in (-39,160,359):
        for x in range(12,1320,43):
            d.rectangle((x,y+125,x+25,y+186),fill="#715b49")
        for dy in (136,174):
            d.line((0,y+dy,1320,y+dy),fill="#d9ceba",width=8)
        loc=engine(2).resize((366,166),Image.Resampling.LANCZOS)
        for j in range(3):
            pos=(j*421+100+(y//80)*13,y+12)
            yard.paste(loc,pos,loc)
    out=yard.filter(ImageFilter.GaussianBlur(10))
    out.paste(yard.crop((0,164,1320,355)),(0,164))
    return out


def road(s,i,grab):
    k=at(s,i)
    if s=="03" and i>=max(696,cue("03",4)):
        f=Frame("초점이 맞는 범위를 줄이면","직접 그린 미니어처 효과")
        f.im.paste(miniature(),(300,174))
        f.note("가운데 선로만 선명하게 남겼습니다.")
    elif s=="04" and k>=2:
        f=Frame("같은 얼룩이 자꾸 보인다면?","직접 그린 돌바닥")
        floor(f,164,353,16,2,k==3)
        f.text(956,612,"두 칸마다 돌아오는 붉은 자국",50,Y)
        f.note("눈에 띄는 모양이 일정한 간격으로 되풀이됩니다.")
    else:
        f=Frame("사람과 바닥을 함께 보세요" if s=="03" else "돌 하나마다 다른 자국","언리얼   ·   자체 녹화")
        t=.1+min(i,695)/60 if s=="03" else 10.7
        src=grab("overview",t)
        if s=="03":
            paste(f,src,426,168,1068,601)
            if k==1:
                ring(f,871,643,77)
                ring(f,892,278,52,G)
            f.note(("골목과 사람을 함께 봅니다.","발밑의 돌과 길 끝의 창문","장면 전체의 빛과 거리감","초점을 좁힌 그림으로 바꿔 봅시다.","한 줄만 또렷하게")[k])
        else:
            paste(f,src,104,214,945,532)
            ring(f,468,642,84,G)
            paste(f,src,1105,306,683,335,(400,731,1083,1066))
            f.text(1441,230,"바닥 확대",45,G)
            f.note("돌의 경계와 어두운 자국을 찾아보세요.")
    return f


def floor(f,x,y,count,period,marks):
    for j in range(count):
        r=Random(37+j%period)
        px=x+100*j
        grey=r.randrange(117,154)
        f.d.rounded_rectangle((px,y,px+97,y+114),12,fill=(grey+24,grey+14,grey-3))
        for _ in range(19):
            u,v=r.randrange(6,87),r.randrange(6,108)
            f.d.ellipse((px+u,y+v,px+u+5,y+v+3),fill=r.choice(("#c7bdab","#8b8076")))
        if j%period==0:
            f.d.polygon([(px+19,y+45),(px+33,y+22),(px+70,y+37),(px+60,y+58),(px+76,y+84),(px+30,y+78)],fill="#964132")
            if marks:
                f.dot(px+47,y+141,Y,9)


def patterns(i):
    k=at("05",i)
    f=Frame("돌 크기는 그대로, 반복 간격은 길게","16칸을 비교한 그림")
    for n,period in enumerate((2,8)):
        if n==1 and k==0:
            continue
        y=296+n*282
        floor(f,164,y,16,period,k>=2)
        f.text(170,y-78,f"{period}칸짜리 무늬",47,M,"l")
        if k>=2:
            f.text(1760,y-78,f"자국 {16//period}개",51,G,"r")
    f.note(("돌의 개수는 양쪽 모두 16개입니다.","같은 자국이 더 멀리 떨어집니다.","표시한 얼룩만 세어 보세요.","가까이서 만든 무늬를 멀리서 확인합니다.")[k])
    return f

def field(i,grab):
    k=at("06",i)
    f=Frame("달리는 동안 눈에 남는 색",CREDIT)
    t=37.5+i/60 if i<510 else 43
    paste(f,grab("rally",t),432,171,1056,594)
    if i>=510:
        for x,y,color in ((408,699,G),(504,783,Y)):
            ring(f,432+x*.55,171+y*.55,29,color)
        f.text(245,459,"짙은 풀",45,G)
        f.text(245,555,"갈색 흙",45,Y)
    f.note(("풀밭을 가로지릅니다.","차가 뜰 때 왼쪽을 보세요.","풀과 흙이 만나는 자리","멀리서도 보이는 색의 덩어리")[k])
    return f


def glint(i,grab):
    f=Frame("빨간 차의 뒤쪽을 보세요",CREDIT)
    k=at("08",i)
    if i<630:
        paste(f,grab("rally",70+i/60),432,171,1056,594)
    else:
        for j,(t,x,y,*_) in enumerate(MEDIA["rally"]["samples"][-2:]):
            left=84+902*j
            f.text(left+422,238,("먼저   ·   오른쪽","잠시 뒤   ·   왼쪽")[j],48,(Y,G)[j])
            paste(f,grab("rally",t),left,322,844,396,(507,485,1351,881))
            ring(f,left+x-507,322+y-485,47,(Y,G)[j])
    f.note(("실제 크기를 표현한 차도 반짝입니다.","코너를 돌 때 햇빛이 들어옵니다.","반사된 빛의 위치가 달라집니다.","정반사 하이라이트   ·   Specular Highlight","어디가, 얼마나 반짝이는지 확인합니다.")[k])
    return f


def polish(i):
    k=at("09",i)
    if k<3:
        f=Frame("차체에서 빛을 남길 곳은?","광택의 범위   ·   도식")
        for j,x in enumerate((80,981)):
            f.text(x+427,226,("넓은 흰 띠","창문과 손잡이")[j],45,(M,G)[j])
            train(f,x,322,854,1+j)
            if k and j:
                ring(f,x+208,433,65,G)
        f.note(("같은 기차의 도색은 유지합니다.","반짝임을 남긴 두 곳","같은 차체 안에서도 표면의 느낌이 달라집니다.")[k])
        return f
    f=Frame("거칠기와 빛이 퍼지는 방향","빛의 방향을 단순화한 그림")
    for j,x in enumerate((541,1375)):
        f.text(x,242,("매끈한 면","거친 면")[j],49,G if j else M)
        f.line(x-299,638,x+300,638,STEEL,26)
        for n in (-1,0,1):
            p=x+70*n
            f.arrow(p-175,355,p,623,ICE,7)
            f.arrow(p,623,p+175+100*n*j,355,Y,7)
        if j:
            for a in range(-270,270,45):
                f.line(x+a,638,x+a+22,623,WHITE,5)
                f.line(x+a+22,623,x+a+45,638,WHITE,5)
        f.text(x,719,("같은 방향으로 반사","여러 방향으로 반사")[j],38)
    f.note("파랑은 들어오는 빛, 노랑은 반사된 빛입니다.")
    return f


def panel(i,grab):
    f=Frame("금속판이 바라보는 방향","언리얼   ·   법선 시연")
    k=at("10",i)
    if i<708:
        paste(f,grab("normal",.1+i/60),429,166,1062,597)
        if k>=1:
            f.text(546,333,"법선",41,G)
            f.arrow(577,378,695,462,G,6)
    else:
        for n,(x,t) in enumerate(((122,1),(989,5.2))):
            paste(f,grab("normal",t),x,287,810,432,(268,295,1078,727))
            f.text(x+405,220,("처음 위치","광원 이동 후")[n],44,G if n else M)
            ring(f,x+414,582,41,Y)
    f.note(("홈이 없는 판부터 봅니다.","화살표가 가리키는 쪽입니다.","법선   ·   면에 수직인 방향","법선과 빛의 방향을 함께 봅니다.")[k])
    return f


@lru_cache(16)
def ridges(cycles,tilted,theta):
    # A normal rotates across each period. Use only a simple diffuse term
    # to make the change in the shading direction visible on a flat sheet.
    im=Image.new("RGB",(743,195))
    d=ImageDraw.Draw(im)
    for x in range(743):
        angle=.65*sin(2*pi*x*cycles/743) if tilted else 0
        value=max(0,cos(theta-angle))
        d.line((x,0,x,194),fill=(int(38+149*value),int(47+157*value),int(51+161*value)))
    return im


def normals(i):
    f=Frame("평평한 면에서도 홈이 보입니다.","노멀 맵   ·   원리 그림")
    k=at("11",i)
    theta=round(.68*cos(pi*change(i,cue("11",4),140)),2)
    for j,x in enumerate((141,1036)):
        count=(4,16)[j] if k==4 else 3
        active=j==1 or k==4
        label=("큼직한 홈 4개","촘촘한 홈 16개")[j] if k==4 else ("방향이 일정할 때","방향이 바뀔 때")[j]
        f.text(x+371,220,label,47,G if j else M)
        if k==4:
            f.d.rounded_rectangle((x+272,295,x+458,420),7,fill=GLASS,outline=M,width=7)
            f.line(x+278,410,x+335,302,ICE,8)
        else:
            for a in range(15):
                pos=(a+.5)/15
                angle=.65*sin(2*pi*pos*count) if active else 0
                offset=round(41*sin(angle))
                xx=x+round(743*pos)
                f.arrow(xx,443,xx+offset,443-round(69*cos(angle)),G if active else M,5)
            f.dot(x+371+round(theta*383),310,LIGHT,25)
        f.im.paste(ridges(count,active,theta),(x,471))
        f.line(x,674,x+742,674,Y,5)
    f.note(("빛을 계산할 때 쓰는 방향을 바꿉니다.","왼쪽 또는 오른쪽으로 기울인 방향","노멀 맵   ·   위치에 따라 달라지는 방향 정보","평평한 외곽선은 그대로입니다.","같은 폭의 창문을 기준으로 비교해 보세요.")[k])
    return f


def wear(i):
    k=at("12",i)
    f=Frame("어디에 흔적이 남을까요?","직접 그린 기관차   ·   표면 비교")
    for j,x in enumerate((80,981)):
        f.text(x+427,225,("정비 직후","오래 운행한 뒤")[j],46,G if j else M)
        train(f,x,311,854,2+j)
        if k in (1,2,3):
            a,b,r=((664,258,48),(503,193,47),(381,161,61))[k-1]
            ring(f,x+a,311+b,r,G if j else Y)
    f.note(("운행한 장소부터 떠올립니다.","흙먼지가 튄 차체 아래","빗물이 흐른 자리","회색 속에 섞인 파란빛과 갈색","사용 흔적도 크기의 단서입니다.")[k])
    return f


def summary(i):
    f=Frame("크기와 거리의 감각","오늘의 정리")
    for x,caption,region,idx in ((124,"반복 무늬",(306,115,607,261),3),(708,"광택의 범위",(44,35,345,181),2),(1292,"남은 흔적",(461,204,762,350),3)):
        f.d.rectangle((x,291,x+501,534),fill="#bfcac5")
        patch=engine(idx).crop(region).resize((501,243),Image.Resampling.LANCZOS)
        f.im.paste(patch,(x,291),patch)
        f.text(x+250,641,caption,48,Y)
    f.note("마지막에는 플레이할 거리에서 확인합니다." if i>=cue("14",2) else "큰 물체가 작게 보인다면?")
    return f


def render(scene,u,grab):
    n=round(REFERENCE_SECONDS[scene]*60)
    assert n>=PLAN["minActionFrames"][scene]
    i=round(u*n)
    if scene in ("01","07","13"):
        return twins(scene,i).im
    if scene in ("03","04"):
        return road(scene,i,grab).im
    if scene in ("06","08","10"):
        return {"06":field,"08":glint,"10":panel}[scene](i,grab).im
    return {"02":sight,"05":patterns,"09":polish,"11":normals,"12":wear,"14":summary}[scene](i).im
