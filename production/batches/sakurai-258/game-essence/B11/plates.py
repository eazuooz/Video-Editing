"""GE11 · Clip timings use the native clock. Block drawings are simplified rule diagrams."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{j:02}":s for j,s in enumerate((17,22,21,22,18,22,20,24,21,24,17,10),1)}
CUE_FRAMES={}
CREDIT="뿌요뿌요 피버   ©SEGA    ·    LongplayArchive / KAGE-008"
BLUE="#96cafe"
SOLUTION=["ABDDDHEJJJ","ABDGDHEEEJ","ABGGHHHKEJ","ABBGGLKKKF","ACIIILLKFF","CCCCIILLFF"]
PALETTE=dict(zip("ABCDEFGHIJKL",(G,R,BLUE,Y,"#c49aff","#f4ba91","#81a8e5","#c3e896","#749994","#ed91ce","#f7ea9b","#99d7f7")))


def audio_windows(scene):
    return []


def cue(s,k,u):
    seq=CUE_FRAMES.get(s,())
    return seq[k-1] if len(seq)>=k else round(REFERENCE_SECONDS[s]*60*u)


def step(s,i,*marks):
    return sum(i>=cue(s,k,v) for k,v in enumerate(marks,2))


def pic(f,img,x,y,w,h,box=None):
    a=img.crop(box) if box else img
    f.im.paste(a.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def cell(f,x,y,c,size=52,h=None):
    h=h or size
    f.d.rectangle((round(x)+2,round(y)+2,round(x+size)-2,round(y+h)-2),fill=c)


def puyo(i,grab):
    if i<420:
        f=Frame("","")
        pic(f,grab("puyo",59+i/60),0,0,1197,798)
        f.d.rectangle((1197,0,1920,820),fill=BG)
        f.text(1550,162,"어느 쪽을 맡을까요?",53,Y)
        f.text(1550,304,"뿌요뿌요 피버   ·   1배속",38,M)
        f.text(1550,500,"다음 조각이",50,WHITE)
        f.text(1550,595,"내려올 자리",50,G)
    else:
        f=Frame("빈자리가 많이 남은 쪽은?","뿌요뿌요 피버   ·   정지 비교")
        img=grab("puyo",61)
        for j,(x,c,label) in enumerate(((212,G,"왼쪽 판"),(1152,R,"오른쪽 판"))):
            left=88+916*j
            pic(f,img,x,182,372,630,(left,161,left+525,1050))
            f.text(x+512,312,label,47,c)
            f.line(x+434,386,x+434,584 if j==0 else 428,c,10)
            f.text(x+524,654,"넓은 여유" if not j else "좁은 틈",40,WHITE)
    f.text(960,850,CREDIT,33,M)
    return f


def pop(i,grab):
    t=min(58.25,53.8+i/60)
    label="1배속" if i<270 else "정지 비교"
    f=Frame("초록색이 사라진 뒤 다시 놓을 자리","뿌요뿌요 피버    ·    "+label)
    if i<270:
        im=grab("puyo",t)
        pic(f,im,173,180,378,642,(86,158,612,1052))
        f.d.rectangle((200,655,547,819),outline=Y,width=5)
        pic(f,im,758,279,925,430,(125,815,612,1041))
        f.text(1220,218,"왼쪽 판 아래쪽 확대",43,M)
        f.text(1220,772,"같은 색 네 개 이상 연결",46,G)
    else:
        for j,(time,lab,c) in enumerate(((56.08,"초록색이 이어진 순간",Y),(57.45,"다시 쓸 수 있는 자리",G))):
            x=85+930*j
            pic(f,grab("puyo",time),x,226,820,427,(122,802,612,1057))
            # Mark all seven positions. The lower left of this cluster contains a blue piece.
            edge=((345,830),(511,830),(511,891),(592,891),(592,1055),(426,1055),(426,977),(345,977),(345,830))
            f.d.line([(x+round((u-122)*820/490),226+round((v-802)*427/255)) for u,v in edge],fill=c,width=6,joint="curve")
            f.text(x+410,737,lab,45,c)
    f.text(960,861,CREDIT,31,M)
    return f


def fit(f,x,y,sz,missing):
    # Each letter is an actual five-cell shape, including the long A and the cross K.
    for r,row in enumerate(SOLUTION):
        for col,key in enumerate(row):
            cell(f,x+col*sz,y+r*sz,GRID if key in missing else PALETTE[key],sz)


def piece(f,key,x,y,sz):
    for r,row in enumerate(SOLUTION):
        for col,char in enumerate(row):
            if char==key:
                cell(f,x+col*sz,y+r*sz,PALETTE[key],sz)


def puzzle(s,i):
    race=s=="09"
    f=Frame("다시 집어도 되는 완성 경기" if race else "펜토미노의 마지막 자리","경쟁 규칙 제안" if race else "직접 맞춘 배열")
    if not race:
        end=cue(s,5,.79)
        u=clamp((i-end+44)/75)
        u=u*u*(3-2*u)
        fit(f,870,243,84,"K")
        piece(f,"K",870-1100*(1-u),243-118*(1-u),84)
        f.text(366,656,"다섯 칸짜리 조각",45,M)
        f.text(366,737,"열두 가지 모양",49,Y)
        f.note("열 칸씩 여섯 줄, 모두 예순 칸이 맞았습니다." if u>=1 else "십자 조각이 들어갈 곳을 찾아보세요.")
    else:
        k=step(s,i,.21,.44,.72)
        fit(f,110,251,74,"AK" if k<2 else "K")
        fit(f,1064,251,74,"AJ" if k<1 else "A")
        f.text(480,755,"내 판   ·   다시 놓기" if k>=2 else "내 판",44,G)
        f.text(1434,755,"상대 판   ·   하나 남음" if k>=1 else "상대 판",44,Y)
        if k>=2:
            q=clamp((i-cue(s,4,.72))/77)
            piece(f,"K",110-372*(1-q),251,74)
            if q<.96:
                f.arrow(370,409,527,409,Y,7)
        if k>=3:
            f.note("먼저 완성한 쪽이 이깁니다. 놓아 본 조각은 다시 옮길 수 있습니다.")
    return f


def falling(i):
    f=Frame("생각하는 동안에도 달라지는 것","퍼즐 원리   ·   축약 도식")
    f.text(464,230,"펜토미노   ·   다섯 칸",45,G)
    f.text(1437,230,"테트로미노   ·   네 칸",45,Y)
    f.line(944,222,944,741,GRID,4)
    piece(f,"K",464-7.5*80,206,80)
    f.text(464,697,"기다리는 조각",41,M)
    q=clamp((i-cue("03",3,.44))/173)
    gone=i>=max(cue("03",4,.66)+38,cue("03",3,.44)+186)
    for j in range(6):
        if not gone and j!=4:
            cell(f,1245+64*j,671,BLUE,64)
    for j in range(4-int(gone)):
        cell(f,1501,296+183*q+64*j+64*int(gone),Y,64)
    f.line(1186,739,1695,739,M,5)
    f.note("한 줄을 채우면 다시 공간이 생깁니다." if gone else "어디에 둘지 결정할 시간이 흘러갑니다.")
    return f


def height(i):
    f=Frame("같은 속도, 다른 높이","가상 실험    ·    1초에 두 칸")
    dt=max(0,i-cue("04",2,.18))/60
    for j,(x,n,c) in enumerate(((348,8,G),(1210,3,R))):
        y=229
        drop=min(n,2*dt)
        for r in range(10):
            for col in range(5):
                cell(f,x+50*col,y+50*r,"#152720" if r<=n else "#53756b",50)
        cell(f,x+100,y+50*drop,c,50)
        f.text(x+395,354,f"{n}칸",59,c)
        f.text(x+395,485,f"{drop/2:.1f}초",49,WHITE)
        if drop>=n:
            f.text(x+395,600,"닿았어요",40,c)
    f.note("생각할 시간의 차이   2.5초" if dt>=4 else "처음 닿을 때까지만 잽니다." )
    return f


def wait(i):
    f=Frame("지금 한 줄, 기다렸다 네 줄","테트리스 원리    ·    여섯 칸으로 축약")
    k=step("06",i,.21,.41,.59,.8)
    for j,(x,n,c,title) in enumerate(((307,1,G,"한 줄 먼저"),(1185,4,Y,"네 줄 기다리기"))):
        f.text(x+192,224,title,46,c)
        start=cue("06",5 if j else 2,.80 if j else .21)
        phase=clamp((i-start)/68)
        gone=i>=start+94
        f.line(x-10,747,x+395,747,M,6)
        if not gone:
            for r in range(n):
                for col in range(5):
                    cell(f,x+64*col,681-64*r,GRID,64)
        if i>=start:
            for h in range(4-(n if gone else 0)):
                cell(f,x+320,292+197*phase+64*h+(n*64 if gone else 0),c,64)
        if j and 2<=k<=3:
            f.line(x+352,481,x+352,731,Y,5)
            f.text(x+167,407,"한 칸 폭",41,Y)
    f.note("여유를 한 번에 되찾습니다." if k==4 else "높게 쌓아 둔 동안 긴 막대가 늦어지면 어떨까요?")
    return f


def speed(i,grab):
    stop=i>=480
    f=Frame("높이는 같고, 내려오는 속도만 다르면","유니티 실측   ·   "+("정지 비교" if stop else "1배속"))
    source=328 if stop else 120+i
    img=grab("fall",source/60)
    for j,(left,x,c,title,land) in enumerate(((300,220,G,"느린 쪽",535),(1135,1121,Y,"빠른 쪽",328))):
        pic(f,img,x,225,575,506,(left,279,left+485,706))
        f.text(x+288,190,title,36,c)
        f.line(x,734,x+575,734,c,7)
        f.text(x+288,781,"바닥 도착" if source>=land else "아직 공중",40,c if source>=land else M)
    if stop:
        f.text(960,856,"도착 시점 차이    207프레임 ÷ 초당 60프레임 = 3.45초",40,WHITE)
    return f

def delay(i):
    f=Frame("바닥에 닿은 뒤, 한 칸 더","고정 지연    ·    설명용 예시")
    t=i-cue("08",2,.20)
    for j,(x,title,c) in enumerate(((257,"바로 고정",R),(1124,"고정 전 이동",G))):
        f.text(x+224,227,title,45,c)
        q=clamp((t+75)/94)
        slide=clamp((t-84)/39) if j else 0
        down=clamp((t-125)/20) if j else 0
        gone=bool(j and t>=180)
        for col in range(7):
            if col!=4 and not gone:
                cell(f,x+col*64,670,GRID,64)
        for r in range(3 if gone else 4):
            cell(f,x+(3+slide)*64,306+108*q+64*r+64*down+(64 if gone else 0),c,64)
        f.line(x-12,737,x+460,737,M,6)
        if j and 19<t<125:
            f.arrow(x+275,550,x+336,550,Y)
    f.note("같은 자세로 닿았어도, 줄을 채울 기회가 한 번 더 생깁니다." if t>=145 else "고정되기 전까지 움직일 수 있는 여유를 봅니다." )
    return f


def launch(i):
    f=Frame("막힌 자리를 어떻게 되찾을까?","메테오스    ·    발사 원리")
    t=i-cue("10",3,.43)
    rise=clamp((t-60)/92)
    for j,(x,label) in enumerate(((308,"같은 종류를 맞추고"),(1150,"위로 쏘아 올리기"))):
        f.text(x+217,218,label,44,(M,Y)[j])
        f.line(x-60,736,x+512,736,M,6)
        for c,h in enumerate((2,3,2,3,2)):
            for r in range(h):
                y=649-r*85
                if j and 1<=c<=3:
                    y-=round(201*rise)
                tint=G if r==0 and 1<=c<=3 else GRID
                if j and r==0 and t>10 and 1<=c<=3:
                    tint=Y
                cell(f,x+c*85,y,tint,85)
        if j and rise>0:
            f.arrow(x+212,711,x+212,668-145*rise,Y,9)
    if i>=cue("10",4,.63):
        f.note("핵심 규칙을 떠올리기까지 약 5분   ·   기획 당시 회고")
    return f


def press(i):
    f=Frame("압축을 한 번만 쓸 수 있다면?","가상 규칙   ·   같은 칸을 절반 높이로")
    for j,(x,n,title,c) in enumerate(((430,4,"지금 쓰기",G),(1267,6,"조금 더 기다리기",Y))):
        k=cue("11",j+2,(.23,.51)[j])
        q=clamp((i-k-35)/66)
        h=round(70-35*q)
        f.text(x+120,223,title,49,c)
        for y in range(6):
            f.d.rectangle((x,653-70*y,x+239,722-70*y),outline=GRID,width=3)
        for r in range(n):
            cell(f,x,723-h*(r+1),c,240,h)
        f.line(x-20,720-h*n,x+260,720-h*n,WHITE,9)
        if q>=1:
            f.text(x+391,550,f"{n//2}칸 확보",47,c)
    f.note("높아질수록 한 번에 얻는 여유도 커집니다." if i>=cue("11",4,.75) else "어느 쪽에서 버튼을 누르시겠어요?")
    return f


def recap(i,grab):
    k=step("12",i,.38,.62)
    f=Frame("한 번 더 버틸 이유","한 번 더 정리")
    pic(f,grab("puyo",61),100,207,690,460)
    pic(f,grab("puyo",56.08 if k<2 else 57.45),892,259,450,318,(94,697,610,1062))
    for r in range(6):
        h=26 if k==2 else 52
        cell(f,1518,592-h*(r+1),Y,177,h)
    for j,(x,title) in enumerate(((443,"높이와 시간"),(1118,"언제 비울까?"),(1604,"압축 한 번"))):
        f.text(x,744,title,46,(R,G,Y)[j] if k>=j else M)
    f.text(960,852,CREDIT+"     /     오른쪽은 가상 설계",31,M)
    return f


def render(scene,u,grab):
    n=round(REFERENCE_SECONDS[scene]*60)
    assert n>=MIN[scene]
    i=round(u*n)
    if scene in ("02","09"):
        return puzzle(scene,i).im
    if scene in ("01","05","07","12"):
        return {"01":puyo,"05":pop,"07":speed,"12":recap}[scene](i,grab).im
    return {"03":falling,"04":height,"06":wait,"08":delay,"10":launch,"11":press}[scene](i).im
