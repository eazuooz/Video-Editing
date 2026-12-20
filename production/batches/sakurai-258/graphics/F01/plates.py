"""GR01. Native comparison, one original repeated pine drawing and a lit trail."""
from pathlib import Path
from functools import lru_cache
from math import sin, cos, pi
from random import Random
import json

from PIL import Image, ImageDraw
from early import Frame, BG, M, Y, WHITE, GRID, G, clamp

HERE=Path(__file__).parent
PLAN=json.loads((HERE/"edit-blueprint.json").read_text("utf8"))
MEDIA=json.loads((HERE/"source-review.json").read_text("utf8"))["media"]
REFERENCE_SECONDS={"10":16,"11":17,"12":17,"13":19,"14":10,"01":19,"02":20,"03":18,"04":20,"05":24,"06":15,"07":19,"08":19,"09":22}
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


def gardens(s,i,grab):
    freeze=s=="12" or i>=468
    t=4 if freeze else .1+i/60
    k=at(s,i)
    f=Frame("두 화면의 옷이 같은 색일까요?" if s=="01" else "가슴 한가운데서 뽑은 색","언리얼   ·   자체 녹화")
    for j,key in enumerate(("gardenoverview","meadowoverview")):
        x=86+898*j
        color=(Y,ICE)[j]
        f.text(x+425,211,("정원","네온 숲")[j],45,color)
        if s=="01":
            paste(f,grab(key,t),x,269,850,478)
            if i>=cue(s,2):
                ring(f,x+425,480,34,color)
        else:
            paste(f,grab(key,t),x+15,264,820,376,(550,352,1370,728))
            ring(f,x+425,389,24,color)
            if k:
                sample=MEDIA[key]["samples"]["rgbPatches"][0][2:]
                f.d.rounded_rectangle((x+85,674,x+242,753),9,fill=tuple(sample))
                f.text(x+498,710,"RGB   "+"  ".join(map(str,sample)),43)
    if s=="01":
        f.note("같은 캐릭터와 동작   ·   다른 환경" if k>=2 else "두 곳의 가슴 부분을 비교해 보세요.")
    else:
        f.note(("두 장면을 같은 시각에서 멈췄습니다.","녹화 4초   ·   중앙 16 × 16픽셀의 평균","조명과 주변 환경이 반영된 화면의 색","게임 안의 장면을 함께 비교합니다.")[k])
    return f


def study_wall(i,grab):
    k=at("02",i)
    f=Frame("벽에서 모니터까지, 틈이 보이나요?","유니티   ·   얌얌코딩 로파이 방")
    if i<480:
        paste(f,grab("lofi",37+i/60),432,174,1056,594)
        if k:
            ring(f,856,461,50)
    else:
        src=grab("lofi",42)
        # 1:1 crop. The two samples on the lit and shaded sides are 60 px apart.
        paste(f,src,95,179,1000,586,(320,145,1320,731))
        for j,(xx,yy,r,g,b) in enumerate(MEDIA["lofi"]["samples"]["rgbPatches"][:2]):
            y=365+j*221
            color=Y if not j else ICE
            ring(f,xx-225,yy+34,19,color)
            f.d.rounded_rectangle((1214,y-54,1342,y+54),10,fill=(r,g,b))
            f.text(1388,y,("빛이 닿은 벽","모니터 그림자")[j],44,color,"l")
        f.text(1482,217,"나란한 두 지점",42,M)
    f.note(("책상 뒤쪽에 주목해 보세요.","모니터 왼쪽의 좁은 띠","같은 벽에서도 색이 달라집니다.","빛과 그림자가 만드는 거리감","어느 물체가 앞에 있을까요?")[k])
    return f


def mix(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def light_path(i):
    f=Frame("초록 잎은 어떻게 보일까요?","빛의 경로   ·   개념도")
    k=at("03",i)
    for r,c in ((105,"#594730"),(81,"#ac7c47"),(59,LIGHT)):
        f.dot(338,316,c,r)
    f.line(338,182,338,230,M,8)
    f.d.polygon(((212,274),(464,274),(414,207),(262,207)),fill="#916b4c")
    f.d.polygon(((786,601),(879,515),(980,493),(1114,536),(1031,628),(905,641)),fill="#98c663")
    f.d.polygon(((786,601),(1114,536),(1031,628),(905,641)),fill="#38795c")
    f.line(739,611,1114,536,LIGHT,6)
    for n in range(3):
        f.line(878+n*60,583-12*n,912+n*60,534-8*n,LIGHT,4)
    f.d.polygon(((1356,315),(1464,241),(1556,237),(1677,315),(1556,394),(1464,389)),fill=WHITE)
    f.dot(1517,315,"#458b81",69)
    f.dot(1517,315,BG,42)
    f.dot(1497,296,WHITE,13)
    for n,(a,b,x,y,c) in enumerate(((422,388,842,513,LIGHT),(1050,486,1392,376,G))):
        end=change(i,cue("03",n+2),50)
        if end>.08:
            f.arrow(a,b,a+(x-a)*end,b+(y-b)*end,c,10)
    for x,y,msg in ((338,510,"광원"),(950,712,"잎"),(1517,510,"눈")):
        f.text(x,y,msg,48)
    f.note(("우리가 보는 것은?","등에서 잎으로","잎에서 반사된 빛 중 일부가 눈으로","빛이 달라지면 보이는 색도 달라집니다.")[k])
    return f


BASE=(68,128,86)
BARK=(123,77,49)


def pine(d,x,y,h,stage=0,row=2,exposure=1):
    """One crown silhouette at every stage. Only the surface palette varies."""
    haze=(.68,.33,0)[row] if stage>=3 else 0
    sky=(168,210,214)
    def tone(c):
        if stage:
            c=mix((19,48,57),c,exposure)
        return mix(c,sky,haze)
    shade=(22,63,61) if stage>=2 else (34,78,51)
    edge=(209,192,98) if stage>=1.5 else (139,188,135)
    def patch(points,c):
        d.polygon([(round(x+a*h),round(y+b*h)) for a,b in points],fill=tone(c))
    patch([(-.048,.004),(-.014,-.83),(.016,-.83),(.048,.004)], BARK if not stage else (81,55,42))
    if stage:
        patch([(-.048,0),(-.018,-.72),(-.014,-.21),(-.018,0)],(182,117,58))
    for k in range(5):
        z=-.97+.125*k
        w=.13+.026*k
        line=[(0,z),(-.34*w,z+.108),(-.3*w,z+.1),(-.67*w,z+.19),(-.6*w,z+.182),(-w,z+.279),(-.55*w,z+.248),(-.67*w,z+.292),(-.11*w,z+.259),(.08*w,z+.297),(.32*w,z+.265),(.74*w,z+.287),(.65*w,z+.25),(w,z+.269),(.61*w,z+.178),(.73*w,z+.195),(.26*w,z+.087)]
        patch(line,BASE if not stage else shade)
        if stage:
            patch(line[:6]+[(-.52*w,z+.215),(-.62*w,z+.236),(-.16*w,z+.197),(-.09*w,z+.239),(.33*w,z+.218),(.71*w,z+.234),(.24*w,z+.142)],BASE)
            patch(line[:6]+[(-.49*w,z+.191),(-.51*w,z+.204),(-.17*w,z+.135),(0,z+.197),(.065*w,z+.126)],edge)


@lru_cache(8)
def woods(stage):
    # Fixed view. Paths, house, 3 rows of 8 and every branch vertex stay put.
    img=Image.new("RGB",(1336,588))
    d=ImageDraw.Draw(img)
    for y in range(588):
        if y<275:
            c=mix((100,168,182),(247,226,172),y/275)
        else:
            c=mix((123,161,120),(52,98,80),(y-275)/313)
        d.line((0,y,1335,y),fill=c)
    d.ellipse((335,43,431,139),fill="#fff3c4")
    d.polygon([(0,143),(220,102),(324,173),(483,131),(667,200),(903,116),(1254,172),(1336,108),(1336,274),(0,274)],fill="#99b9b2")
    d.polygon([(0,186),(182,203),(331,166),(676,251),(886,186),(959,198),(1157,149),(1336,187),(1336,277),(0,277)],fill="#76a2a0")
    d.polygon([(675,263),(530,334),(630,390),(320,588),(997,588),(782,376),(626,328),(695,263)],fill="#d6b681")
    rng=Random(143)
    for _ in range(470):
        x,y=rng.randrange(1336),rng.randrange(290,588)
        if abs(x-676)>min(345,y-242)+34:
            d.line((x,y,x+3,y-6),fill=rng.choice(("#548962","#8daa69","#477159")),width=3)
    d.rectangle((601,207,741,276),fill="#bb7147")
    d.rectangle((680,211,741,276),fill="#94563d")
    d.rectangle((686,166,704,201),fill="#6d5145")
    d.polygon([(585,216),(633,165),(707,165),(755,216)],fill="#754b3e")
    d.polygon([(615,214),(665,167),(707,167),(755,214)],fill="#663f34")
    d.rectangle((628,229,653,276),fill="#4c423b")
    for px in (663,712):
        d.rectangle((px,228,px+14,245),fill="#ffdf8b")
    for row,(h,y,xs) in enumerate(((148,288,(70,219,344,528,804,959,1090,1268)),(264,392,(142,276,397,502,841,977,1093,1177)),(470,530,(68,197,318,426,908,1025,1142,1264)))):
        if stage>=1:
            for j,x in enumerate(xs):
                c=mix((37,75,69),(168,210,214),(.68,.33,0)[row] if stage>=3 else 0)
                # Project a crown and its trunk in the direction away from the sun.
                d.line((x,y,x+round(.24*h),y+round(.05*h)),fill=c,width=max(3,int(.016*h)))
                outline=[(.16,.035),(.26,.007),(.26,.028),(.4,.02),(.36,.05),(.52,.055),
                         (.49,.075),(.74,.137),(.47,.116),(.52,.138),(.37,.101),(.4,.127),
                         (.29,.088),(.32,.103),(.18,.068)]
                d.polygon([(x+round(dx*h),y+round(dy*h)) for dx,dy in outline],fill=c)
        for x in xs:
            # A dappled opening in the canopy, not a second tree model.
            exposure=.80+.19*sin(x/93+row*.6)
            pine(d,x,y,h,stage,row,exposure)
    if stage==4:
        light=Image.new("RGBA",img.size)
        brush=ImageDraw.Draw(light)
        for i in range(50):
            brush.polygon([(364+i,69),(413,80),(884-i*3,430),(510+i*2,430)],fill=(255,233,145,1+i))
        brush.ellipse((583,394,805,443),fill=(255,232,148,117))
        img.paste(light,(0,0),light)
    return img

def texture(i):
    f=Frame("잎과 줄기의 기본색","직접 그린 소나무")
    k=at("04",i)
    f.d.rounded_rectangle((260,188,829,762),12,fill="#cfe3d7")
    pine(f.d,551,735,542)
    if k>=1:
        for y,color,label in ((343,BASE,"잎   ·   초록"),(618,BARK,"줄기   ·   갈색")):
            f.d.rectangle((1093,y-43,1217,y+43),fill=color)
            f.text(1270,y,label,48,WHITE,"l")
        f.arrow(575,343,1047,343,Y,6)
        f.arrow(585,707,1047,618,Y,6)
    f.note(("먼저 나무 한 그루부터","두 가지 색으로 칠했습니다.","3D 표면의 색도 정합니다.","재질에 입력하는 기본색   ·   Base Color","같은 나무를 그대로 늘려 볼까요?")[k])
    return f


def budget(i):
    f=Frame("나무 한 그루에 얼마나 힘을 쓸까요?","60fps   ·   시간 예산")
    k=at("05",i)
    for n in range(24):
        if n>round(23*change(i,0,115)):
            break
        x,y=178+(n%8)*113,348+(n//8)*204
        pine(f.d,x,y,177,2 if k and n==16 else 0)
    f.text(1441,258,"8 × 3 = 24",63,Y)
    if k in (1,2):
        ring(f,178,665,103,G)
        pine(f.d,1441,688,353,2)
        f.arrow(1042,554,1279,543,G,9)
    if k>=3:
        f.text(1441,440,"1,000 ms ÷ 60",52,M)
        f.text(1441,582,"약 16.7 ms",76,G)
        f.text(1441,696,"화면 한 장 전체",37)
    f.note(("한 그루를 여덟 번씩 세 줄에 배치했습니다.","가까이 볼 때는 잎의 반짝임까지","멀리서 작은 잎이 보일까요?","한 장을 만드는 데 쓸 수 있는 시간","실제 비용은 목표 기기에서 확인합니다.")[k])
    return f


def grove(s,i):
    k=at(s,i)
    titles={"06":"오솔길을 따라 집을 찾아보세요","07":"왼쪽 위에서 햇살이 들어오면","08":"같은 초록을 따뜻하게, 차갑게","09":"먼 곳은 왜 부드럽게 보일까요?","10":"오솔길에만 한 줄기 빛을"}
    notes={
        "06":("오솔길 끝의 작은 집","집까지 걸어간다고 생각해 보세요.","똑같은 나무가 보이나요?","위치와 모양을 고정합니다."),
        "07":("왼쪽 가장자리부터 밝게","겹치는 가지 밑에는 그늘","그림자가 어느 쪽으로 뻗을까요?","그림자는 해의 반대쪽으로"),
        "08":("잎 가장자리의 연한 초록","햇볕에 노란 기운을","그늘에는 옅은 청록을","따뜻한 빛과 서늘한 그늘"),
        "09":("집 옆 나무와 앞줄을 비교하세요.","먼 줄까지 더 긴 경로","뒤로 갈수록 빛과 그늘의 차이가 줄어듭니다.","공기 원근법   ·   Aerial Perspective"),
        "10":("구름 사이로 햇빛이 들면","오솔길 위의 밝은 자리","주변 그늘을 그대로 둡니다.","처음 그렸던 숲과 비교해 볼까요?")}
    f=Frame(titles[s],"2D 시연   ·   나무 24그루")
    n=int(s)-6
    picture=woods(n)
    if n:
        # Separate branch shading from projected shadows. Compare warm edges
        # first and shaded leaves next, before adding atmospheric perspective.
        tracks={"07":((1,0,.5),(4,.5,1)),"08":((2,1,1.5),(3,1.5,2)),
                "09":((3,2,3),),"10":((2,3,4),)}
        picture=woods(n-1)
        for num,prior,target in tracks[s]:
            if i<cue(s,num):
                break
            p=change(i,cue(s,num),80)
            picture=woods(target) if p==1 else Image.blend(woods(prior),woods(target),p)
    x,y=292,171
    f.im.paste(picture,(x,y))
    if s=="06":
        if k<2:
            ring(f,x+668,y+223,101,LIGHT)
        elif k==2:
            for q in (426,908):
                ring(f,x+q,y+205,65,Y)
    if s=="07":
        if k==0:
            f.arrow(x+370,y+89,x+475,y+188,Y,8)
        elif k==1:
            ring(f,x+433,y+332,58,LIGHT)
        elif k==3:
            f.arrow(x+460,y+498,x+732,y+540,LIGHT,8)
    if s=="08":
        ring(f,x+375,y+379,33,LIGHT)
        if k>=2:
            ring(f,x+471,y+379,33,ICE)
    if s=="09":
        ring(f,x+805,y+220,47,ICE)
        ring(f,x+906,y+415,49,LIGHT)
    f.note(notes[s][k])
    return f


def compare(i):
    k=at("11",i)
    f=Frame("같은 나무, 같은 자리","2D 시연   ·   전후 비교")
    for n,x in enumerate((80,978)):
        f.text(x+431,245,("기본색","빛과 공기를 더한 뒤")[n],47,(M,G)[n])
        paste(f,woods(4*n),x,322,862,379)
        if k in (1,2):
            px,py,r=((365,346,32) if k==1 else (517,139,36))
            ring(f,x+px,322+py,r,Y)
    f.note(("양쪽 모두 24그루","앞줄에서 길로 이어지는 그림자","집 옆 나무의 밝고 어두운 부분","빛이 닿는 자리가 달라졌습니다.")[k])
    return f


def back_home(i,grab):
    f=Frame("팀이 함께 볼 한 장면","유니티   ·   얌얌코딩 로파이 방")
    k=at("13",i)
    # Crop only the empty side margins. Both points remain fixed in world view.
    t=21.5+min(i,719)/60
    paste(f,grab("lofi",t),347,173,1226,594,(222,73,1744,810))
    if k>=2:
        ring(f,911,384,74,ICE)
        ring(f,1128,517,74,Y)
    f.note(("그림과 조명을 한 화면에서","소파에서 책상까지","파란 창문과 따뜻한 책상","플레이어가 가는 길을 함께 살펴봅니다.")[k])
    return f


def recap(i):
    f=Frame("빛을 그리는 법","오늘의 정리")
    for j,(x,rect,label) in enumerate(((122,(188,0,571,383),"빛이 오는 방향"),(711,(369,207,750,588),"그늘이 지는 자리"),(1302,(516,48,899,431),"멀리 있는 색"))):
        paste(f,woods(4),x,225,496,496,rect)
        f.text(x+248,790,label,47,Y if not j else WHITE)
    if i>=cue("14",2):
        f.d.rectangle((72,162,1846,865),fill=BG)
        f.im.paste(woods(4),(292,173))
        f.note("마지막 확인은 플레이어의 눈높이에서")
    return f


def render(scene,u,grab):
    length=round(REFERENCE_SECONDS[scene]*60)
    assert length>=PLAN["minActionFrames"][scene]
    i=round(length*u)
    if scene in ("01","12"):
        return gardens(scene,i,grab).im
    if scene=="02":
        return study_wall(i,grab).im
    if scene=="13":
        return back_home(i,grab).im
    if "06"<=scene<="10":
        return grove(scene,i).im
    return {"03":light_path,"04":texture,"05":budget,"11":compare,"14":recap}[scene](i).im
