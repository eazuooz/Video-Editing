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
'6.1':[(4,'MyMap4','레벨을 시작할 때 문구 한 번 띄우기'),(13,'MyMap4','카메라 앞에 구 놓기'),(24,'MyMap4    /    EventGraph','시작 신호를 문구에 연결하기'),(30,'MyMap4    /    EventGraph','실행 직전에 멈춰 보기')],
'6.2':[(16,'MyMap4    /    EventGraph','같은 시간에 같은 거리만큼 옮기기'),(27,'MyMap4    /    Sphere','누르는 동안만 회전하기'),(34,'MyMap4    /    CameraActor','공은 그대로 두고 시점 옮기기')],
'6.3':[(9,'MyWidget1    /    Designer','카메라를 움직여도 글자 고정하기'),(15,'MyMap4    /    EventGraph','위젯을 만들어 화면에 붙이기'),(26,'MyWidget1    /    Graph','같은 자리에서 문장 바꾸기')],
'6.4':[(9,'MyMap4    /    Sphere','직접 공을 움직여 구역에 들어가기'),(29,'MyMap4    /    Trigger Box','들어가는 순간만 점수에 더하기')],
'7.1':[(7,'My3rdPerson','삼인칭으로 뛰어 보기'),(19,'My3rdPerson','걸을 수 있는 길 만들기'),(32,'My3rdPerson','길 입구에서 출발하기')],
'7.2':[(8,'My3rdPerson    /    Sphere','구가 바닥까지 떨어지게 하기'),(21,'My3rdPerson    /    EventGraph','구가 플레이어를 따라오게 하기')],
'7.3':[(12,'My3rdPerson    /    Hit','부딪힌 공을 통과하기'),(23,'My3rdPerson    /    Overlap','지나간 원뿔 다시 보이기')],
'7.4':[(18,'My3rdPerson','여러 구가 같은 규칙 나눠 쓰기'),(24,'My3rdPerson','끝나면 추적까지 멈추기'),(35,'MiniGameUI','시간과 개수 표시하기'),(48,'My3rdPerson','마지막 원뿔을 모아 게임 끝내기')],
'2.3':[(10,'Fab','연습할 가구 준비하기'),(23,'Level Editor','두 의자가 마주 보게 놓기'),(36,'Windows','친구에게 같은 방 건네기')],
'5.4':[(16,'MyTPP_BP1','첫걸음 재생하기'),(26,'MyTPP_BP1    /    AnimGraph','멈췄을 때 자세 바꾸기'),(40,'MyState1','걷고 다시 멈추는 조건 연결하기')]}
# Large canvases stay in the same dock. A pop-up never replaces the viewport.
GRAPHS={'6.1':{2,3,4,15,16,17,18,19,20,23,25,26,27,28,29,30},
'6.2':set(range(3,10))|set(range(11,16))|set(range(20,31))|{34},
'6.3':set(range(10,22))|{24,25},
'6.4':{3,4,5,11,12,13,14,16,17,18,19,20,21,26,27,28},
'7.1':set(),'7.2':{10,11,12,13,14,15,16,19},
'7.3':{3,4,5,6,7,8,10,11,15,16,17,22,23},
'7.4':set(range(3,18))|set(range(19,25))|set(range(27,33))|{34,36,38,39,40,41,42,43,47},
'5.4':{8,9,10,12,13,17,19,20,21,24,28,29,30,31,32,33,34,35,36,40},'2.3':set()}
# Dock small source captures over the retained editor for the current lesson.
DOCK={
'6.1':{i:2 for i in range(7,13)},'6.2':{18:19,19:'6.1-02'},
'6.3':{7:4,8:4},'6.4':{8:3,9:3},
'7.1':{5:2,6:2,11:11,14:16,15:16,16:16,20:29,21:29,23:32,26:38,28:41},
'7.2':{2:4,3:4,4:4,5:4,7:4,18:17,21:17},
'7.3':{14:10},'7.4':{25:26},'5.4':{2:19,4:19,6:2,7:2,14:18,27:37},'2.3':{3:36,30:32,32:34}}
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
            else:u=max(out[-1][0]+.15,c[min(len(c)-1,q)][0]/(scene['_duration']*60))
            hit=next((wh(r) for j,r in first.EXTRA.get(n,[]) if j==q),rect)
            out.append((min(u,.91),label,note,hit))
        overrides={
          5:[(61,1,97,29),rect],6:[(7,53,48,93),rect],
          7:[(308,75,477,122),(308,75,477,122),(307,137,480,172)],
          8:[(302,79,558,121),(560,85,718,121)],
          9:[(308,106,357,151),rect,rect],
          14:[(64,24,233,56),(205,102,342,129),(8,185,167,219)],
          15:[(35,43,200,107),(36,196,173,291),(35,43,200,107)],
          16:[(36,43,200,107),(160,67,196,108)],17:[(344,41,544,184),(165,74,381,103)],
          18:[(365,104,551,160)]*3,19:[(165,76,369,102),(346,110,544,155)],
          21:[(110,55,198,96),(9,54,44,96),(818,56,847,92)],
          23:[(455,251,506,300),(38,40,205,114)],
          30:[(39,45,205,110),(39,199,172,288)]}
        return [(*r[:3],overrides[n][min(i,len(overrides[n])-1)]) if n in overrides else r for i,r in enumerate(out)]
    if key.startswith('6'):
        return [(q,t,s,wh(rect)) for q,t,s,*rect in six.DATA[key][n][1:]]
    if key.startswith('7'):
        return [(q/100,t,s,rect) for q,t,s,*rect in seven.LESSONS[key][n][1:]]
    rows=(gaps.ROOM if key=='2.3' else gaps.ANIM)[n][1:]
    return [(q/100,t,s,r[0] if r else None) for q,t,s,*r in rows]

def reveal(key,n,src,beat,idx):
    _,title,note,focus=beat
    ident=key,n,idx
    other=False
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
        if key=='6.3' and name=='6.4-09.png':src=src.crop((0,0,1450,src.height))
    elif key.startswith('7'):
        if ident in seven.DETAILS:
            src=get(seven.DETAILS[ident]+'.png');other=True
        focus=tuple(round(a*b/1000) for a,b in zip(focus,src.size*2)) if len(focus)==4 else None
    if ident==('5.4',5,2):src=snap('5.4',3);focus=(23,146,383,202);other=True
    if key=='2.3' and n in (13,15) and idx:
        src=snap(key,18 if n==13 else 19);focus=(375,214,814,433);other=True
    if focus and not (0<=focus[0]<focus[2]<=src.width and 0<=focus[1]<focus[3]<=src.height):
        focus=None
    im,r=stage(key,n,src,focus,other)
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
        note='충돌을 끈 자리로 통과' if u<.45 else 'Tick에서 계속 힘을 주는지 확인'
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
        else:label='표시 종료';note='공의 움직임은 계속됩니다'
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
                    footer(graph,key,n,'Event Tick → Add Force','실행선 다시 연결','화면 재구성')
                    footer(im,key,n,'중력 방향','','UE 5.8  실습 재현')
                    return Image.blend(graph,im,ramp(f,31,36))
                label='중력 방향' if f<113 else 'Add Force'
                note='플레이어 위치 − 구 위치' if f>=113 else ''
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

def teaching(key,n,t,u,j,im,xy,src):
    D=ImageDraw.Draw(im)
    if key=='7.4' and n in rounds.GRAPHS:
        xy=rounds.graph(n,_row,im,u,j,xy)
    if (key,n,j)==('7.2',19,2):
        start=_row['cues'][2][0]
        q=max(0,min(1,(t*60-start)/max(1,_row['frames']-1-start)))
        preview=fall_frames()
        box(im,(949,628,1694,910),'#0E2125',6,GREEN,2)
        im.paste(preview[round(q*(len(preview)-1))],(1230,631))
        tx(im,(1089,735),'UE 실습 재현',29,GREEN,'mm')
        tx(im,(1089,793),'추적을 켜기 전',33,ivory,'mm')
        return None
    if key=='6.1':
        if n==5 and 1.2<t<4.1:
            box(im,(78,41,591,187),'#141718',6,'#63686D',2)
            tx(im,(104,77),'File',27,ivory)
            box(im,(83,112,587,177),'#195B94',2)
            tx(im,(106,143),'New Level…',29)
            tx(im,(559,143),'Ctrl + N',24,ivory,'rm')
            xy=move((111,23),(265,146),ramp(t,1.22,2))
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
            for i,actor in enumerate(['CameraActor','Sphere'][:1 if n<10 else 2]):
                y=590+35*i
                box(im,(33,y,427,y+32),'#17446B' if i==(n>=10) else '#1C1D1E',1)
                tx(im,(87,y+14),actor,21)
            if n in (8,10):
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
        if n==14 and t<1.3:
            im.paste(screen(snap(key,2),None)[0],(0,0))
            marker(im,(509,77,584,136));xy=(547,110)
        if n==16 and u<.42:
            im.paste(backdrop(key,'graph'),(0,0))
            img=snap(key,13)
            im.paste(img.resize((956,567),Image.Resampling.LANCZOS),(393,193))
            marker(im,(453,263,717,368))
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
            else:marker(im,(82,184,482,239))
        if n==25 and .04<u<.45:
            q=ramp(u,.04,.45);x=round(184+1444*q);y=round(235+560*q)
            D.rectangle((184,235,x,y),outline=GREEN,width=3);xy=(x,y)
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
        for i,j in {5:[(1.1,4.16)],6:[(.1,2.4)],8:[(4.88,6.2)],10:[(2,5.1)],11:[(dur*.46,dur*.5)],14:[(1.23,1.45)],16:[(dur*.40,dur*.44)],17:[(.1,3.6)],18:[(dur*.36,dur*.73)],19:[(0,dur*.38)],22:[(1.85,1.93),(3.85,3.96),(8.47,8.58),(10.47,10.58)],25:[(.3,dur*.5)]}[n]:
            updates.update(range(round(i*60),min(length,round(j*60)),2))
    if (key,n) in [('6.2',8),('5.4',13)]:updates.update(range(0,length,2))
    if (key,n)==('7.2',19):updates.update(range(row['cues'][2][0],length,2))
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
        footer(im,key,n,title,note,kind)
    if _prior is not None and t<.30:
        # Both sides use the same graph dock and the last actual cursor position.
        # Never obscure the first frames of a test run (event/score evidence).
        if not scene['_total']:
            im=Image.blend(_prior,im,ramp(t,0,.30))
    _final=im;_endxy=xy
    return im
