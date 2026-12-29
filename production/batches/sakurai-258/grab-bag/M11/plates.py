from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=10 else 10 for i in range(1,11)}
TITLES=["글자를 읽을 때 어디로 움직였나요?","손안에서 거실로","책상을 바꾼 뒤에 생긴 일","가까운 글씨가 유독 흐리다면","멀리 보내니 작아졌어요","모니터를 바꾸기 전에","창문이 비치고 있나요?","한 판이 끝난 틈에","무엇을 바꿨을 때 편했나요?","마지막 한 줄을 읽어 보세요"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


MESSAGE='왼쪽 석등을 찾아가세요.'

def garden(f,n,k,u,grab):
    if n==2:
        for i,(x,y,w,h,tag) in enumerate(((150,310,432,243,'손에 든 화면'),(821,198,928,522,'거실 화면'))):
            if k<i:continue
            f.d.rounded_rectangle((x-20,y-20,x+w+20,y+h+20),21,outline=G if not i else Y,width=7)
            f.pic(x,y,w,h,grab('gardenoverview',3),FULL)
            f.text(x+w//2,y+h+54,tag,35,WHITE)
        if k>=2:
            for x,y,space,label in ((218,844,296,'가까이'),(908,844,758,'멀리')):
                f.dot(x,y,WHITE,23,True)
                f.dot(x+8,y,G,7)
                f.line(x+37,y,x+space//2-47,y,Y,4)
                f.line(x+space//2+47,y,x+space-15,y,Y,4)
                f.line(x+space,y-27,x+space,y+27,Y,10)
                f.text(x+space//2,y+2,label,33,Y)
        return
    if n==8 and k>=1:
        f.text(960,493,('','잠시 먼 곳을 보세요','눈을 천천히 깜빡여 보세요','잠깐 쉬어 가요')[k],50,M)
        return
    f.pic(320,158,1280,720,grab('gardenoverview',4 if n in (1,6) else .12+min(7.62,(k+u)*1.92)),FULL)
    large=(n in (8,10) or (n==1 and k>=2) or (n==6 and k>0))
    text=ink(MESSAGE,53 if large else 28,WHITE)
    width=max(695,text.width+89)
    if n==6 and k<=2:
        # Wait for the second sentence before widening the box.
        widen=min(1,max(0,(u-.52)/.17)) if k==2 else 0
        width=round(389+(width-389)*widen*widen*(3-2*widen))
    f.d.rounded_rectangle((360,721,360+width,841),22,fill=BG,outline=Y if n==6 and k>0 and width<695 else G,width=4)
    tile=text.crop((0,0,min(width-53,text.width),text.height))
    f.im.paste(tile,(388,781-tile.height//2),tile)
    if (n==1 and k==3) or n==10:
        f.dot(458,367,Y,93,True)
        f.arrow(717,434,571,385,Y,6)

def distance(f,n,k):
    f.text(960,233,'한 개발자의 책상   ·   거리 선택 사례',41,M)
    far=n==5
    x=1490 if far else 1046
    f.dot(451,512,WHITE,69,True)
    f.dot(482,512,G,20)
    height=360 if far and k>=2 else 234
    f.line(x,507-height//2,x,507+height//2,G,26)
    f.line(x+35,507,x+35,730,GRID,12)
    f.line(x-96,730,x+140,730,G,12)
    if far or k>0:
        f.line(567,521,x-59,521,Y,4)
        f.text((567+x-59)//2,443,'1m 이상' if far else '60cm 미만',48,Y)
    if far or k>=2:
        f.text(x+189,524,'가',58 if far and k<2 else 92,WHITE)
    if k>=2:
        f.text(960,813,('거리와 표시 크기를 함께 조정' if far else '가까이 볼 때 불편했다고 합니다'),40,WHITE)

def lens(f,k):
    f.text(960,257,'가까운 글씨에 초점 맞추기',45,M)
    f.text(363,514,'가',98,WHITE)
    f.dot(1153,516,G,191,True)
    if k>=1:
        f.d.ellipse((990,399,1068,629),outline=Y,width=7)
        f.line(1060,442,1476,341,Y,4)
        f.text(1600,322,'수정체',43,Y)
    if k>=2:f.text(960,817,'나이가 들면서 수정체의 유연성 감소' if k==2 else '노안   ·   가까운 글씨에 초점을 맞추기 어려워짐',38,WHITE)

def glare(f,k,u):
    f.d.rounded_rectangle((538,243,1382,710),18,outline=M,width=9)
    f.line(960,710,960,778,M,18)
    f.line(828,778,1092,778,M,15)
    f.text(960,503,'어두운 장면',45,WHITE)
    if k in (1,2):
        a=1 if k==1 else max(0,1-1.5*u)
        if a>.04:
            for x in (698,910):
                h=round(278*a)
                from PIL import Image
                area=(x,332,x+182,332+h)
                original=f.im.crop(area)
                f.im.paste(Image.blend(original,Image.new('RGB',original.size,'#e0eae7'),.47),area)
    if k>=2:
        f.text(960,850,'반사되는 방향과 조명 확인' if k==2 else '주변 밝기도 함께 확인',39,G)

def checks(f,k):
    for j,l in enumerate(('글자 크기','보는 거리','빛의 방향')):
        x=448+514*j
        f.dot(x,446,G if j<=k else GRID,166,True)
        f.text(x,446,l,43,WHITE)
    if k>=2:f.text(960,762,'쉬어도 불편함이 계속되면' if k==2 else '안과에서 확인해 보세요',50,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==10 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,6,8,10):
        f=Frame(TITLES[n-1],'언리얼 정원   ·   글자 예시')
        garden(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'개인 경험' if n in (3,5) else '원리 도식')
        if n in (3,5):distance(f,n,k)
        elif n==4:lens(f,k)
        elif n==7:glare(f,k,u)
        else:checks(f,k)
    return f.im
