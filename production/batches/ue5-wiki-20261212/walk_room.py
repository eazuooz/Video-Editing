"""Keep the editor visible. Teach placement, material swaps and packaging in context."""
from functools import lru_cache
from PIL import Image,ImageDraw
from opening import tx,box,ln,ramp,ivory
from visuals_gap import folder_icon
from math import hypot

GOLD, GREEN, DARK, SUB = '#FFDD71','#74E0BC','#10181F','#BCD0DE'
EXTRA = (11,13,18,24,25,26,27,32,36)
BEATS = {3:(3,),10:(1,3),13:(3,),15:(1,3),18:(2,),19:(4,),20:(2,3),
         21:(1,2),22:(1,2),23:(2,3),25:(2,3),26:(2,3),27:(2,4),
         29:(2,3),30:(3,4),31:(1,3),32:(2,3),33:(2,4),34:(1,3),35:(2,3),36:(2,3)}
ACTIVE = set(BEATS) | {1,2}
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
    if n==36:
        if j<2:
            marker(im,(65,470,375,536) if j else (784,304,1191,520),GREEN)
        else:
            arrow_line(im,(1160,490),(1302,490),ramp(pos,.06,.50),GREEN)


def furniture(im,n,j,pos,snap,marker,drag):
    # In these stills the objects are already present. Trace the source
    # asset to existing instances instead of pretending to drop new ones.
    if n in (13,15):
        if not j:return
        table=n==13
        icon=(1075,207,1176,308) if table else (552,39,654,141)
        im.paste(cut(snap,11 if table else 13,icon,(97,97)),(508,795))
        tx(im,(633,837),'SM_TableRound' if table else 'SM_Chair',31,ivory)
        if n==15 and j==2:
            marker(im,(73,516,389,584),GREEN)
            tx(im,(1020,837),'Chair_A    +    Chair_B',34,GREEN)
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
        for a,b in [((962,332),(1006,257)),((881,466),(840,536))]:
            arrow_line(im,a,b,1 if j else ramp(pos,.05,.76),GREEN)
        return
    if n==21 and j<2:return
    # Same viewpoint, same table. Reveal each material after it is named.
    for h,label in enumerate(['호두나무','구리','참나무'][:n-20]):
        x=44+h*435
        im.paste(cut(snap,25+h,(512,235,732,363),(233,136)),(x,768))
        tx(im,(x+255,833),label,33,GOLD if h==n-21 else SUB)
    marker(im,(820,376,1016,437),GOLD)
    if n==23 and j==1:
        panel(im,1096,237,232,89)
        tag(im,1212,284,'Save All',GOLD,36)

def strip(im,label,parts,j=0,y=612):
    panel(im,375,y,1170,216)
    tx(im,(424,y+52),label,29,GREEN)
    width=1110//len(parts)
    for h,part in enumerate(parts):
        x=405+width*h
        tag(im,x+width//2,y+142,part,GOLD if j==h else ivory,35)
        if h:tag(im,x,y+142,'→',SUB,30)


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
        strip(im,'UE 5.8에서 열기',['Window  (창)','Fab'],int(cue>=4))
        return
    elif n==10 and j<2:
        strip(im,'라이브러리에 있는 모델',['지원 버전 확인','Add to Project','파일 확인'],j)
        return
    elif n in (13,15,18,19,20,21,22,23):
        furniture(im,n,j,pos,snap,marker,drag)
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
        strip(im,'샘플은 연습용 프로젝트와 분리',['Library','Create Project','새 폴더'],1)
        return
    elif n==27 and j==0:
        panel(im,61,729,675,114)
        tx(im,(100,784),'찾아보기 연습용 발판    /    SM_Stairs',31,ivory)
        return
    elif n==27 and j==1:
        panel(im,923,231,957,618)
        tx(im,(989,303),'Details   /   Static Mesh',37,GREEN)
        im.paste(cut(snap,18,(927,451,1279,594),(792,322)),(993,372))
        marker(im,(1523,529,1572,587))
        tx(im,(989,766),'탁자 액터로 확인한 찾아보기 위치',32,SUB)
        return (1560,563)
    elif n==29 and j==2:
        strip(im,'게임을 켜면 열리는 맵',['Game Default Map','가구를 저장한 레벨'],1,y=686)
        return
    elif n==30:
        panel(im,53,222,692,465)
        tx(im,(102,297),'두 맵으로 나누는 예시',34,GREEN)
        for h,(name,v) in enumerate([('Editor','MainWorld'),('Game','MainMenu')]):
            y=425+h*113
            tx(im,(103,y),name,36,ivory)
            tx(im,(298,y),'→',34,SUB)
            tx(im,(394,y),v if j>h else 'Entry',43,GOLD if j==h+1 else ivory)
        return
    elif n==31 and j<2:
        panel(im,312,318,1296,272)
        for h,(x,s) in enumerate([(558,'실행 프로그램'),(959,'게임 데이터'),(1367,'패키지 폴더')]):
            tag(im,x,453,s,GOLD if cue==h else ivory,40)
        tag(im,758,454,'+',GREEN,42)
        tag(im,1162,454,'→',GREEN,43)
        return
    elif n==32 and j==2:
        strip(im,'설정 후 에디터 툴바에서 확인',['Platforms','Windows','SDK 경고 확인'],int(cue>=4)+1)
        return
    elif n==33:
        if j<2:
            strip(im,'에디터 툴바에서 내보내기',['Save All','Platforms','Windows','Package Project'],
                  0 if not j else 1 if pos<.25 else 2 if cue<3 else 3,y=365)
        else:
            strip(im,'출력 위치는 작업 폴더와 따로 지정',['별도 폴더에 출력','실패 시 Output Log 첫 오류'],int(cue>=5),y=365)
        return
    elif n in (34,35,36):
        package(im,n,j,pos,snap,marker)
        return
    return xy
