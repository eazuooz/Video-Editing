"""UE follow-along cut. Preserve the workspace and carry the last focus into the next gesture."""
import bisect, math, functools
import walk_traces
import walk_round as rounds
import walk_anim as anim
import walk_room as props
from PIL import Image,ImageDraw
from opening import font,tx,box,ln,ramp,mint,yellow,ivory
from course_scope import *
import visuals6 as six,visuals7 as seven,visuals_gap as gaps,visual61 as first
from course_render import sources
from functools import lru_cache

W,H=1920,1080
EDGE=914
DARK='#16191D'
GREEN='#74E0BC'
GOLD='#FFDD71'
ZONE={
'6.1':[(4,'MyMap4','레벨을 시작할 때 문구 한 번 띄우기'),(5,'Untitled','결과를 관찰할 새 레벨 만들기'),(13,'MyMap4','카메라 앞에 구 놓기'),(14,'MyMap4','레벨 블루프린트 열기'),(21,'MyMap4    /    EventGraph','시작 신호를 문구에 연결하기'),(22,'MyMap4','플레이해서 문구 확인하기'),(23,'MyMap4    /    EventGraph','문구가 남는 시간 확인하기'),(24,'MyMap4','플레이해서 문구 확인하기'),(30,'MyMap4    /    EventGraph','실행 직전에 멈춰 보기')],
'6.2':[(2,'MyMap4    /    플레이 화면','공과 카메라 중 무엇이 움직였을까'),(9,'MyMap4    /    EventGraph','틱마다 공 옮기기'),(10,'MyMap4    /    플레이 화면','틱마다 공 옮기기'),(15,'MyMap4    /    EventGraph','같은 시간에 같은 거리만큼 옮기기'),(16,'MyMap4    /    플레이 화면','같은 시간에 같은 거리만큼 옮기기'),(17,'Content Drawer  →  MyController1','플레이 중 마우스 포인터 보이기'),(18,'MyController1    /    Class Defaults','플레이 중 마우스 포인터 보이기'),(19,'MyMap4    /    World Settings','플레이 중 마우스 포인터 보이기'),(27,'MyMap4    /    EventGraph','누르는 동안만 회전하기'),(30,'MyMap4    /    EventGraph','공은 그대로 두고 시점 옮기기'),(33,'MyMap4    /    플레이 화면','공은 그대로 두고 시점 옮기기'),(34,'MyMap4    /    EventGraph','입력과 움직임 연결하기')],
'6.3':[(2,'MyMap4    /    플레이 화면','카메라를 움직여도 글자 고정하기'),(9,'MyWidget1    /    Designer','카메라를 움직여도 글자 고정하기'),(15,'MyMap4    /    EventGraph','위젯을 만들어 화면에 붙이기'),(16,'MyWidget1    /    Designer  →  Graph','같은 자리에서 문장 바꾸기'),(18,'MyWidget1    /    Graph','같은 자리에서 문장 바꾸기'),(21,'MyMap4    /    EventGraph','같은 자리에서 문장 바꾸기'),(23,'MyMap4    /    플레이 화면','같은 자리에서 문장 바꾸기'),(24,'MyMap4    /    EventGraph','같은 자리에서 문장 바꾸기'),(25,'MyWidget1    /    Graph','같은 자리에서 문장 바꾸기'),(26,'MyMap4    /    플레이 화면','같은 자리에서 문장 바꾸기')],
'6.4':[(2,'MyMap4    /    플레이 화면','구역에 들어간 횟수 세기'),(5,'MyMap4    /    EventGraph','방향키로 공 움직이기'),(7,'MyMap4    /    Trigger Box','공이 들어갈 구역 놓기'),(8,'MyMap4    /    Sphere','공의 오버랩 이벤트 켜기'),(9,'MyMap4    /    Trigger Box','박스의 오버랩 이벤트 켜기'),(21,'MyMap4    /    EventGraph','들어가는 순간만 횟수에 더하기'),(25,'MyMap4    /    플레이 화면','실행해서 횟수 확인하기'),(28,'MyMap4    /    EventGraph','숫자가 안 바뀔 때 점검하기'),(29,'MyMap4    /    플레이 화면','들어가는 순간만 횟수에 더하기')],
'7.1':[(7,'My3rdPerson','삼인칭으로 뛰어 보기'),(19,'My3rdPerson','걸을 수 있는 길 만들기'),(32,'My3rdPerson','길 입구에서 출발하기')],
'7.2':[(1,'My3rdPerson    /    플레이 화면','구가 바닥까지 떨어지게 하기'),(5,'My3rdPerson    /    Sphere','구가 바닥까지 떨어지게 하기'),(6,'My3rdPerson    /    플레이 화면','구가 바닥까지 떨어지게 하기'),(7,'My3rdPerson    /    Sphere','구가 바닥까지 떨어지게 하기'),(8,'My3rdPerson    /    플레이 화면','구가 바닥까지 떨어지게 하기'),(9,'My3rdPerson    /    플레이 화면','구가 플레이어를 따라오게 하기'),(16,'My3rdPerson    /    EventGraph','구가 플레이어를 따라오게 하기'),(17,'My3rdPerson    /    플레이 화면','구가 플레이어를 따라오게 하기'),(18,'My3rdPerson    /    Sphere','구가 플레이어를 따라오게 하기'),(19,'My3rdPerson    /    EventGraph','구가 플레이어를 따라오게 하기'),(20,'My3rdPerson    /    플레이 화면','구가 플레이어를 따라오게 하기'),(21,'My3rdPerson    /    Sphere','구가 플레이어를 따라오게 하기')],
'7.3':[(2,'My3rdPerson    /    플레이 화면','부딪힌 공을 통과하기'),(3,'Sphere  →  EventGraph','부딪힌 공을 통과하기'),(4,'My3rdPerson    /    플레이 화면','부딪힌 공을 통과하기'),(8,'My3rdPerson    /    EventGraph','부딪힌 공을 통과하기'),(9,'My3rdPerson    /    플레이 화면','부딪힌 공을 통과하기'),(11,'My3rdPerson    /    EventGraph','부딪힌 공을 통과하기'),(12,'My3rdPerson    /    플레이 화면','부딪힌 공을 통과하기'),(14,'My3rdPerson    /    Cone','지나간 원뿔 다시 보이기'),(17,'My3rdPerson    /    EventGraph','지나간 원뿔 다시 보이기'),(21,'My3rdPerson    /    플레이 화면','지나간 원뿔 다시 보이기'),(23,'My3rdPerson    /    EventGraph','지나간 원뿔 다시 보이기')],
'7.4':[(2,'My3rdPerson','이기는 결말과 지는 결말 만들기'),(18,'My3rdPerson','여러 구가 같은 규칙 나눠 쓰기'),(24,'My3rdPerson','끝나면 추적까지 멈추기'),(26,'MiniGameUI    /    Designer','시간과 개수 표시하기'),(27,'MiniGameUI    /    Designer  →  Graph','시간과 개수 표시하기'),(30,'MiniGameUI    /    Graph','시간과 개수 표시하기'),(35,'My3rdPerson','시간과 개수 표시하기'),(37,'My3rdPerson','구에 닿으면 게임 끝내기'),(48,'My3rdPerson','마지막 원뿔을 모아 게임 끝내기')],
'2.3':[(3,'Level Editor','연습할 가구 준비하기'),(4,'Quixel Bridge','연습할 가구 준비하기'),(5,'Static Mesh Editor','연습할 가구 준비하기'),(7,'Content Browser','연습할 가구 준비하기'),(8,'Material Editor','연습할 가구 준비하기'),(9,'Quixel Bridge','연습할 가구 준비하기'),(10,'Content Browser','연습할 가구 준비하기'),(11,'Content Browser','두 의자가 마주 보게 놓기'),(12,'Static Mesh Editor','두 의자가 마주 보게 놓기'),(13,'Static Mesh Editor  →  Level Editor','두 의자가 마주 보게 놓기'),(14,'Level Editor','두 의자가 마주 보게 놓기'),(15,'Content Browser  →  Level Editor','두 의자가 마주 보게 놓기'),(23,'Level Editor','두 의자가 마주 보게 놓기'),(24,'Content Browser','친구에게 같은 방 건네기'),(25,'Quixel Bridge','친구에게 같은 방 건네기'),(26,'Content Browser','친구에게 같은 방 건네기'),(27,'Level Editor  →  Static Mesh Editor','친구에게 같은 방 건네기'),(28,'Level Editor  →  Project Settings','친구에게 같은 방 건네기'),(31,'Project Settings','친구에게 같은 방 건네기'),(32,'Project Settings  →  Level Editor','친구에게 같은 방 건네기'),(36,'Level Editor','친구에게 같은 방 건네기')],
'5.4':[(1,'MyTPP_BP1','첫걸음 재생하기'),(2,'Sequencer','첫걸음 재생하기'),(3,'MyTPP_BP1','첫걸음 재생하기'),(4,'Level Editor','첫걸음 재생하기'),(7,'Content Browser','첫걸음 재생하기'),(8,'MyTPP_BP1    /    EventGraph','첫걸음 재생하기'),(15,'MyTPP_BP1    /    AnimGraph','첫걸음 재생하기'),(16,'Level Editor','첫걸음 재생하기'),(26,'MyTPP_BP1    /    AnimGraph','멈췄을 때 자세 바꾸기'),(28,'MyTPP_BP1    /    AnimGraph','걷고 다시 멈추는 조건 연결하기'),(29,'AnimGraph    /    MyState1','걷고 다시 멈추는 조건 연결하기'),(30,'MyState1    /    Idle','걷고 다시 멈추는 조건 연결하기'),(31,'AnimGraph    /    MyState1','걷고 다시 멈추는 조건 연결하기'),(32,'MyState1    /    Walk','걷고 다시 멈추는 조건 연결하기'),(34,'MyState1    /    Idle to Walk (rule)','걷고 다시 멈추는 조건 연결하기'),(35,'AnimGraph    /    MyState1','걷고 다시 멈추는 조건 연결하기'),(36,'MyState1    /    Walk to Idle (rule)','걷고 다시 멈추는 조건 연결하기'),(39,'AnimGraph    /    MyState1','걷고 다시 멈추는 조건 연결하기'),(40,'MyTPP_BP1    /    EventGraph','걷고 다시 멈추는 조건 연결하기')]}
# Large canvases stay in the same dock. A pop-up never replaces the viewport.
GRAPHS={'6.1':{2,3,4,15,16,17,18,19,20,23,25,26,27,28,29,30},
'6.2':set(range(3,10))|set(range(11,16))|set(range(20,31))|{34},
'6.3':set(range(10,22))|{24,25},
'6.4':{3,4,5,11,12,13,14,16,17,18,19,20,21,26,27,28},
'7.1':set(),'7.2':{10,11,12,13,14,15,16,19},
'7.3':{3,5,6,7,8,10,11,15,16,17,22,23},
'7.4':set(range(3,18))|set(range(19,25))|set(range(27,33))|{34,36,38,39,40,41,42,43,47},
'5.4':{8,10,12,13,17,19,20,21,24,28,29,30,31,32,33,34,35,36,40},'2.3':set()}
# Dock small source captures over the retained editor for the current lesson.
DOCK={
'6.1':{i:2 for i in range(7,13)},'6.2':{18:19,19:'6.1-02'},
'6.3':{7:4,8:4},'6.4':{8:3,9:3},
'7.1':{5:2,6:2,11:11,14:24,15:24,16:24,20:29,21:29,23:32,26:38,28:41},
'7.2':{2:4,3:4,4:4,21:17},
'7.3':{14:10},'7.4':{25:26},'5.4':{6:2,7:2,14:18,27:37},'2.3':{3:36,32:34}}
# Footer-right label for a still scene whose picture is not what the default
# says. Stills of the running game are 'UE 5.8  실습 재현' (two spaces, as in
# the take scenes). The defaults are '화면 재구성' for GRAPHS/DOCK scenes and
# '에디터 안내' for a full capture. One line per lesson.
KIND={
'2.3':{},
'5.4':{2:'앞선 강의 화면'},
'6.1':{13:'UE 5.8  실습 재현',14:'에디터 안내',22:'UE 5.8  실습 재현'},
'6.2':{2:'UE 5.8  실습 재현',10:'UE 5.8  실습 재현',16:'UE 5.8  실습 재현',(16,1):'화면 재구성',(24,0):'에디터 안내',(24,1):'에디터 안내',31:'UE 5.8  실습 재현',32:'UE 5.8  실습 재현'},
'6.3':{2:'UE 5.8  실습 재현',22:'UE 5.8  실습 재현',26:'UE 5.8  실습 재현'},
'6.4':{2:'UE 5.8  실습 재현',(5,2):'UE 5.8  실습 재현',(5,3):'UE 5.8  실습 재현',7:'UE 5.8  실습 재현',(7,2):'에디터 안내',(8,0):'UE 5.8  실습 재현',22:'UE 5.8  실습 재현',23:'UE 5.8  실습 재현',25:'UE 5.8  실습 재현',29:'UE 5.8  실습 재현'},
'7.1':{(3,2):'UE 5.8  실습 재현',4:'UE 5.8  실습 재현',27:'UE 5.8  실습 재현',(31,0):'화면 재구성',(32,0):'화면 재구성',**{q:'에디터 안내' for q in ((5,0),(11,1),(14,0),(14,1),(14,2),(20,0),(21,0),(23,2),(26,1),(26,2))}},
'7.2':{6:'UE 5.8  실습 재현',8:'UE 5.8  실습 재현',9:'UE 5.8  실습 재현',17:'UE 5.8  실습 재현  ·  설명도'},
'7.3':{2:'UE 5.8  실습 재현',(3,0):'에디터 안내',(3,1):'에디터 안내',4:'UE 5.8  실습 재현',(14,2):'에디터 안내',21:'UE 5.8  실습 재현'},
'7.4':{33:'UE 5.8  실습 재현',(48,0):'UE 5.8  실습 재현',**{q:'앞선 강의 화면' for q in ((5,0),(14,0),(14,1),(14,2),(19,0),(20,0),(24,3),(28,0),(28,1),(31,0),(31,1))},**{q:'에디터 안내' for q in ((25,0),(25,1),(25,2),(27,0),(29,0))}},
}
@lru_cache(8)
def get(name):
    path=BASE/'captures'/name
    assert sources()[name]['sha256']==sha(path)
    with Image.open(path) as im:return im.convert('RGB')
def snap(key,a):
    return get((f'{key}-{a:02d}' if isinstance(a,int) else a)+'.png')
def wh(r):
    a,b,w,h=r;return (a,b,a+w,b+h)
def scale(rect,s,x,y):
    return tuple(round(i*s+(x if j%2==0 else y)) for j,i in enumerate(rect))
def fit_text(im,x,y,text,sz,w,c=ivory,anchor='lm'):
    while font(sz).getlength(text)>w:sz-=1
    assert sz>=18,(text,sz)
    tx(im,(x,y),text,sz,c,anchor)
def marker(im,r,col=GOLD):
    a,b,c,d=r;a=max(6,a-6);b=max(6,b-6);c=min(W-7,c+6);d=min(EDGE-5,d+6)
    if c-a<10 or d-b<9:return
    l=min(24,(c-a)//3,(d-b)//3)
    for x,s in [(a,1),(c,-1)]:
        for y,t in [(b,1),(d,-1)]:
            path=[(x+s*l,y),(x,y),(x,y+t*l)]
            ln(im,path,'#131719',8);ln(im,path,col,4)
def pointer(im,at,press=0):
    if at is None:return
    x,y=map(round,at)
    d=ImageDraw.Draw(im)
    if 0<press<1:
        rr=9+round(press*32)
        d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=GOLD,width=max(1,round((1-press)*6)))
    path=[(x,y),(x+1,y+30),(x+9,y+23),(x+16,y+37),(x+22,y+34),(x+15,y+21),(x+26,y+21)]
    d.polygon(path,'#FFDE59');d.line(path+[path[0]],'#151713',3,joint='curve')
def footer(im,key,n,title,note,kind='에디터 실습'):
    _,section,task=next(q for q in ZONE[key] if n<=q[0])
    box(im,(0,EDGE,W,H),'#0D1216',0)
    ln(im,[(0,EDGE),(W,EDGE)],'#394648',2)
    # The central strip is reserved for captions. Context survives clean playback.
    fit_text(im,39,1049,section,24,475,GREEN)
    msg='   ·   '.join(x for x in (title,note) if x)
    fit_text(im,960,1049,msg or task,26,904,ivory,'mm')
    fit_text(im,1880,1049,kind+'     /     '+key,23,431,'#B6C3C8','rm')
    return im
def plate(pic):
    f=max(W/pic.width,EDGE/pic.height)
    x=round((W-pic.width*f)/2)
    return pic.resize((round(pic.width*f),round(pic.height*f)),Image.Resampling.LANCZOS),f,x
def screen(pic,focus):
    im=Image.new('RGB',(W,H),DARK)
    # Keep the complete editor width. Pan only for controls near the bottom.
    s=W/pic.width
    if pic.height*s>1280:s=EDGE/pic.height
    w,h=round(s*pic.width),round(s*pic.height)
    x=(W-w)//2;y=max(EDGE-h,min(0,round(EDGE-52-focus[3]*s))) if focus else min(0,round((EDGE-h)*.4))
    if h<EDGE:y=(EDGE-h)//2
    im.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
    return im,scale(focus,s,x,y) if focus else None

@lru_cache(8)
def backdrop(key,mode):
    # Preserve native menus, the outliner and the viewport as fixed landmarks.
    if mode=='graph':
        im=Image.new('RGB',(W,H),DARK)
        src=snap('6.1',12)
        im.paste(src.crop((0,0,1280,99)).resize((1920,148),Image.Resampling.LANCZOS))
        if key not in ('6.1','6.2','6.3','6.4'):
            box(im,(139,40,360,80),'#252525',0)
            tx(im,(147,59),'Blueprint' if key!='5.4' else 'Animation',21)
        box(im,(0,148,1920,EDGE),'#242424',0)
        d=ImageDraw.Draw(im)
        for i in range(0,W,28):d.line((i,148,i,EDGE),'#181818' if i%224==0 else '#282828',2 if i%224==0 else 1)
        for i in range(148,EDGE,28):d.line((0,i,W,i),'#181818' if (i-148)%224==0 else '#282828',2 if (i-148)%224==0 else 1)
        return im
    return screen(snap(key,mode),None)[0]
def stage(key,n,pic,focus,ref=False):
    if n in GRAPHS[key] and not ref:
        im=backdrop(key,'graph').copy()
        # Keep scale stable when neighbouring pins are connected.
        f=min(2.24,1800/pic.width,715/pic.height)
        if key=='6.1' and n in (2,3,4,15,16,17,18,19,20,23,27,28,29,30):f=1.62
        w,h=round(pic.width*f),round(pic.height*f)
        x,y=(W-w)//2,152+(758-h)//2
        if key=='6.1' and n in (2,3,4,15,16,17,18,19,20,23,27,28,29,30):
            x,y=393,193
        if key=='6.2' and n in range(3,10):
            f=1.93;x,y=156,218
            if n in (5,6):x+=790
            w,h=round(pic.width*f),round(pic.height*f)
        # Soft edges for the cropped graph. Keep pin locations in source coordinates.
        patch=pic.resize((w,h),Image.Resampling.LANCZOS)
        mask=Image.new('L',(w,h),255)
        m=ImageDraw.Draw(mask)
        for j in range(min(21,h//5,w//5)):m.rectangle((j,j,w-1-j,h-1-j),outline=min(255,13*j))
        im.paste(patch,(x,y),mask)
        return im,scale(focus,f,x,y) if focus else None
    if n in DOCK[key] and not ref:
        im=backdrop(key,DOCK[key][n]).copy()
        f=min(1.88,1225/pic.width,685/pic.height)
        w,h=round(pic.width*f),round(pic.height*f)
        x,y=W-42-w,161+(712-h)//2
        if key=='6.1' and 7<=n<=12:y=235
        if key=='6.4' and n==8:y=133  # the Sphere inset hides the TriggerBox0 header of the base capture
        box(im,(x-5,y-7,W-37,y+h+6),'#0A0D10',4,'#66737B',2)
        im.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        return im,scale(focus,f,x,y) if focus else None
    if ref and pic.width>pic.height*2.3:
        im=backdrop(key,'graph').copy()
        f=min(2.3,1800/pic.width,715/pic.height)
        w,h=round(pic.width*f),round(pic.height*f);x,y=(W-w)//2,152+(758-h)//2
        im.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        return im,scale(focus,f,x,y) if focus else None
    return screen(pic,focus)

# Each row is a spoken action and the target in the authentic source image.
def layout(key,n,scene):
    if (key,n)==('7.2',19):
        # Cue 2 singles out the white execution pin. Cue 3 describes the drop.
        cues=scene['_cues']
        return [(0,'Event Tick → Add Force','흰색 실행선 확인',(764,140,833,236)),
                (cues[1][0]/60/scene['_duration'],'실행선만 분리','파란 선과 노란 선은 그대로',(785,153,827,224)),
                (cues[2][0]/60/scene['_duration'],'중력은 유지','구가 어디까지 움직이는지 보세요',())]
    if key=='6.1':
        if n in (2,3,4):
            return {2:[(0,'Event BeginPlay','레벨을 시작하는 순간',(39,44,198,108)),(.38,'Print String','문장을 한 번 출력',(341,44,591,196)),(.69,'실행선','실행 직전에 멈춰 보기',(168,70,367,105))],
             3:[(0,'도착할 때 한 번','시작 신호',(38,44,199,109)),(.61,'계속 확인할 때','매 프레임',(38,196,169,290))],
             4:[(0,'Event BeginPlay','언제 시작할까?',(40,43,198,111)),(.24,'Print String','무슨 일을 할까?',(348,45,536,187)),(.63,'실행 핀','두 노드를 연결할 곳',(170,72,377,103))]}[n]
        c=scene['_cues'];a=first.DATA[n];rect=wh(first.FOCUS[str(n)]['rect'])
        out=[]
        for i,(q,label,note) in enumerate(a):
            if i==0:u=0.
            else:u=first.LATE.get((n,i),max(out[-1][0]+.15,c[min(len(c)-1,q)][0]/(scene['_duration']*60)))
            hit=next((wh(r) for j,r in first.EXTRA.get(n,[]) if j==q),rect)
            out.append((min(u,.91),label,note,hit))
        # One rect per step, in the pixels of the capture that step shows
        # (first.PICTURES); () is a step that is only named in the footer.
        duration=(398,254,512,300);octagon=(309,14,376,76);add=(290,60,331,92)
        overrides={
          5:[(61,1,97,29),(303,135,930,505),(426,323,772,472)],6:[(7,53,48,93),rect],
          7:[(150,1,207,23),(310,70,486,131),(),(307,137,480,172)],
          8:[add,(322,86,580,119),(572,86,706,119),(80,116,706,143)],
          9:[(296,208,456,266),(40,112,370,196),(296,208,456,266)],
          10:[add,(80,88,706,117),(322,88,452,117),(572,88,706,117)],
          13:[rect,rect,(),()],
          14:[(345,61,387,91),(70,27,270,55),(8,188,190,214),(199,163,955,572)],
          15:[(35,43,200,107),(36,196,173,291),(35,43,200,107)],
          16:[(25,27,216,122),(290,40,560,200),(150,60,206,114)],17:[(344,41,544,184),(165,74,381,103)],
          18:[(365,104,551,160)]*3,19:[(165,76,369,102),(346,110,544,155)],
          20:[rect,(395,40,647,172)],
          21:[(110,55,198,96),(9,54,44,96),(110,55,198,96),(818,56,847,92)],
          23:[(420,172,514,196),duration,(36,40,202,112)],
          25:[(31,36,600,204),(),(46,40,676,92)],
          26:[(),(46,40,676,92),(56,54,197,148)],
          27:[(341,46,590,70),(341,46,590,70),octagon,(335,40,596,200)],
          28:[(166,72,376,104),(368,106,548,150),(398,156,580,184),duration,octagon],
          29:[duration,duration,(36,40,202,112),(403,106,580,150),duration],
          30:[(39,45,205,110),(39,199,172,288)]}
        return [(*r[:3],overrides[n][min(i,len(overrides[n])-1)]) if n in overrides else r for i,r in enumerate(out)]
    if key.startswith('6'):
        return [(q,t,s,wh(rect)) for q,t,s,*rect in six.DATA[key][n][1:]]
    if key.startswith('7'):
        return [(q/100,t,s,rect) for q,t,s,*rect in seven.LESSONS[key][n][1:]]
    rows=(gaps.ROOM if key=='2.3' else gaps.ANIM)[n][1:]
    return [(q/100,t,s,r[0] if r else None) for q,t,s,*r in rows]

# 6.3 has two windows of its own. A Details crop is docked over the Designer
# it belongs to ((scene, step): Designer capture), MyWidget1's function graph
# gets the widget editor's own title row instead of the level's tab, and a
# few steps point at the toolbar of the reconstructed window (screen pixels).
WIDGET_DOCK={(7,1):4,(9,2):7,(16,0):4,(16,1):4}
WIDGET_GRAPH={16,17,18,25}
WIDGET_TOOLBAR={(15,2):(16,92,296,138),(15,3):(1222,92,1274,138)}
def widget_stage(n,idx,pic,focus,ref):
    if (n,idx) in WIDGET_DOCK:
        im=backdrop('6.3',WIDGET_DOCK[n,idx]).copy()
        # Scene 9 shows the whole Designer around this step: keep its top edge.
        if n==9:im=screen(snap('6.3',7),(0,0,8,8))[0]
        f=min(1.88,1225/pic.width,685/pic.height)
        w,h=round(pic.width*f),round(pic.height*f)
        x,y=W-42-w,161+(712-h)//2
        box(im,(x-5,y-7,W-37,y+h+6),'#0A0D10',4,'#66737B',2)
        im.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        return im,scale(focus,f,x,y) if focus else None
    if ref and n in DOCK['6.3']:
        # The whole Designer at the pan of the docked steps around it.
        s=W/pic.width
        return screen(pic,None)[0],scale(focus,s,0,min(0,round((EDGE-round(s*pic.height))*.4))) if focus else None
    im,r=stage('6.3',n,pic,focus,ref and n not in GRAPHS['6.3'])
    if n in WIDGET_GRAPH:
        im.paste(snap('6.3',2).crop((0,0,1280,55)).resize((W,82),Image.Resampling.LANCZOS),(0,0))
    return im,WIDGET_TOOLBAR.get((n,idx),r)

def picture61(n,idx,focus):
    # 6.1: another real capture of the lesson for one step (first.PICTURES).
    a,place=first.PICTURES[n,idx]
    pic=snap('6.1',a)
    if focus and not (0<=focus[0]<focus[2]<=pic.width and 0<=focus[1]<focus[3]<=pic.height):focus=None
    if place=='editor':return screen(pic,focus or None)
    if place=='level':return backdrop('6.1',a).copy(),scale(focus,1.5,0,-66) if focus else None
    f,x,y=place
    im=backdrop('6.1','graph').copy()
    w,h=round(pic.width*f),round(pic.height*f)
    mask=Image.new('L',(w,h),255)
    m=ImageDraw.Draw(mask)
    for j in range(min(21,h//5,w//5)):m.rectangle((j,j,w-1-j,h-1-j),outline=min(255,13*j))
    im.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y),mask)
    return im,scale(focus,f,x,y) if focus else None
def reveal(key,n,src,beat,idx):
    _,title,note,focus=beat
    ident=key,n,idx
    other=False
    if key=='6.2' and (n,idx) in six.EARLIER:return (*ball_stage(n,idx,src,focus),title,note)
    if key=='7.3' and n in GRAPH73 and ident not in seven.DETAILS:return (*graph73(n,idx),title,note)
    if key=='6.1':
        if (n,idx) in first.PICTURES:return (*picture61(n,idx,focus),title,note)
        if n in first.CROP:src=src.crop(first.CROP[n])
    if (key,n)==('7.2',19) and idx:
        # Reconstruct the unlinked graph in the same dock as scene 16.
        # Restore only the grid under the white path. Leave the lower data
        # wires intact, including the yellow vector that feeds Force.
        assert src.size==(1570,547)
        src=src.copy()
        src.paste(src.crop((166,52,1245,76)),(166,84))
        src.paste(src.crop((151,77,165,83)),(151,85))
        src.paste(src.crop((1246,92,1261,98)),(1246,100))
        d=ImageDraw.Draw(src)
        for x,y in [(145,88),(1266,103)]:
            d.rectangle((x-6,y-6,x+6,y+6),fill='#191A1A')
            d.polygon([(x-5,y-6),(x-1,y-6),(x+5,y),(x-1,y+6),(x-5,y+6)],outline=ivory,width=1)
    if ident in six.REFERENCES:
        name,r=six.REFERENCES[ident];src=get(name);focus=wh(r);other=True
        if key=='6.3' and name=='6.4-08.png':src=src.crop(six.SET_NODE)
    elif key.startswith('7'):
        if ident in seven.DETAILS:
            src=get(seven.DETAILS[ident]+'.png');other=True
        if key=='7.4':src,other=rounds.patch(n,idx,src,other,get)
        focus=tuple(round(a*b/1000) for a,b in zip(focus,src.size*2)) if len(focus)==4 else None
    if key=='5.4':src,focus,other=anim.shot(n,idx,snap,focus) or (src,focus,other)
    if key=='2.3' and n in (13,15) and idx:
        src=snap(key,18 if n==13 else 19);focus=(375,214,814,433);other=True
    if key=='6.4':src,focus=six.adjust64(n,idx,src,focus)
    if focus and not (0<=focus[0]<focus[2]<=src.width and 0<=focus[1]<focus[3]<=src.height):
        focus=None
    if ident in seven.DOCKED:
        # 7.1: one step docks a cut of a panel over the capture it belongs to.
        base,cut,*most=seven.DOCKED[ident]
        pic=src.crop(cut);im=screen(get(base+'.png'),None)[0]
        f=min(*(most or [1.88]),1225/pic.width,685/pic.height)
        w,h=round(pic.width*f),round(pic.height*f)
        x,y=W-42-w,161+(712-h)//2
        box(im,(x-5,y-7,W-37,y+h+6),'#0A0D10',4,'#66737B',2)
        im.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        return im,scale(focus,f,x-cut[0]*f,y-cut[1]*f) if focus else None,title,note
    im,r=widget_stage(n,idx,src,focus,other) if key=='6.3' else stage(key,n,src,focus,other)
    return im,r,title,note

def frame_index(key,n,scene,u,total):
    if key=='5.4' and (n in anim.CLIPS or n in (1,39)):return anim.take(n,_row,u)
    if key=='7.4' and (n==1 or n in rounds.CLIPS):return rounds.take_frame(n,_row,u)
    if key=='7.3' and n in (9,12,18,19):
        # Pause only for the boundary diagrams. Resume at the same camera
        # position, and reserve the uninterrupted run for scene 20.
        marks={9:[(0,60),(.25,108),(1,108)],
               12:[(0,108),(.33,150),(1,193)],
               18:[(0,194),(.20,230),(.37,254),(1,254)],
               19:[(0,254),(.23,288),(.55,328),(1,377)]}[n]
        for (a,start),(b,end) in zip(marks,marks[1:]):
            if u<=b:return round(start+(end-start)*(u-a)/(b-a))
    if key=='6.1':
        count=_row['frames']
        return min(total-1,max(1,round(u*(count-1))+(0 if n==1 else min(95,total-count))))
    if key.startswith('6'):return six.frame_index(key,n,scene,u,total)
    if key.startswith('7'):return seven.frame_index(key,n,scene,u,total)
    return min(total-1,round(u*(total-1)))

def trigger_route(im,t):
    # The narration previews the path before the ball reaches the boxes.
    # Keep the guide outside its path, distinct from the yellow live counter.
    if t>=3.12:return
    guide=im.copy()
    corners=((428,187,752,525),(1144,187,1428,525),(1190,548,1570,888))
    marker(guide,corners[0 if t<.9 else 1 if t<1.78 else 2],GREEN)
    for t0,x,y,dx,dy in [(.78,610,146,672,0),(1.64,1620,327,0,413)]:
        p=ramp(t,t0,t0+.56)
        if p<.05:continue
        a,b=round(x+p*dx),round(y+p*dy)
        h=min(21,round(p*190))
        head=[(a-h,b-h),(a,b),(a-h,b+h)] if dx else [(a-h,b-h),(a,b),(a+h,b-h)]
        for ink,stroke in [('#102428',12),(GREEN,6)]:
            ln(guide,[(x,y),(a,b)],ink,stroke)
            ln(guide,head,ink,stroke)
    im.paste(Image.blend(im,guide,ramp(t,0,.13)*(1-ramp(t,2.8,3.12))))

def jump_view(pic,n,f):
    # The second shadow travels through the bottom 166 pixels. Remove sky
    # instead of covering the landing area with the subtitle strip.
    im=Image.new('RGB',(W,H),DARK)
    im.paste(pic,(0,EDGE-H))
    if n!=7 or not 50<f<110:return im
    # Screen-space pointers during the first jump only. The projected gap
    # between a foot and a cast shadow is not a measurement of jump height.
    keys=[(50,748,736),(60,708,800),(70,636,843),(80,680,860),
          (90,715,855),(100,714,808),(105,714,767),(110,714,705)]
    a,b=next((a,b) for a,b in zip(keys,keys[1:]) if a[0]<=f<=b[0])
    u=(f-a[0])/(b[0]-a[0])
    overlay=im.copy()
    for axis,word,color,anchor,tip,side in [
            (1,'발',GOLD,1250,1045,1),(2,'그림자',GREEN,625,797,-1)]:
        y=round(a[axis]+(b[axis]-a[axis])*u)+EDGE-H
        x=round(anchor+(tip-anchor)*ramp(f,50,59))
        for ink,width in [('#112529',13),(color,6)]:
            ln(overlay,[(anchor,y),(x,y)],ink,width)
            if abs(x-anchor)>24:
                ln(overlay,[(x+side*18,y-15),(x,y),(x+side*18,y+15)],ink,width)
        half=50 if axis==1 else 86
        cx=anchor+side*half
        box(overlay,(cx-half,y-35,cx+half,y+35),'#102427',9)
        tx(overlay,(cx,y),word,38,color,'mm')
    return Image.blend(im,overlay,ramp(f,50,56)*(1-ramp(f,101,110)))

def force_view(pic,n,f):
    # Match MeadowMode::Stage 0. Physics starts at 36 and horizontal Chase
    # at 113. The camera pans during the fall. The arrows show directions
    # of forces, not the screen velocity, their magnitudes or a net force.
    im=Image.new('RGB',(W,H),DARK)
    im.paste(pic,(0,EDGE-H))
    if n!=20 or f<36:return im
    # Centres in the original UE take, including the small bounce on impact.
    points=[(36,1197,310),(44,1197,333),(52,1196,390),(60,1196,475),
            (68,1196,587),(74,1197,686),(80,1201,663),(90,1208,667),
            (100,1217,677),(113,1233,671),(130,1250,666),(150,1255,659),
            (170,1239,655),(190,1192,652),(200,1152,652),(210,1103,654),
            (220,1042,655),(231,960,660)]
    a,b=next((a,b) for a,b in zip(points,points[1:]) if a[0]<=min(231,f)<=b[0])
    p=min(1,(f-a[0])/(b[0]-a[0]))
    x,y=[round(a[i]+p*(b[i]-a[i])) for i in (1,2)]
    y+=EDGE-H
    for t0,dx,dy,col in [(36,0,237,GOLD),(113,-240,0,GREEN)]:
        q=ramp(f,t0,t0+13)
        if q<.03:continue
        u,v=x+round(dx*q),y+round(dy*q)
        tip=[(u-20,v-22),(u,v),(u+20,v-22)] if dy else [(u+22,v-20),(u,v),(u+22,v+20)]
        for ink,stroke in [('#12202A',15),(col,8)]:
            ln(im,[(x,y),(u,v)],ink,stroke)
            if q>.16:ln(im,tip,ink,stroke)
        if q>.92:
            cx,cy,half,word=(x,y+284,63,'중력') if dy else (x-157,y-216,128,'플레이어 쪽')
            box(im,(cx-half,cy-34,cx+half,cy+34),'#102427',9)
            tx(im,(cx,cy),word,36,col,'mm')
    ImageDraw.Draw(im).ellipse((x-10,y-10,x+10,y+10),fill=ivory,outline='#12202A',width=3)
    return im

def collision_view(im,key,n,u,f):
    # A freeze-frame sketch of the hypothetical remaining blocker is NOT
    # a second physics test. The UE take really does disable collision.
    if n==9:
        if f<108:return footer(im,key,n,'Hit','구에 닿는 순간을 보세요','UE 5.8  실습 재현')
        d=ImageDraw.Draw(im)
        end=-90+round(360*ramp(u,.25,.46))
        for ink,w in [('#22222B',13),(GOLD,7)]:
            d.arc((636,519,810,693),-90,end,fill=ink,width=w)
        if u>.42:
            x=round(819+108*ramp(u,.42,.54))
            for ink,w in [('#22222B',12),(GOLD,6)]:ln(im,[(819,605),(x,605)],ink,w)
        if u>.54:
            box(im,(921,562,1139,648),'#102427',9)
            tx(im,(1030,605),'충돌 경계',36,GOLD,'mm')
        return footer(im,key,n,'숨기기만 하면?','구가 보이지 않아도 여전히 부딪힘','정지 화면  ·  원리 설명')
    if n==12:
        marker(im,(490,33,784,114))
        note='충돌을 끈 자리로 통과' if u<.45 else '경고가 뜨면 Tick의 Add Force 확인  ·  멈추는 처리는 7.4'
        return footer(im,key,n,'Hit',note,'UE 5.8  실습 재현')
    phase=0 if f<230 else 1 if f<288 else 2
    kind='UE 5.8  실습 재현'
    if phase:
        x=960+324*(phase-1)
        marker(im,(x-148,33,x+148,114))
    if phase==1:
        # Follow the cone's original footprint while the camera moves.
        # This dashed guide marks the location, not the engine's collider.
        x=round(1201-48*(f-230)/58)
        d=ImageDraw.Draw(im)
        if n==18 and f==254:kind='정지 화면  ·  원리 설명'
        limit=int(360*(ramp(u,.2,.47) if n==18 else 1))
        for a in range(0,limit,20):
            for ink,w in [('#12202A',12),(GREEN,6)]:
                d.arc((x-121,650,x+121,731),a,min(limit,a+14),fill=ink,width=w)
        if n==18 and u>.48:
            box(im,(x-204,765,x+204,844),'#102427',9)
            tx(im,(x,804),'원뿔이 있던 자리',36,GREEN,'mm')
    title,note=[('원뿔에 접근','겹치기 전'),('Begin Overlap','원뿔은 숨고 감지는 계속됨'),
                ('End Overlap','빠져나오면 원뿔이 다시 보임')][phase]
    return footer(im,key,n,title,note,kind)

def live(key,n,scene,u,pic):
    f=scene['_frame']
    if key=='7.4' and n in rounds.CLIPS:
        im=pic.copy()
        label,note=rounds.demo(n,_row,im,u,f,marker)
        return footer(im,key,n,label,note,'UE 5.8  실습 재현')
    if key=='7.3' and n in (9,12,18,19):return collision_view(pic.copy(),key,n,u,f)
    if key=='5.4':
        # The 720p reference stays at native size next to its state machine.
        if n in anim.BLEND:
            im,label,note=anim.blend(n,_row,u,pic,snap(key,scene['diagram']),marker)
            return footer(im,key,n,label,note,'위키 시연 일부 · 그래프 재구성')
        src=gaps.movie(n,scene,u,pic)
        im=Image.new('RGB',(W,H),DARK);im.paste(src.crop((0,166,W,905)),(0,113))
        if n in anim.STATES:
            beats=(2,4) if n==37 else (1,2)
            i=sum(u>=anim.cue(_row,b) for b in beats)
            if n==37:
                if u<anim.cue(_row,1):
                    marker(im,(174,186,261,222) if u<anim.cue(_row,1)*.62 else (72,186,111,222))
                elif i==2 and u<anim.cue(_row,5):marker(im,(390,441,718,502),GREEN)
            elif i==1:marker(im,(155,390,279,468),GOLD)
            box(im,(1380,618,1846,697),gaps.CARD,0)
            hint=(('아래 프리뷰의 체크 해제','처음 상태는 Idle','Entry에서 첫 상태까지') if n==37 else
                  ('아래 프리뷰의 체크 표시','왼쪽 발도 함께 보세요','Walk 안의 연결 확인'))[i]
            tx(im,(1613,656),hint,27,ivory,'mm')
            return footer(im,key,n,*gaps.ANIM[n][1+i][1:3],'위키 시연')
        return footer(im,key,n,'Idle   →   Walk   →   Idle','왼쪽 발과 현재 상태를 함께 보세요','위키 시연')
    im=pic.copy()
    label=next(q[2] for q in ZONE[key] if n<=q[0]);note=''
    if key=='6.1':
        if f<121:
            marker(im,(29,93,197,119))
            # Read the actual message at its original position, then magnify.
            # The lettering spans y=102..115 in the native 1920x1080 take.
            # Stop above the console hint that starts at y=120.
            box(im,(33,151,717,281),'#132638',5,'#F8D674',2)
            im.paste(pic.crop((30,92,196,119)).resize((664,108),Image.Resampling.BICUBIC),(43,162))
            label='This is Sample Message!'
        else:label='표시 종료';note='공의 움직임은 계속됩니다' if n==1 else '공의 이동은 다음 시간 6.2에서 만듭니다'
    if key=='6.2':
        if f<150:
            a=math.radians(10*six.accumulated(f,12,84))
            d=ImageDraw.Draw(im);x,y=960,734
            for col,w in [('#192426',12),(GOLD,5)]:
                d.ellipse((x-127,y-127,x+127,y+127),outline=col,width=w)
                ln(im,[(x+r*math.sin(a),y-r*math.cos(a)) for r in (79,153)],col,w+2)
            label='로컬 X축 회전';note='공의 중심은 고정'
        else:
            a=six.accumulated
            dy=5*(a(f,150,190)-a(f,210,290)+a(f,302,342));dx=500-5*(a(f,348,370)-a(f,382,404))
            x=960-960*dy/dx;y=540+48000/dx
            for col,w in [('#172026',12),(GREEN,6)]:
                ln(im,[(x-37,y-23),(x,y-8),(x+37,y-23)],col,w)
                ln(im,[(960,545),(960,610)],GOLD if col==GREEN else col,w)
            label='이동 전 화면의 중심';note='공 아래의 타일과 비교해 보세요'
    if key=='6.3':marker(im,(48,30,500,130));label='카메라를 옮겨도 이 자리에'
    if key=='6.4':
        marker(im,(49,40,322,133))
        # Scene 23 ends on Count:2. The next scene replays all three
        # entries from zero, so label the replay and each actual HUD change.
        count=sum(f>=a for a in (107,271,407))
        if n==24:
            trigger_route(im,u*(_row['frames']-1)/60)
            label='처음부터 다시 보기'
            note=('진입 전 0회','왼쪽 위 진입 1회','오른쪽 위까지 2회','오른쪽 아래까지 3회')[count]
        else:
            label='구역에 들어간 횟수';note=f'{count}회'
    if key.startswith('7'):
        k=seven.movie_state(key,n,f)
        if key=='7.1':
            im=jump_view(pic,n,f)
            if n==7:
                label='스페이스 바'
                note=('달리기','첫 번째 점프','착지','한 번 더 확인하기','착지')[k]
        if key=='7.2':
            im=force_view(pic,n,f)
            if n==20:
                if f<36 and _prior is not None:
                    graph=_prior.copy()
                    tip=drag(graph,(226,318),(1511,335),ramp(f,16,29),ivory)
                    pointer(graph,tip,(f-29)/6)
                    footer(graph,key,19,'Event Tick → Add Force','실행선 다시 연결','화면 재구성')
                    footer(im,key,n,'중력 방향','','UE 5.8  실습 재현')
                    return Image.blend(graph,im,ramp(f,31,36))
                label='중력 방향' if f<113 else 'Add Force'
                note='플레이어 위치 － 구 위치' if f>=113 else ''
        if key=='7.3' and k:
            cx=960+324*(k-2);marker(im,(cx-148,33,cx+148,114))
            if n==20:
                label,note=[('Hit','구와 충돌'),('Begin Overlap','겹치는 동안 원뿔 숨기기'),
                            ('End Overlap','겹침이 끝나면 원뿔 다시 표시')][k-1]
        if key=='7.4':
            ok=n in (1,46)
            # The failed round freezes both counters. Follow the viewer's
            # eye from TIME to ITEM when the spoken instruction changes.
            score=ok or u*(_row['frames']-1)>=_row['cues'][3 if n==2 else 2][0]
            marker(im,(1642,27,1892,124) if score else (33,27,280,124))
            ended=k==(4 if ok else 1)
            if ended:marker(im,(630,460,1290,630),GREEN)
            if ok:
                label=f'모은 원뿔 {k}개'
                note='목표 달성' if ended else '게임 진행 중'
            elif ended:
                label='게임 종료'
                note='아이템 개수 유지' if score else '시간 멈춤'
    return footer(im,key,n,label,note,'UE 5.8  실습 재현')

# A shared pointer follows real fields and pins. Labels live below the editor.
def aim(r):
    if r is None:return None
    a,b,c,d=r
    return (round(a+.68*(c-a)),round(b+.75*(d-b)))
def move(a,b,u):
    if a is None:return b
    if b is None:return a if u<.45 else None
    x=a[0]+(b[0]-a[0])*u;y=a[1]+(b[1]-a[1])*u
    return round(x),max(16,round(y-min(35,math.dist(a,b)/12)*math.sin(math.pi*u)))
def drag(im,a,b,q,color):
    x,y=a;xx,yy=b
    points=[]
    for i in range(1+round(64*q)):
        t=i/64;points.append((round(x+(xx-x)*t),round(y+(yy-y)*t*t*(3-2*t))))
    if len(points)>1:
        ln(im,points,'#101316',11);ln(im,points,color,6)
    for cx,cy in (a,b):
        ImageDraw.Draw(im).ellipse((cx-13,cy-13,cx+13,cy+13),outline=color,width=4)
    return points[-1]
@lru_cache(1)
def fall_frames():
    from course_render import Motion,source
    path,total,_=source('7.2',dict(asset=18))
    video=Motion(path,total)
    try:
        # End on frame 112, before the first call to Chase in the UE take.
        return [video.get(f).crop((310,150,1810,1050)).resize((460,276),Image.Resampling.BILINEAR)
                for f in range(20,113)]
    finally:video.video.close()
# Lesson 7.2. The script binds scenes 8, 9 and 17 to stills and walk_cut may
# not remap them, so the real UE take is pasted here with the crop of
# force_view (the top 166 rows hold the HUD of a later lesson). Sketches on a
# frozen frame are labelled 설명도. They are not measurements.
_take72=[]
@lru_cache(6)
def meadow_frame(f):
    from course_render import Motion,source
    if not _take72:
        path,total,_=source('7.2',dict(asset=18));_take72.append(Motion(path,total))
    return _take72[0].get(f)
@lru_cache(1)
def meadow_inset():
    return meadow_frame(112).crop((420,330,1560,970)).resize((520,292),Image.Resampling.LANCZOS)
# Lesson 7.1 scene 4 is bound to a still, so the walking parts of the real UE
# take are pasted here with the crop of jump_view: frames 28-128, from standing
# on the disc to walking past it. Edge heights are measured at x = 1120.
_take71=[]
@lru_cache(40)
def disc_frame(f):
    from course_render import Motion,source
    if not _take71:
        path,total,_=source('7.1',dict(asset=7));_take71.append(Motion(path,total))
    return _take71[0].get(f)
def disc(t,j,im):
    dt=t-_base['times'][j]
    # Native speed only: one take frame per 1/60 s, then hold the last frame.
    f=28 if j==0 else 128 if j==2 else min(128,28+max(0,round(t*60)-round(_base['times'][1]*60)))
    im.paste(disc_frame(f),(0,EDGE-H))
    if j==2:
        if dt>.32:marker(im,(872,196,1050,622))
        return move((1300,734),(1010,540),ramp(dt,.02,.56))
    if 28<f<128:return None
    y=(574 if j==0 else 878)+EDGE-H
    if dt>.32:marker(im,(600,y-34,1320,y+66))
    return 1300,y+22
def tag(im,cx,cy,word,col,size=36):
    half=round(font(size).getlength(word)/2)+22;high=round(size*.94)
    box(im,(cx-half,cy-high,cx+half,cy+high),'#102427',9)
    tx(im,(cx,cy),word,size,col,'mm')
def shaft(im,a,b,col,q=1,w=8):
    x,y=a;u=x+(b[0]-x)*q;v=y+(b[1]-y)*q
    if math.dist(a,(u,v))<12:return
    s=math.atan2(v-y,u-x);h=3*w
    head=[(u-h*math.cos(s+k),v-h*math.sin(s+k)) for k in (-.62,.62)]
    for ink,stroke in [('#12202A',w+7),(col,w)]:
        ln(im,[(x,y),(u,v)],ink,stroke)
        ln(im,[head[0],(u,v),head[1]],ink,stroke)
def dashes(im,pts,col,w=4):
    for ink,stroke in [('#12202A',w+5),(col,w)]:
        for a,b in list(zip(pts,pts[1:]))[::2]:ln(im,[a,b],ink,stroke)
def meadow(n,t,j,im,xy):
    ts=_base['times'];dt=t-ts[j];cue=[c[0]/60 for c in _row['cues']]
    D=ImageDraw.Draw(im)
    def spot(x,y,r=10,fill=ivory):D.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline='#12202A',width=3)
    if n in (8,9,17):
        # 8 and 17: the take at its own speed. 17 starts on the cue about the ball coming close, then holds.
        f={8:30+round(60*max(0,min(82/60,t-.85))),9:112,17:113+round(60*max(0,min(92/60,t-2.05)))}[n]
        im.paste(meadow_frame(f),(0,EDGE-H))
    x,y=1232,506
    if n==8:
        if j==1:
            q=ramp(dt,.1,.6)
            for ink,w in [('#12202A',13),(GOLD,6)]:
                ln(im,[(x,y),(x,y+round(120*q))],ink,w)
                if q>.95:ln(im,[(x-48,y+120),(x+48,y+120)],ink,w)
            spot(x,y)
            if q>.95:
                tag(im,x+96,y+60,'반지름',GOLD);tag(im,x,y-62,'구의 중심',ivory,30)
            return move((x+90,y+250),(x+26,y+134),ramp(dt,.02,.56))
        if j==2:
            if dt>.32:marker(im,(596,284,706,792))
            pts=[(1100-22*i,y) for i in range(18)]
            dashes(im,pts[:max(2,round(18*ramp(dt,.2,.9)))],ivory,5)
            if dt>.9:tag(im,913,y-62,'어느 쪽?',ivory)
            return move((x+26,y+134),(671,665),ramp(dt,.02,.56))
        return None
    if n==9:
        g=ramp(t,cue[1],cue[1]+.5) if j==0 else 1
        if j==0 and dt>.32:marker(im,(1106,381,1358,632))
        if j<2 and g>.03:
            shaft(im,(x,y),(x,y+237),GOLD,g)
            if g>.92:tag(im,x,y+284,'중력',GOLD)
        if j:
            q=ramp(t-ts[1],.1,.7)
            shaft(im,(x,y),(704,533),GREEN,q)
            if q>.92 and j==1:tag(im,x-270,y-58,'캐릭터 쪽',GREEN)
        if j==2:
            if dt>.25:
                for ink,w in [('#12202A',8),(ivory,3)]:ln(im,[(x,y),(x,y-176)],ink,w)
                tag(im,x,y-206,'구의 위치',ivory,32)
            if dt>.95:
                for ink,w in [('#12202A',8),(ivory,3)]:ln(im,[(650,535),(512,535)],ink,w)
                tag(im,384,535,'플레이어 위치',ivory,32);spot(650,535)
        spot(x,y)
        return aim((1106,381,1358,632)) if j==0 else None
    if n==17:
        if not j:return None
        # No take holds the sidestep. Freeze the approach and explain it in plan view.
        box(im,(1296,176,1884,664),'#0E2125',6,GREEN,2)
        tx(im,(1590,214),'설명도  ·  위에서 본 모습',27,GREEN,'mm')
        B=(1790,330);s=ramp(t-ts[1],.5,1.3);P=(1400,330+230*s)
        D.ellipse((1380,310,1420,350),outline='#8FA3AB',width=3)
        tx(im,(1400,284),'처음 위치',24,'#B6C3C8','mm')
        a=math.atan2(P[1]-B[1],P[0]-B[0])
        shaft(im,B,(B[0]+170*math.cos(a),B[1]+170*math.sin(a)),GREEN,1,6)
        shaft(im,B,(B[0]-170,B[1]),GOLD,1,6)
        tx(im,(1690,284),'굴러오던 속도',26,GOLD,'mm')
        if s>.95:
            tx(im,(1752,426),'미는 힘',26,GREEN,'mm');tx(im,(1400,606),'비킨 위치',26,ivory,'mm')
        if j>=2:
            q=ramp(t-ts[2],.1,1.6)
            curve=[((1-v)**2*B[0]+2*v*(1-v)*1560+v*v*1425,(1-v)**2*B[1]+2*v*(1-v)*332+v*v*540) for v in [i/40 for i in range(41)]]
            dashes(im,curve[:max(2,round(41*q))],ivory,4)
            if q>.95:tx(im,(1545,520),'휘는 경로',26,ivory,'mm')
        spot(P[0],P[1],20);spot(B[0],B[1],26,'#D8452F')
        if j==3 and dt>.32:marker(im,(1596,258,1826,356))
        return None
    if n==12 and t>.3:
        # The arrow the narration asks the learner to imagine, on the landed frame.
        box(im,(1322,566,1866,882),'#0E2125',6,GREEN,2)
        im.paste(meadow_inset(),(1334,578))
        shaft(im,(1704,734),(1468,745),GREEN,ramp(t,.6,1.9),6)
        tag(im,1704,652,'구',ivory,24);tag(im,1439,606,'플레이어',ivory,24)
        box(im,(1690,834,1854,870),'#102427',0);tx(im,(1846,852),'UE 실습 재현',22,GREEN,'rm')
    if n==13 and j:tag(im,1600,330,'×  곱하기 노드',GOLD)
    if n==18 and t>cue[1]:
        q=ramp(t,cue[2],cue[2]+2.2)
        box(im,(1140,430,1884,790),'#0E2125',6,GREEN,2)
        tx(im,(1512,470),'설명도  ·  같은 속도로 출발한 두 공',26,GREEN,'mm')
        for i,(word,d,col) in enumerate([('Linear Damping 낮음',.7,GOLD),('Linear Damping 높음',2.3,GREEN)]):
            tx(im,(1170,560+100*i),word,27,ivory)
            shaft(im,(1480,560+100*i),(1480+370*math.exp(-d*q),560+100*i),col,1,6)
        tx(im,(1512,748),'화살표 길이는 남은 이동 속도',24,'#B6C3C8','mm')
    return xy

# Lesson 7.3. The node graphs are laid out from the real nodes of the captures:
# larger, a node or wire arrives on its sentence, and no wire crosses a label.
# NODE73: capture, crop, output and input pins (x, y from the node's corner).
NODE73={
'hit':('7.3-02',(42,48,232,229),dict(out=(169,42,'x'),me=(167,73,'o'),other=(167,103,'o'))),
'branch':('7.3-05',(791,46,969,139),dict(run=(19,42,'x'),cond=(19,73,'b'),true=(159,42,'x'))),
'hide':('7.3-19',(612,48,826,188),dict(run=(20,57,'x'),target=(19,88,'o'),out=(194,57,'x'))),
'solid':('7.3-06',(423,48,660,202),dict(run=(19,57,'x'),target=(19,88,'o'))),
'equal':('7.3-04',(489,282,636,341),dict(a=(19,15,'o'),b=(19,42,'o'),out=(124,29,'b'))),
'player':('7.3-04',(42,323,297,387),dict(out=(232,41,'o'))),
'begin':('7.3-19',(42,48,283,169),dict(out=(221,42,'x'),me=(218,73,'o'))),
'end':('7.3-19',(42,258,272,379),dict(out=(210,42,'x'),me=(207,73,'o'))),
'begin2':('7.3-19',(42,468,290,588),dict(out=(228,42,'x'),me=(225,73,'o'))),
'end2':('7.3-19',(42,678,279,798),dict(out=(217,42,'x'),me=(214,73,'o'))),
}
PIN73={'x':'#F4F7F5','o':'#00A8F0','b':'#A00808'}
# w, h; nodes (first step, name, x, y); wires (step, delay, seconds, node.pin,
# node.pin, bends); on: step in which a check box is ticked (never: absent);
# mark: focus of a step in the same units; red: red frames from a step on.
GRAPH73={
3:dict(w=190,h=181,nodes=[(3,'hit',0,0)],mark={3:(0,0,190,35)}),
5:dict(w=190,h=181,nodes=[(0,'hit',0,0)],mark={0:(78,60,228,86),1:(78,90,228,116)}),
6:dict(w=577,h=294,nodes=[(0,'hit',0,0),(0,'equal',430,130),(1,'player',0,230)],
  wires=[(0,.5,1.7,'0.other','1.a'),(1,1.1,1.5,'2.out','1.b')],mark={0:(82,90,212,116),1:(0,230,255,254),2:(520,143,600,175)}),
7:dict(w=214,h=140,nodes=[(0,'hide',0,0)],on={0:2},mark={0:(0,0,214,38),1:(8,107,204,133),2:(8,107,204,133)}),
8:dict(w=934,h=330,nodes=[(0,'hit',0,32),(0,'branch',470,0),(0,'hide',720,22),(0,'player',0,266),(0,'equal',300,215)],on={2:0},
  wires=[(-1,0,0,'0.other','4.a'),(-1,0,0,'3.out','4.b'),(0,.9,1.5,'4.out','1.cond'),(1,.1,1.5,'0.out','1.run'),(2,.1,1.1,'1.true','2.run'),(3,.1,1.6,'0.me','2.target')],
  mark={0:(478,60,556,86),1:(478,29,556,55),2:(592,29,650,55),3:(727,97,840,123)}),
10:dict(w=557,h=154,nodes=[(0,'hide',0,0),(0,'solid',320,0)],on={0:0},stubs=('0.run','0.target'),mark={0:(320,0,557,38),1:(328,105,518,147),2:(8,107,204,133),3:(328,105,518,147)}),
11:dict(w=1257,h=330,nodes=[(0,'hit',0,32),(0,'branch',470,0),(0,'hide',720,22),(0,'player',0,266),(0,'equal',300,215),(0,'solid',1020,22)],on={2:0},
  wires=[(-1,0,0,'0.other','4.a'),(-1,0,0,'3.out','4.b'),(-1,0,0,'4.out','1.cond'),(-1,0,0,'0.out','1.run'),(-1,0,0,'1.true','2.run'),(-1,0,0,'0.me','2.target'),
         (0,.5,1.4,'2.out','5.run'),(1,.6,2.3,'0.me','5.target',(400,178),(930,178))],
  mark={0:(900,66,945,92),1:(80,92,212,118),2:(1027,97,1140,123)}),
15:dict(w=241,h=286,nodes=[(1,'begin',0,0),(1,'end',0,165)],mark={2:(0,0,241,35),3:(0,165,230,200)}),
16:dict(w=614,h=305,nodes=[(0,'begin',0,0),(0,'hide',400,0),(0,'end',0,165)],on={1:1},
  wires=[(0,.1,1.2,'0.out','1.run'),(0,1.4,1.4,'0.me','1.target')],mark={0:(104,60,272,86),1:(408,107,604,133),2:(136,90,272,116)}),
17:dict(w=614,h=305,nodes=[(0,'begin',0,0),(0,'hide',400,0),(0,'end',0,165),(0,'hide',400,165)],on={1:0},
  wires=[(-1,0,0,'0.out','1.run'),(-1,0,0,'0.me','1.target'),(0,.3,.9,'2.out','3.run'),(0,1.3,.9,'2.me','3.target')],
  mark={0:(400,165,614,203),1:(408,272,604,298),3:(398,102,608,138),4:(398,267,608,303)},
  red=(2,(405,105,534,135),(405,270,534,300))),
22:dict(w=1264,h=305,nodes=[(0,'begin',0,0),(0,'hide',390,0),(0,'end',0,165),(0,'hide',390,165),(0,'begin2',660,0),(0,'hide',1050,0),(0,'end2',660,165),(0,'hide',1050,165)],on={1:0,5:0},
  wires=[(-1,0,0,a,b) for i in (0,2,4,6) for a,b in ((f'{i}.out',f'{i+1}.run'),(f'{i}.me',f'{i+1}.target'))],
  mark={0:(0,0,365,286),1:(660,0,1025,286),2:(660,0,908,35),3:(770,60,960,86)}),
}
@lru_cache(16)
def node73(name):
    stem,crop,pins=NODE73[name]
    im=get(stem+'.png').crop(crop);d=ImageDraw.Draw(im)
    if name=='solid':
        # Lift the wiki's red frame off the row. The body is one flat gradient.
        for y in range(98,154):
            for x in range(0,206):
                r,g,b=im.getpixel((x,y))
                if r>19 and r>1.3*g and not (12<=x<=32 and 119<=y<=135):im.putpixel((x,y),im.getpixel((212,y)))
    for x,y,kind in pins.values():
        # Every pin and its stub is redrawn, open or connected.
        left=x<40;d.rectangle((1 if left else x-7,y-7,x+8 if left else im.width-3,y+7),fill=im.getpixel((x,y+12)))
    # The captures replaced the icons with white squares except in 05 and 14.
    icon={'hit':('7.3-05',50,49),'player':('7.3-05',81,323),'hide':('7.3-14',546,50),'solid':('7.3-14',546,50)}.get(name,('7.3-14',50,50) if name[:3] in ('beg','end') else None)
    if icon and icon[1]:
        stem,x,y=icon;im.paste(get(stem+'.png').crop((x-1,y-1,x+19,y+18)),(9,3))
    return im
def place73(n):
    g=GRAPH73[n];f=min(2.6,1800/g['w'],690/g['h'])
    return f,(W-f*g['w'])/2,152+(758-f*g['h'])/2
def pin73(n,ref):
    i,p=ref.split('.');_,name,x,y=GRAPH73[n]['nodes'][int(i)]
    a,b,kind=NODE73[name][2][p];return x+a,y+b,kind
def path73(n,wire):
    a,b=pin73(n,wire[3]),pin73(n,wire[4]);stops=[a[:2],*wire[5:],b[:2]];pts=[]
    for (x,y),(u,v) in zip(stops,stops[1:]):
        h=max(24,abs(u-x)*.48)
        pts+=[((1-q)**3*x+3*(1-q)**2*q*(x+h)+3*(1-q)*q*q*(u-h)+q**3*u,y+(v-y)*q*q*(3-2*q)) for q in [i/48 for i in range(49)]]
    f,ox,oy=place73(n);return [(ox+x*f,oy+y*f) for x,y in pts],PIN73[a[2]]
def strand(im,pts,col,w):
    # Antialiased line on its own bounding box.
    a,b=[int(min(p[i] for p in pts))-12 for i in (0,1)];c,d=[int(max(p[i] for p in pts))+12 for i in (0,1)]
    m=Image.new('L',(2*(c-a),2*(d-b)),0)
    ImageDraw.Draw(m).line([(2*(x-a),2*(y-b)) for x,y in pts],fill=255,width=round(2*w),joint='curve')
    im.paste(col,(a,b,c,d),m.resize((c-a,d-b),Image.Resampling.BOX))
def dot73(im,x,y,kind,f,full):
    s=3;r=round(9*f);m=Image.new('RGBA',(2*r*s,2*r*s),(0,0,0,0));d=ImageDraw.Draw(m);k=f*s;c=r*s
    col=PIN73[kind];dark='#0F120F'
    if kind=='x':
        p=[(c+i*k,c+j*k) for i,j in ((-5,-6),(0,-6),(6,0),(0,6),(-5,6))]
        d.polygon(p,fill=col if full else dark);d.line(p+p[:2],fill=col,width=round(1.4*k),joint='curve')
    else:
        d.polygon([(c+5*k,c-3*k),(c+8*k,c),(c+5*k,c+3*k)],fill=col)
        d.ellipse((c-5.5*k,c-5.5*k,c+5.5*k,c+5.5*k),fill=col if full else dark,outline=col,width=round(1.8*k))
    m=m.resize((2*r,2*r),Image.Resampling.LANCZOS);im.paste(m,(round(x)-r,round(y)-r),m)
def graph73(n,idx):
    g=GRAPH73[n];f,ox,oy=place73(n);im=backdrop('7.3','graph').copy()
    at=lambda x,y:(round(ox+x*f),round(oy+y*f))
    for i,(first_step,name,x,y) in enumerate(g['nodes']):
        if idx<first_step:continue
        p=node73(name).copy();pins=NODE73[name][2]
        wired={w[j] for w in g.get('wires',()) for j in (3,4)}|set(g.get('stubs',()))
        if name=='hide':
            box=(103,111,121,129);tick=g.get('on',{}).get(i,99)<=idx
            p.paste(get('7.3-14.png').crop((638,157,656,175) if tick else (638,367,656,385)),box[:2])
        if name in ('hide','solid') and f'{i}.target' not in wired:p.paste(get('7.3-02.png').crop((615,129,648,149)),(74,78))
        q=p.resize((round(p.width*f),round(p.height*f)),Image.Resampling.LANCZOS)
        m=Image.new('L',(q.width*2,q.height*2),0);ImageDraw.Draw(m).rounded_rectangle((2,2,m.width-3,m.height-3),round(12*f),fill=255)
        im.paste(q,at(x,y),m.resize(q.size))
        for pin,(a,b,kind) in pins.items():dot73(im,*at(x+a,y+b),kind,f,False)
    for w in g.get('wires',()):
        if w[0]<idx:wire73(im,n,w,1)
    for ref in g.get('stubs',()):
        # The rest of the wire from an earlier scene, leaving the picture on the left.
        x,y,kind=pin73(n,ref);x,y=at(x,y)
        strand(im,[(20,y),(x,y)],PIN73[kind],max(3,(2.6 if kind=='x' else 2)*f));dot73(im,x,y,kind,f,True)
    if 'red' in g and idx>=g['red'][0]:
        for r in g['red'][1:]:ImageDraw.Draw(im).rounded_rectangle((*at(*r[:2]),*at(*r[2:])),5,outline='#FF2D2D',width=5)
    r=g.get('mark',{}).get(idx)
    return im,(*at(*r[:2]),*at(*r[2:])) if r else None
def wire73(im,n,w,q):
    f=place73(n)[0];pts,col=path73(n,w);k=max(2,round(len(pts)*q))
    strand(im,pts[:k],col,max(3,(2.6 if col==PIN73['x'] else 2)*f))
    dot73(im,*pts[0],pin73(n,w[3])[2],f,True)
    if q>=1:dot73(im,*pts[-1],pin73(n,w[4])[2],f,True)
    return pts[k-1]
def lesson73(n,t,j,im,xy):
    dt=t-_base['times'][j]
    if n==4:
        # The falling ball of the 7.2 take, at its own speed, from the cue about the ground.
        fall=_row['cues'][2][0]
        im.paste(meadow_frame(30+max(0,min(82,round(t*60)-fall))),(0,EDGE-H))
        if j==0:
            tag(im,1197,320,'공중에 있는 구',ivory,30)
        if j>=1 and t>fall/60+.75:
            for ink,w in [('#12202A',13),(GOLD,6)]:ln(im,[(1142,626),(1322,626)],ink,w)
            tag(im,1232,692,'바닥과 부딪힘  =  Hit',GOLD)
        if j==2:
            if dt>.32:marker(im,(596,284,706,792))
            tag(im,651,240,'아직 닿지 않은 플레이어',ivory,30)
            return move((1330,760),(720,700),ramp(dt,.02,.56))
        return None
    if (n,j)==(14,2):return move(aim(_base[1][1]),(1448,310),ramp(dt,.02,.56))  # beside the row
    if n not in GRAPH73 or (n==3 and j<2):return xy
    if (n,j) in ((3,2),(15,0)):
        who='Sphere' if n==3 else 'Cone'
        start=8.32-_base['times'][j] if n==3 else .15
        words=['우클릭',f'Add Event for {who}','Collision','Add On Actor Hit' if n==3 else 'Add On Actor Begin / End Overlap']
        for i,word in enumerate(words):
            q=start+.45*i
            if dt<q:break
            y=270+150*i;tag(im,960,y,word,GREEN if i==3 else ivory,38)
            if i:shaft(im,(960,y-108),(960,y-44),GOLD,1,6)
        return None
    for w in GRAPH73[n].get('wires',()):
        if w[0]==j and dt>w[1]:
            q=ramp(dt,w[1],w[1]+w[2]);tip=wire73(im,n,w,q)
            if q<1:xy=tuple(map(round,tip))
    return xy

# 6.2. Part of a real capture in the staging of the scene's own capture
# (six.EARLIER), so that a node arrives on the sentence that adds it.
def ball_stage(n,idx,own,focus):
    name,boxes=six.EARLIER[n,idx]
    pic=get(name)
    if boxes is None:
        ok=focus and 0<=focus[0]<focus[2]<=pic.width and 0<=focus[1]<focus[3]<=pic.height
        return stage('6.2',n,pic,focus if ok else None,n not in GRAPHS['6.2'] and n not in DOCK['6.2'])
    a,b,c,_=stage('6.2',n,own,(0,0,*own.size))[1]
    f=(c-a)/own.width
    im=backdrop('6.2','graph').copy()
    for box in boxes:
        p=pic.crop(box);w,h=round(p.width*f),round(p.height*f)
        mask=Image.new('L',(w,h),255);m=ImageDraw.Draw(mask)
        for i in range(min(21,h//5,w//5)):m.rectangle((i,i,w-1-i,h-1-i),outline=min(255,13*i))
        im.paste(p.resize((w,h),Image.Resampling.LANCZOS),(a+round(box[0]*f),b+round(box[1]*f)),mask)
    ok=focus and focus[0]<focus[2] and focus[1]<focus[3]
    return im,scale(focus,f,a,b) if ok else None
# 6.2 result scenes play frames of the verified UE takes inside a still scene,
# always in one framing (BALL_OFF). The first camera is 200 cm above the floor
# with f=960 px, and the floor tiles are 100 cm. The marked tile is the one the
# shadow starts on: 500..600 cm ahead of that camera and 0..100 cm to its left.
BALL_OFF=-120
_ball={}
def ball_take(stem,f,lane=0):
    if (stem,lane) not in _ball:
        from course_render import Motion
        path=CLIPS/(stem+'.mp4');proof=read(path.with_suffix('.json'))
        assert proof['sha256']==sha(path) and proof['nativeSize']==[1920,1080]
        _ball[stem,lane]=Motion(path,proof['sourceFrames'])
    return _ball[stem,lane].get(f)
def ball_view(im,pic,x=0,part=(0,W)):
    im.paste(pic.crop((part[0],-BALL_OFF,part[1],EDGE-BALL_OFF)),(x,0))
def ball_tile(im,cx=0,cy=0,q=1.,dx=0):
    # cx, cy: how far the camera has moved forward and to the right (cm).
    pts=[(960+960*(y-cy)/(x-cx)+dx,540+192000/(x-cx)+BALL_OFF) for x,y in ((600,-100),(600,0),(500,0),(500,-100),(600,-100))]
    out=[pts[0]];left=q*sum(math.dist(a,b) for a,b in zip(pts,pts[1:]))
    for a,b in zip(pts,pts[1:]):
        d=math.dist(a,b)
        if left<d:
            out.append((a[0]+(b[0]-a[0])*left/d,a[1]+(b[1]-a[1])*left/d));break
        out.append(b);left-=d
    if q>.02:
        for ink,w in [('#172026',10),(GOLD,5)]:ln(im,out,ink,w)
def ball_gap(im,far,dx=0):
    # From where the shadow started to where it is, far cm from the camera.
    a=(935+dx,880+BALL_OFF);b=(960-14112/(far+65)+dx,540+192000/(far+65)+BALL_OFF)
    if math.dist(a,b)<26:return
    for ink,w in [('#12202A',11),(GREEN,5)]:
        ln(im,[a,b],ink,w)
        ImageDraw.Draw(im).ellipse((b[0]-9,b[1]-9,b[0]+9,b[1]+9),fill=ink)
def ball_chip(im,x,y,text,col=ivory):
    w=round(font(30).getlength(text))+48
    box(im,(x,y,x+w,y+60),'#102427',9);tx(im,(x+w//2,y+30),text,30,col,'mm')
def ball_live(n,t,j,im,xy):
    dt=t-_base['times'][j]
    if n==9:
        # Compile, then Play, on the toolbar of the reconstructed window.
        if j!=1:return xy
        r=(170,92,292,138) if dt<1.5 else (1218,92,1280,138)
        marker(im,r);return aim(r)
    if n==4:return move((600,520),(1190,430),ramp(dt,.05,.6)) if j==0 else xy
    if n==7:
        if j:return xy
        # The Outliner of the level editor, down to the Sphere row (6.4-03).
        crop=snap('6.4',3).crop((4,100,298,431));x,y,w,h=506,208,500,563
        box(im,(x-6,y-46,x+w+6,y+h+8),'#0A0D10',4,'#66737B',2)
        tx(im,(x+6,y-23),'Level Editor',25,GREEN)
        im.paste(crop.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        if dt>.32:marker(im,(x+92,y+531,x+226,y+561))
        return drag(im,(x+76,y+546),(401,729),ramp(dt,.9,2.25),ivory)
    if n==24:
        if j!=1:return xy
        # The variable row as it looks once it exists (6.4-07).
        crop=snap('6.4',7).crop((0,330,195,384));x,y,w,h=318,486,468,130
        box(im,(x-6,y-6,x+w+6,y+h+6),'#0A0D10',4,'#66737B',2)
        im.paste(crop.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        if dt>.32:marker(im,(x+36,y+70,x+w-10,y+122),GREEN)
        return xy
    if n==22:
        if j==2:
            # Park the pointer beside the value instead of on its digits.
            r=_base[2][1];return move(aim(_base[1][1]),(r[2]+12,r[3]+2),ramp(dt,.02,.56))
        if j<3:return xy
        # One click turns the ball by one step of 10 degrees, however long it is held.
        on=dt>=.9;x,y=1540,754
        box(im,(980,606,1846,902),'#0E2125',6,GREEN,2)
        im.paste(ball_take('6.2-47',12 if on else 11).crop((660,594,1260,874)),(1240,614))
        tx(im,(1110,718),'UE 실습 재현',29,GREEN,'mm')
        tx(im,(1110,776),'꾹 누르는 동안',31,ivory,'mm')
        a=math.radians(10*on);d=ImageDraw.Draw(im)
        for col,w in [('#192426',10),(GOLD,4)]:
            d.ellipse((x-118,y-118,x+118,y+118),outline=col,width=w)
            ln(im,[(x+r*math.sin(a),y-r*math.cos(a)) for r in (74,136)],col,w+2)
        if dt>1.3:d.ellipse((x+22,y+18,x+62,y+58),outline=GOLD,width=4)
        pointer(im,(x+42,y+38),(dt-.9)/.4)
        return None
    if n==2:
        ball_view(im,ball_take('6.1-24',12))
        if j:ball_tile(im,q=ramp(t-_base['times'][1],.1,.9))
        if j==2 and dt>.32:marker(im,(865,639+BALL_OFF,1055,829+BALL_OFF))
        return None
    if n==10:
        # 0.54 of the recorded speed, so the ball travels for the whole scene.
        f=min(359,20+round(32.4*max(0,t-.3)));far=500+(f-20)*5/3
        ball_view(im,ball_take('6.1-24',f));ball_tile(im);ball_gap(im,far)
        if j==1 and dt>.32:
            r=47250/far;y=540+97000/far+BALL_OFF
            marker(im,tuple(map(round,(960-r,y-r,960+r,y+r))))
        return None
    if n==16:
        if j==1:return xy
        if j==0:
            ball_view(im,ball_take('6.1-24',20+round(6*max(0,t-.3))));ball_tile(im)
            return None
        # The same start and the same elapsed time at 10 and at 100 cm/s.
        for lane,(rate,word) in enumerate([(6,'속도 10'),(60,'속도 100')]):
            f=min(359,20+round(rate*dt));x=lane*970
            ball_view(im,ball_take('6.1-24',f,lane),x,(485,1435))
            ball_tile(im,dx=x-485);ball_gap(im,500+(f-20)*5/3,x-485)
            ball_chip(im,x+40,40,word,GOLD if lane else ivory)
        box(im,(950,0,970,EDGE),DARK,0)
        return None
    if n==31:
        # Three presses of Right, then three of Left: 10 cm of the camera each.
        k=sum(t>=a for a in (3.25,3.85,4.45))-sum(t>=a for a in (5.95,6.55,7.15))
        ball_view(im,ball_take('6.2-47',149+2*k));ball_tile(im,cy=10*k)
        x=960-960*10*k/500
        for ink,w in [('#172026',11),(GOLD,5)]:
            ln(im,[(960,300),(960,470)],ink,w);ln(im,[(960,814),(960,900)],ink,w)
        for ink,w in [('#172026',12),(GREEN,6)]:ln(im,[(x-37,493),(x,508),(x+37,493)],ink,w)
        if j==1:ball_chip(im,60,60,f'오른쪽 키   {k} / 3')
        if j==2:ball_chip(im,60,60,f'왼쪽 키   {3-k} / 3')
        if j==0 and t>1.7:pointer(im,(1330,330),(t-1.9)/.4)
        return None
    if n==32:
        # Ten presses of Up: 10 cm of the camera each, frames 349..367 of the take.
        k=sum(t>=1.0+.42*i for i in range(10))
        ball_view(im,ball_take('6.2-47',347+2*k));ball_tile(im,cx=10*k)
        ball_chip(im,60,60,f'위쪽 키   {k} / 10')
        return None
    return xy
def teaching(key,n,t,u,j,im,xy,src):
    D=ImageDraw.Draw(im)
    if key=='6.4' and (n,j) in six.PLAY64:return six.play64(n,j,t,_base['times'][j],im,marker,GREEN)
    if key=='7.4' and n in rounds.GRAPHS:
        xy=rounds.graph(n,_row,im,u,j,xy)
    if (key,n)==('7.1',4):return disc(t,j,im)
    if key=='7.3':return lesson73(n,t,j,im,xy)
    if (key,n,j)==('7.2',19,2):
        start=_row['cues'][2][0]
        q=max(0,min(1,(t*60-start)/max(1,_row['frames']-1-start)))
        preview=fall_frames()
        box(im,(949,628,1694,910),'#0E2125',6,GREEN,2)
        im.paste(preview[round(q*(len(preview)-1))],(1230,631))
        tx(im,(1089,735),'UE 실습 재현',29,GREEN,'mm')
        tx(im,(1089,793),'추적을 켜기 전',33,ivory,'mm')
        return None
    if key=='7.2' and n in (8,9,12,13,17,18):
        xy=meadow(n,t,j,im,xy)
        if n in (8,9,17):return xy
    if key=='6.1':
        dt=t-_base['times'][j]
        # A step that shows another capture fades in; first.REST keeps the pointer off text.
        if j and dt<.22 and ((n,j) in first.PICTURES or (n,j-1) in first.PICTURES):
            im.paste(Image.blend(_base[j-1][0],im,ramp(dt,0,.22)),(0,0))
        rest=lambda i:first.REST.get((n,i),aim(_base[i][1]))
        prev=rest(j-1) if j else _priorxy
        if (n,j) in first.REST or (j and (n,j-1) in first.REST):xy=move(prev,rest(j),ramp(dt,.02,.56))
        if n==4 and j==2:xy=drag(im,(681,336),(992,336),ramp(dt,.1,1.4),ivory)
        if (n,j) in ((25,1),(26,0)):
            # Drag a selection box around the real nodes. It goes away on mouse-up.
            a,b,c,d=(340,352,1490,720) if n==25 else (270,215,1585,800)
            q=ramp(dt,.3,1.7);x=round(a+(c-a)*q);y=round(b+(d-b)*q)
            if .3<dt<2.3:D.rectangle((a,b,x,y),outline=GREEN,width=3)
            xy=move(prev,(a,b),ramp(dt,.02,.3)) if dt<.3 else (x,y)
        if n==5 and 2.3<t<4.33:
            box(im,(78,41,591,187),'#141718',6,'#63686D',2)
            tx(im,(104,77),'File',27,ivory)
            box(im,(83,112,587,177),'#195B94',2)
            tx(im,(106,143),'New Level…',29)
            tx(im,(559,143),'Ctrl + N',24,ivory,'rm')
            xy=move((111,23),(265,146),ramp(t,2.5,3.3))
        if n==6 and t<2.3:
            im.paste(screen(snap(key,1),None)[0],(0,0))
            box(im,(508,367,1411,560),'#17191B',6,'#899296',2)
            tx(im,(542,416),'Save Current Level',28)
            box(im,(542,468,1153,532),'#101213',5,GREEN,2)
            tx(im,(560,497),'MyMap4'[:round(6*ramp(t,.26,1.46))]+'|',32)
            box(im,(1185,468,1375,532),'#136CA9',4)
            tx(im,(1280,497),'Save',27,ivory,'mm')
            xy=move((656,507),(1288,494),ramp(t,1.53,2.13))
        if n in (8,9,10,11,12):
            adding=(n,j) in first.PICTURES  # the actor of this scene is not in the level yet
            for i,actor in enumerate(['CameraActor','Sphere'][:(1 if n<10 else 2)-adding]):
                y=590+35*i
                box(im,(33,y,427,y+32),'#17446B' if i==(n>=10 and not adding) else '#1C1D1E',1)
                tx(im,(87,y+14),actor,21)
            if n in (8,10) and not adding:
                start=4.93 if n==8 else 2.21
                for idx,(off,v) in enumerate([(588,'200.0')] if n==8 else [(335,'500.0'),(587,'100.0')]):
                    a=start+idx*1.56;p=ramp(t,a,a+1.0)
                    x=653+round(off*1225/788)
                    if p<1:
                        box(im,(x,381,x+117,406),'#111111',1)
                        tx(im,(x+2,392),v[:round(len(v)*p)]+'|' if p else '0.0',17)
                    if 0<p<1:xy=(x+74,400)
            if n in (11,12) and (n==12 or u>.48):
                im.paste(snap(key,11).resize((495,278),Image.Resampling.LANCZOS),(528,548))
                box(im,(528,548,1023,826),None,0,'#929DA3',2)
                tx(im,(556,580),'CameraActor   /   결과 미리 보기',22,'#0B1219')
        if n==17 and t<3.42:
            im.paste(backdrop(key,'graph'),(0,0))
            a=snap(key,13).crop((0,0,260,150))
            im.paste(a.resize((421,243),Image.Resampling.LANCZOS),(393,193))
            xy=move((680,335),(1018,334),ramp(t,.22,.9))
            if t>.92:
                box(im,(987,303,1535,442),'#131516',6,'#606665',2)
                tx(im,(1010,340),'Print String'[:round(ramp(t,1.45,2.65)*12)]+'|',30,ivory)
                if t>1.95:
                    box(im,(991,378,1531,437),'#166599',1)
                    tx(im,(1014,406),'Print String',29)
                xy=move((1018,334),(1208,401),ramp(t,2.72,3.26))
        if n==18:
            # Replace only the editable text field, aligned to the real node.
            box(im,(1024,398,1268,426),'#121313',0)
            v='Hello' if u<.39 else 'This is Sample Message!'[:round(23*ramp(u,.42,.72))]
            if u<.72:tx(im,(1028,412),v+'|',19)
            else:tx(im,(1028,412),v,19)
        if n==19 and u<.36:
            # Before mouse-up the wire has no destination.
            patch=snap(key,18).crop((199,69,336,108))
            im.paste(patch.resize((231,65)),(710,302))
            xy=drag(im,(681,335),(976,335),ramp(u,.065,.298),ivory)
        if n==22:
            # The message appears twice only after a restart. The underlying
            # stationary sphere frame is the actual no-message comparison.
            elapsed=(t-1.85 if t<6.98 else t-8.47)
            if elapsed<0 or elapsed>=2:
                im.paste(snap(key,11).resize((W,H),Image.Resampling.LANCZOS),(0,0))
                xy=None
    if key=='6.2' and n in (2,4,7,9,10,16,22,24,31,32):return ball_live(n,t,j,im,xy)
    if key=='6.2' and n==8 and u<.73:
        a,b=(((145,88),(469,103)) if j==0 else ((190,264),(469,134)))
        xy=drag(im,scale((*a,),1.93,156,218),scale((*b,),1.93,156,218),
                ramp(u,.05,.30) if j==0 else ramp(u,.37,.62),ivory if j==0 else '#34BBFE')
    if key=='5.4' and n in (13,17,19,20,21,24,28,30,32):
        # The old graph line geometry was tied to the smaller viewport.
        # Redraw the teacher's gesture after transforming the real endpoints.
        if n==13:
            s=min(2.24,1800/src.width,715/src.height)
            x=(W-round(src.width*s))//2;y=152+(758-round(src.height*s))//2
            a,b,c,d=scale((206,92,312,151),s,x,y)
            xy=drag(im,(a,b),(c,d),ramp(u,.08,.48),GOLD)
    if key=='2.3' and n in props.ACTIVE:
        return props.paint(n,j,t,_row,im,xy,snap,marker,drag)
    if (key,n) in walk_traces.WORLD:return walk_traces.world(key,n,im,j,xy,u,src)
    return walk_traces.gesture(key,n,t,_row,im,src,xy)

@lru_cache(40)
def sizes(key):
    return len(lesson(key)['scenes'])
def synced(key,n,beats,scene):
    if key=='2.3' and n in props.BEATS:
        starts=props.beats(n,scene['_cues'])
        assert len(starts)==len(beats),(key,n,starts,beats)
        return starts
    if key=='7.4' and n in rounds.GRAPHS:
        starts=rounds.beat_times(n,dict(cues=scene['_cues']))
        assert len(starts)==len(beats)
        return starts
    cues=scene['_cues'];dur=scene['_duration'];times=[0]
    # Snap to the spoken mention rather than blindly dividing the footage.
    for i,(u,label,_,_) in enumerate(beats[1:],1):
        approx=u*dur
        hits=[]
        for t,ko,_ in cues[1:]:
            words=re.findall(r'[A-Za-z]{3,}|[가-힣]{2,}|[0-9]+',label)
            if any(x.lower() in ko.lower() for x in words) and abs(t/60-approx)<dur*.21:hits.append(t/60)
        start=min(hits,key=lambda t:abs(t-approx)) if hits else approx
        times.append(min(dur-(len(beats)-i)*.92,max(times[-1]+.94,start)))
    return times

def steps(*args):return 30
_row={};_base={};_prior=None;_priorxy=None;_final=None;_endxy=None
def begin(key,row,previous):
    global _row,_prior,_priorxy,_base
    _base={};_row=row
    _prior=None;_priorxy=None
    if previous:
        with Image.open(previous/'carry.png') as im:_prior=im.convert('RGB')
        _priorxy=read(previous/'carry.json')['pointer']
def end(work):
    assert _final is not None
    _final.save(work/'carry.png',compress_level=2)
    save(work/'carry.json',dict(pointer=_endxy,frame=_row['frames']-1))
def times(key,n,scene,row):
    # Render the cursor and pin animations at 30 fps, and the underlying native
    # motion at 60. Hold actual pixels while the audience reads the field.
    length=row['frames'];dur=length/60
    info={**scene,'_duration':dur,'_cues':row['cues']}
    beats=layout(key,n,info)
    end=length-1
    updates={0,end}
    for t in synced(key,n,beats,info):
        updates.update(range(max(0,round(t*60)-1),min(length,round(t*60)+68),2))
    if key=='6.1' and n in (5,6,8,10,11,14,16,17,18,19,22,25):
        for i,j in {5:[(2.2,4.4)],6:[(.1,2.4)],8:[(4.88,6.2)],10:[(2,5.1)],11:[(dur*.46,dur*.5)],14:[(1.23,1.45)],16:[(dur*.40,dur*.44)],17:[(.1,3.6)],18:[(dur*.36,dur*.73)],19:[(0,dur*.38)],22:[(1.85,1.93),(3.85,3.96),(8.47,8.58),(10.47,10.58)],25:[(.3,dur*.5)]}[n]:
            updates.update(range(round(i*60),min(length,round(j*60)),2))
    if key=='6.1' and n in first.MOTION:
        ts=synced(key,n,beats,info)
        for k,i,j in first.MOTION[n]:updates.update(range(round((ts[k]+i)*60),min(length,round((ts[k]+j)*60)),2))
    if (key,n) in [('6.2',8),('5.4',13)]:updates.update(range(0,length,2))
    if key=='6.2' and n in (7,9,10,16,22,31,32):updates.update(range(0,length,2))
    if (key,n)==('7.2',19):updates.update(range(row['cues'][2][0],length,2))
    if (key,n)==('7.1',4):updates.update(range(length))  # native motion of the UE take
    if (key,n)==('7.3',4):updates.update(range(length))  # native motion of the UE take
    if key=='7.3' and n in GRAPH73:updates.update(range(0,length,2))
    if key=='7.2' and n in (8,9,12,17,18):updates.update(range(0,length,2))
    if key=='6.4' and n in (22,23):updates.update(range(length))  # native motion of the UE take
    if key=='7.4' and n in rounds.GRAPHS:
        updates.update(range(row['cues'][2][0],length,2))
    if key=='2.3' and n in props.ACTIVE:
        updates.update(c[0] for c in row['cues'])
        if n in (13,15,19,20,25,33,36):updates.update(range(0,length,2))
    if (key,n) in walk_traces.WORLD:updates.update(range(0,length,2))
    for start,dt,_,_ in walk_traces.windows(key,n,row):
        updates.update(range(max(0,int(start*60)-1),min(length,math.ceil((start+dt)*60)+3),2))
    return updates
def render(key,n,scene,u,src,base=None):
    global _final,_endxy
    t=u*(_row['frames']-1)/60
    xy=None
    if scene['_total']:
        im=live(key,n,scene,u,src)
    else:
        if 'beats' not in _base:
            _base['beats']=layout(key,n,scene)
            _base['times']=synced(key,n,_base['beats'],scene)
        beats=_base['beats'];ts=_base['times']
        j=max(0,bisect.bisect_right(ts,t+.00001)-1)
        def view(i):
            if i not in _base:_base[i]=reveal(key,n,src,beats[i],i)
            return _base[i]
        img,r,title,note=view(j)
        im=img.copy();dt=max(0,t-ts[j])
        srcxy=aim(view(j-1)[1]) if j else _priorxy
        target=aim(r)
        if target is not None and srcxy is None:srcxy=(max(75,target[0]-158),min(865,target[1]+68))
        ease=ramp(dt,.02,.56);xy=move(srcxy,target,ease)
        if j and dt<.22 and (key,n,j) in {*six.REFERENCES,*seven.DETAILS}:
            im=Image.blend(view(j-1)[0],im,ramp(dt,0,.22))
        if r and dt>.32:marker(im,r)
        xy=teaching(key,n,t,u,j,im,xy,src)
        pointer(im,xy,(dt-.54)/.4)
        reconstruction=n in GRAPHS[key] or n in DOCK[key] or (key=='6.1' and n in (5,6,14,22)) or (key=='7.4' and n in rounds.GRAPHS)
        kind='화면 재구성' if reconstruction else '에디터 안내'
        if key=='2.3' and n in props.DIAGRAMS:kind='에디터 화면 · 설명도'
        kind=KIND[key].get(n,kind)
        if key=='6.4':kind=KIND[key].get((n,j),kind)  # one step shows another kind of screen
        if key=='6.2':kind=KIND[key].get((n,j),kind)
        if key in ('7.1','7.3'):kind=KIND[key].get((n,j),kind)
        if key=='7.4':kind=KIND[key].get((n,j),kind)
        footer(im,key,n,title,note,kind)
    if _prior is not None and t<.30:
        # Both sides use the same graph dock and the last actual cursor position.
        # Never obscure the first frames of a test run (event/score evidence).
        if not scene['_total']:
            im=Image.blend(_prior,im,ramp(t,0,.30))
    _final=im;_endxy=xy
    return im
