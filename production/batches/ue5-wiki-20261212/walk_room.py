"""Keep the editor visible. Teach placement, material swaps and packaging in context."""
from functools import lru_cache
from PIL import Image,ImageDraw
from opening import tx,box,ln,ramp,ivory,font
from visuals_gap import folder_icon
from math import hypot

GOLD, GREEN, DARK, SUB = '#FFDD71','#74E0BC','#10181F','#BCD0DE'
BLUE = '#59C9FF'
EXTRA = (11,13,18,24,25,26,27,32,35,36)
BEATS = {3:(3,),10:(1,3),13:(3,),15:(1,3),18:(2,),19:(4,),20:(2,3),
         21:(1,2),22:(1,2),23:(1,3),25:(2,3),26:(2,3),27:(2,4),
         29:(2,3),30:(3,4),31:(1,3),32:(2,3),33:(1,3,5),34:(1,3),35:(2,3),36:(2,3)}
ACTIVE = set(BEATS) | {1,2,14,28}
# The capture is 1280 x 720 at 1.5x. A step without a focus rect pans it up by 66 px,
# a step whose rect sits in the upper part shows it from the very top (menu bar visible).
PAN = 66
DIAGRAMS = {3,10,13,15,18,19,20,21,22,23,25,26,27,29,30,31,32,33,34,35,36}


def beats(n,cues):
    return [0]+[cues[j][0]/60 for j in BEATS[n]]


def tag(im,x,y,s,color=ivory,sz=32):
    tx(im,(x,y),s,sz,color,'mm')


def panel(im,x,y,w,h):
    box(im,(x,y,x+w,y+h),DARK,8,'#52616B',2)


def arrow_line(im,a,b,t,c=GOLD):
    if t<=0:return
    p=tuple(round(x+t*(y-x)) for x,y in zip(a,b))
    if p==a:return
    dx,dy = p[0]-a[0],p[1]-a[1]
    length=hypot(dx,dy)
    dx,dy=dx/length,dy/length
    for shade,size,width in [(DARK,35,17),(c,29,9)]:
        s=min(length*.57,size)
        tip=(p[0]-dx*s*.83,p[1]-dy*s*.83)
        ln(im,[a,tip],shade,width)
        pts=[p]+[(p[0]-dx*s+h*dy*s*.66,p[1]-dy*s-h*dx*s*.66) for h in (-1,1)]
        ImageDraw.Draw(im).polygon(pts,fill=shade)


@lru_cache(12)
def cut(snap,k,rect,size):
    return snap('2.3',k).crop(rect).resize(size,Image.Resampling.LANCZOS)


def package(im,n,j,pos,snap,marker):
    # Preserve the editor on the left. The right side is a diagram, not
    # evidence of a packaged build or a recording of the resulting game.
    if n==34 and j==0:
        marker(im,(735,405,1230,653))
        return
    if n==35 and j==1:
        panel(im,1309,102,571,704)
        tx(im,(1348,166),'다른 방이 열렸다면',38,GOLD)
        tx(im,(1348,244),'Maps & Modes',33,ivory)
        im.paste(cut(snap,32,(291,313,955,493),(499,135)),(1345,309))
        marker(im,(1354,392,1834,438),GREEN)
        tx(im,(1348,537),'Game Default Map',40,GREEN)
        tx(im,(1348,618),'아래 칸에서 저장한 레벨을',32,ivory)
        tx(im,(1348,679),'선택한 뒤 다시 패키징하세요.',32,ivory)
        return
    panel(im,1309,102,571,704)
    tx(im,(1348,166),'옮길 폴더 구조 예시',32,SUB)
    folder_icon(im,1345,225)
    tx(im,(1489,274),'Windows',43,GOLD)
    for h,(name,detail) in enumerate([('게임.exe','실행 파일'),('게임 데이터','레벨 · 메시 · 머티리얼')]):
        y=422+h*152
        bright=n==34 or n==35 and h==0 or n==36 and (h==1 or j==2)
        c=GREEN if bright else SUB
        ln(im,[(1400,339),(1400,y),(1450,y)],'#6F818F',4)
        ImageDraw.Draw(im).ellipse((1441,y-9,1459,y+9),fill=c)
        tx(im,(1486,y),name,37,c)
        tx(im,(1486,y+54),detail,27,SUB)
    if n==35:
        msg='복사본의 실행 파일 열기' if not j else '배치 변경 후 저장 → 다시 패키징'
        if not j:marker(im,(1470,391,1712,505))
    else:
        msg='폴더 구조 그대로 복사'
        if n==34 or j==2:marker(im,(1334,208,1850,679))
    tag(im,1595,733,msg,GOLD,31)
    if n==36 and j<2:
        # The finished shot (capture 36): the furniture, then the two chair rows of the Outliner.
        marker(im,(84,463,300,520) if j else (735,405,1230,653),GREEN)


def furniture(im,n,j,pos,snap,marker,drag):
    # In these stills the objects are already present. Trace the source
    # asset to existing instances instead of pretending to drop new ones.
    if n in (13,15):
        if not j:return
        table=n==13
        icon=(1075,207,1176,308) if table else (552,39,654,141)
        im.paste(cut(snap,11 if table else 13,icon,(97,97)),(508,795))
        tx(im,(633,837),'SM_TableRound' if table else 'SM_Chair',31,ivory)
        # The stills were taken after everything was placed. Say so instead of hiding it.
        tx(im,(930,837),'화면은 의자까지 놓은 뒤의 모습' if table else '화면은 두 의자를 이미 놓은 모습',27,SUB)
        if n==15 and j==2:
            # Where to look. The count itself is answered in the next scene.
            marker(im,(14,286,442,682),GREEN)
        for h,p in enumerate([(919,492)] if table else [(763,487),(1062,486)]):
            q=1 if j==2 else ramp(pos,.02+h*.44,.40+h*.48)
            if q>0:drag(im,(555,795),p,q,GREEN if h else GOLD)
        return
    if n==18:
        for rect in [(771,408,890,466),(991,424,1098,481)]:marker(im,rect)
        if j:
            panel(im,1188,388,676,488)
            tag(im,1527,443,'피벗 높이가 같은 두 물체',GREEN)
            d=ImageDraw.Draw(im)
            for x,b in [(1398,762),(1664,700)]:
                ln(im,[(x-59,b-159),(x-59,b),(x+59,b),(x+59,b-159),(x-59,b-159)],ivory,6)
                d.ellipse((x-11,621,x+11,643),fill=GREEN)
            ln(im,[(1256,632),(1796,632)],GREEN,3)
            ln(im,[(1256,762),(1796,762)],SUB,5)
            tag(im,1398,816,'바닥에 닿음',SUB,26)
            tag(im,1664,816,'바닥에서 뜸',GOLD,26)
        return
    if n==19:
        marker(im,(914,340,1033,475))
        if j:arrow_line(im,(1045,429),(1276,429),ramp(pos,.05,.66),GREEN)
        return
    if n==20:
        # The save step brackets the File menu, so that still is shown from the top.
        dy=PAN if j==1 else 0
        for a,b in [((962,332),(1006,257)),((881,466),(840,536))]:
            arrow_line(im,(a[0],a[1]+dy),(b[0],b[1]+dy),1 if j else ramp(pos,.05,.76),GREEN)
        return
    if n==21 and j<2:return
    if n==23 and j==1:return
    if not (n==23 and j):
        # Same viewpoint, same table. Reveal each material after it is named,
        # with the asset name a follower has to pick in the Element 0 dropdown.
        names=[('호두나무','M_Wood_Walnut'),('구리','M_Metal_Copper'),('참나무','M_Wood_Oak')]
        for h,(label,asset) in enumerate(names[:n-20]):
            x=44+h*460
            im.paste(cut(snap,25+h,(512,235,732,363),(233,136)),(x,768))
            tx(im,(x+255,798),label,33,GOLD if h==n-21 else SUB)
            tx(im,(x+255,842),asset,22,ivory if h==n-21 else SUB)
            # Capture 25 shows the table plain grey although M_Wood_Walnut is assigned.
            if not h:tx(im,(x+255,880),'촬영 화면은 회색',22,SUB)
    marker(im,(820,376,1016,437),GOLD)

def strip(im,label,parts,j=0,y=612):
    panel(im,375,y,1170,216)
    tx(im,(424,y+52),label,29,GREEN)
    width=1110//len(parts)
    for h,part in enumerate(parts):
        x=405+width*h
        tag(im,x+width//2,y+142,part,GOLD if j==h else ivory,35)
        if h:tag(im,x,y+142,'→',SUB,30)


def path(im,label,parts,hot=-1,y=802,x=115,w=1170):
    # One-line click path under the editor. Each name takes the width of its own
    # text, so an arrow can never touch a long name such as Package Project.
    panel(im,x,y,w,106)
    tx(im,(x+36,y+29),label,25,GREEN)
    size,gap=34,78
    def total():return sum(font(size).getlength(p) for p in parts)+gap*(len(parts)-1)
    while total()>w-72:size-=1
    at=x+(w-total())/2
    for h,part in enumerate(parts):
        if h:tag(im,round(at-gap/2),y+73,'→',SUB,28)
        tx(im,(round(at),y+73),part,size,GOLD if h==hot else ivory)
        at+=font(size).getlength(part)+gap


def magnify(im,snap,marker,k,crop,origin,zoom,label,marks=()):
    # An enlarged piece of the real capture k, for a row that is too small to read
    # in the full window. Marks are given in capture pixels.
    l,t,r,b=crop
    w,h=round((r-l)*zoom),round((b-t)*zoom)
    x,y=origin
    panel(im,x-14,y-52,w+28,h+66)
    tx(im,(x+4,y-26),label,25,GREEN)
    im.paste(cut(snap,k,crop,(w,h)),(x,y))
    for a,c,e,g in marks:
        marker(im,(x+round((a-l)*zoom),y+round((c-t)*zoom),x+round((e-l)*zoom),y+round((g-t)*zoom)))


def paint(n,j,t,row,im,xy,snap,marker,drag):
    starts=beats(n,row['cues'])+[row['frames']/60] if n in BEATS else [0,row['frames']/60]
    pos=max(0,min(1,(t-starts[j])/(starts[j+1]-starts[j]))) if n in BEATS else 0
    cue=sum(t*60+.001>=at for at,*_ in row['cues'])-1
    if n==1:
        if cue==0:marker(im,(832,407,1018,561))
        if cue==1:
            marker(im,(738,375,871,563),GREEN)
            marker(im,(1021,365,1230,604),GREEN)
    elif n==2 and cue==1:
        marker(im,(65,513,385,576),GREEN)
    elif n==3 and j:
        # The UE 5.8 editor itself (capture 36) with its real Window menu bracketed.
        path(im,'UE 5.8에서 Fab 여는 길',['Window','Fab'],int(cue>=4))
        return xy
    elif n==10 and j<2:
        path(im,'Fab 상세 페이지에서 하는 일  ·  화면은 가져온 뒤 확인할 Content Browser',
             ['지원 버전 확인','Add to Project','Content Browser에서 확인'],j,y=790,x=375)
        return
    elif n==14:
        # No move gizmo is visible in the capture. Show the direction of its blue Z arrow.
        start=row['cues'][4][0]/60
        if j==3 and t>start+.25:
            arrow_line(im,(922,452),(922,318),ramp(t,start+.25,start+1.0),BLUE)
            if t>start+1.0:tag(im,958,330,'Z',BLUE,34)
    elif n in (13,15,18,19,20,21,22,23):
        furniture(im,n,j,pos,snap,marker,drag)
        if n in (20,23) and j==1:
            # The real File menu is bracketed above. Spell the rest of the path out.
            if n==20:path(im,'새 레벨을 처음 저장할 때  ·  Ctrl+S',['File','Save Current Level','레벨 이름 입력'],1)
            else:path(im,'레벨과 바꾼 에셋을 한꺼번에  ·  Ctrl+Shift+S',['File','Save All'],1)
            return xy
        if (n in (13,15) and j) or (n>=18 and not (n==21 and j<2)):return
    elif n==25 and j:
        panel(im,382,271,1180,387)
        tx(im,(457,351),'Fab에서 검색할 샘플',34,GREEN)
        tx(im,(457,453),'Stack O Bot'[:round(11*ramp(pos,0,.7))] if j==1 else 'Stack O Bot',57,GOLD)
        if j==2:
            tx(im,(457,565),'게시자     Epic Games',36,ivory)
            tx(im,(962,565),'지원 엔진 버전 확인',36,ivory)
        return
    elif n==26 and j==0:
        strip(im,'에픽게임즈 런처  →  Unreal Engine  ·  화면은 연습용 프로젝트',
              ['Library','Stack O Bot','Create Project'],0 if cue<1 else 2)
        return
    elif n==27 and j==1:
        # Steps 0 and 1 show the practice level (capture 18) with the table actor selected.
        # The real Browse icon is bracketed in Details. This enlarges the same row.
        magnify(im,snap,marker,18,(940,470,1270,552),(595,694),2.0,
                '확대  ·  Details의 Static Mesh 줄',[(1161,521,1187,546)])
    elif n==28 and j==1:
        # Capture 36 with the real Edit menu bracketed.
        path(im,'프로젝트 세팅 여는 길',['Edit','Project Settings'],1)
    elif n==29 and j==2:
        # Below the row, so the Game Default Map value stays readable.
        path(im,'게임을 켜면 열리는 맵  ·  화면은 바꾸기 전',['Game Default Map','저장한 레벨 이름'],1,y=762,x=436)
    elif n==30:
        # Capture 32 again (the real Default Maps rows). The example values sit below them.
        panel(im,436,758,1170,150)
        tx(im,(472,785),'예시  ·  샘플의 두 맵을 따로 지정한다면',25,GREEN)
        for h,(name,v) in enumerate([('Editor Startup Map','MainWorld'),('Game Default Map','MainMenu')]):
            y=833+h*48
            tx(im,(581,y),name,32,ivory)
            tx(im,(966,y),'→',28,SUB)
            tx(im,(1061,y),v if j>h else 'Entry',34,GOLD if j==h+1 else ivory)
    elif n==31 and j<2:
        panel(im,312,318,1296,272)
        for h,(x,s) in enumerate([(558,'실행 프로그램'),(959,'게임 데이터'),(1367,'패키지 폴더')]):
            tag(im,x,453,s,GOLD if cue==h else ivory,40)
        tag(im,758,454,'+',GREEN,42)
        tag(im,1162,454,'→',GREEN,43)
        return
    elif n==32:
        if j<2:
            # The docked panel is smaller than the capture. Enlarge its Project rows.
            magnify(im,snap,marker,35,(0,608,620,716),(60,470),1.8,'확대  ·  Packaging 설정의 Project 항목',
                    [(322,663,446,685)] if j else [(17,662,451,687)])
        else:
            # Capture 36: the real Platforms menu of the UE 5.8 editor is bracketed.
            path(im,'Windows용 개발 도구 확인',['Platforms','Windows','SDK 경고가 없는지 확인'],int(cue>=4)+1)
    elif n==33:
        # Capture 36 for the whole scene: File, then Platforms, then the Output Log button.
        if j==0:
            path(im,'에디터로 돌아와 먼저 저장  ·  Ctrl+Shift+S',['File','Save All'],1)
        elif j==1:
            path(im,'Windows용으로 내보내기',['Platforms','Windows','Package Project'],1 if cue<2 else 2)
        elif j==2:
            path(im,'폴더를 고르는 창이 열리면',['Package Project','프로젝트 폴더 밖의 새 폴더  ·  영문 이름'],1)
    elif n in (34,35,36):
        package(im,n,j,pos,snap,marker)
        return
    return xy
