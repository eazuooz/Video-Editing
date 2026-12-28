"""H04. Use real decoded frames without synthetic motion between game frames."""
from pathlib import Path
import json
from early import Frame, Y, G, M, R, BG, WHITE, GRID, clamp

ROOT=Path(__file__).parent
JOBS=json.loads((ROOT/'moments.json').read_text(encoding='utf-8'))
CASES=JOBS["cases"]
SCENES=JOBS["scenes"]
REFERENCE_SECONDS={s:v['length'] for s,v in SCENES.items()}
CUE_FRAMES={}
LABELS={"hero":"슈퍼 스매시브라더스 얼티밋","peach":"슈퍼 스매시브라더스 얼티밋",
        "smash":"슈퍼 스매시브라더스 얼티밋","sword":"몬스터 헌터 월드  ·  아이스본",
        "zang":"스트리트 파이터 6","cells":"데드 셀","cup":"컵헤드",
        "kart":"마리오 카트 8 디럭스","fish":"모여봐요 동물의 숲",
        "fire":"스플래툰 3  ·  새먼 런","goblu":"클레르 옵스퀴르  ·  33 원정대"}
WIDE=(0,0,1920,1080)
FOCUS={1:(422,306,1510,918),2:(662,291,1694,871),3:(113,202,1541,1005),
       4:(437,222,1757,965),5:(87,0,1833,877),6:(208,158,1488,878),
       7:(563,241,1803,939),8:(482,500,1506,1076),9:(257,247,1517,956),
       10:(300,77,1644,833),11:(251,52,1595,808),12:(505,196,2275,1192),
       0:(107,189,1371,900)}

def audio_windows(scene):
    return ()

def local(s,t):
    count=SCENES[s]['cues']
    marks=CUE_FRAMES.get(s) or [round(60*REFERENCE_SECONDS[s]*i/count) for i in range(count)]
    k=sum(t>=v for v in marks[1:])
    return k,t-marks[k]

def screen(f,image,rect,cx,cy,w,h):
    x,y,a,b=rect
    z=min(w/(a-x),h/(b-y))
    iw,ih=round((a-x)*z),round((b-y)*z)
    left,top=cx-iw//2,cy-ih//2
    f.pic(left,top,iw,ih,image,rect)
    return left,top,z

def mark(f,x,y,r,slot):
    # A stationary pointer surrounds an actual held frame, never a moving target.
    if slot<8:return
    arm=round(min(.48,(slot-8)*.027)*r)
    for u in (-1,1):
        for v in (-1,1):
            a,b=x+u*r,y+v*r
            for width,tint in ((12,BG),(7,R)):
                f.line(a,b,a-u*arm,b,tint,width)
                f.line(a,b,a,b-v*arm,tint,width)

def motion(f,grab,idx,t):
    media,lo,hi,times,spot,labels,hint=CASES[idx]
    frames=round((hi-lo)*60)
    block=t//frames
    if block<3:
        pos=lo+(t%frames)/60
        mode='기본 속도   '+str(block+1)+' / 3'
    else:
        pos=lo+((t-frames*3)//4%frames)/60
        mode='느리게   ¼배속'
    src=grab(media,pos)
    rect=(0,0,src.width,src.height) if block<3 else FOCUS[idx]
    if idx==5 and block<3:rect=(0,0,1920,857)
    # Show the complete move and three moments from this same event in one view.
    screen(f,src,rect,712,508,1254,684)
    x0,x1=96,1325
    progress=lambda at:round(x0+(x1-x0)*clamp((at-lo)/(hi-lo)))
    f.line(x0,867,x1,867,GRID,6)
    f.line(x0,867,progress(pos),867,G,6)
    tick=progress(times[1])
    f.line(tick,854,tick,880,Y,7)
    f.dot(progress(pos),867,WHITE,9)
    f.text(1598,189,mode,36,G)
    frame=0 if pos<(times[0]+times[1])/2 else 2 if pos>(times[1]+times[2])/2 else 1
    for i,(at,label) in enumerate(zip(times,labels)):
        cy=305+218*i
        screen(f,grab(media,at),FOCUS[idx],1598,cy,348,154)
        f.text(1598,cy+102,label,33,Y if frame==i else M)
        if i==frame:f.line(1404,cy-72,1404,cy+72,Y,7)

def examine(f,grab,idx,t,k,dt,force_strip=False):
    media,lo,hi,times,(a,b,r),labels,hint=CASES[idx]
    if force_strip or k>=3:
        sel=min(2,k if force_strip else k-3)
        # Follow the spoken step and keep its neighbors visible.
        for i,(pos,label) in enumerate(zip(times,labels)):
            x=365+i*595
            f.text(x,241,str(i+1).zfill(2),31,G if sel==i else M)
            screen(f,grab(media,pos),FOCUS[idx],x,459,566,368)
            f.text(x,692,label,40,Y if sel==i else WHITE)
            if i==sel:f.line(x-245,640,x-245+round(490*clamp(dt/26)),640,Y,6)
        f.note(hint)
        return
    pos=times[k]
    still=grab(media,pos)
    rect=(0,0,still.width,still.height) if media!='zang' else (0,0,1920,857)
    x,y,z=screen(f,still,rect,563,496,975,530)
    if k==1:mark(f,round(x+a*z),round(y+b*z),round(r*z),dt)
    # The detail plays in a short window around the held instant on the left.
    start=max(lo,pos-.30)
    end=min(hi,pos+.44)
    now=start+(dt//5%max(1,round((end-start)*60)))/60
    screen(f,grab(media,now),FOCUS[idx],1453,496,751,463)
    f.text(563,196,labels[k],36,Y)
    f.text(1453,196,'앞뒤 동작  ·  1/5배속',36,G)
    f.note(hint)

# Fixed sample numbers within the 240-frame variations of the same two KayKit clips.
COMPARE={
    25:(0,3,'동작만','손에서 빛이 나가면','어느 쪽이 마법을 썼을까요?'),
    26:(1,2,'빛 하나','꼬리를 더하면','정지 화면만 보고 날아갈 방향을 짚어 보세요.'),
    27:(2,3,'발사부터','미리 모으는 빛','두 탄은 동시에 손을 떠납니다.'),
    28:(4,5,'동작만','흙먼지를 더하면','발이 닿을 때와 무릎이 굽혀질 때를 비교하세요.'),
    29:(6,7,'착지에 맞춰','12프레임 뒤에','60프레임 기준     12 ÷ 60 = 0.2초'),
    30:(5,6,'흙먼지','작은 돌을 더하면','먼지가 퍼지는 동안 조각들은 다시 떨어집니다.')}

def knight(f,n,k,dt,t,grab):
    def shot(j,i):
        return grab('timing',4*j+i/60)
    if n==32:
        for j,(take,at,lbl) in enumerate(((3,32,'직전의 몸'),(6,55,'터지는 자리'),(6,74,'남는 흔적'))):
            x=366+594*j
            area=(85,28,1117,981) if j==0 else (351,90,1569,972)
            screen(f,shot(take,at),area,x,460,558,437)
            f.text(x,736,lbl,42,G if t//163%3==j else WHITE)
        f.note('효과를 한 번 끄고, 사라지는 단서를 찾으세요.')
        return
    if n==31:
        active=k>=3
        cols=(3,6) if active else (0,4)
        for j,take in enumerate(cols):
            x=514+892*j
            at=(17 if j==0 else 38)+dt%78
            screen(f,shot(take,at),WIDE,x,498,850,511)
            f.text(x,207,('마법 발사','착지')[j],42)
        f.note('효과를 다시 켠 두 동작' if active else '효과를 끈 두 동작')
        return
    i,j,left,right,note=COMPARE[n]
    spell=n<28
    start=14 if spell else 37
    speed='기본 속도  ·  '+str(t//85+1)+' / 3'
    at=start+t%85
    area=WIDE
    if t>=255:
        speed='느리게  ·  ¼배속'
        at=start+(t-255)//4%72
    if n==26 and k==0:
        at=min(54,32+dt//4)
        speed='느리게  ·  ¼배속' if at<54 else '같은 시점에서 정지'
    elif n==26 and k<4:
        if k>=2:
            u=clamp(dt/41)
            area=tuple(round(a+(b-a)*u) for a,b in zip(WIDE,(662,235,1638,785)))
        at=54
        speed='같은 시점에서 정지'
    elif n==25 and k>=4:
        at=43
        speed='발사 직후'
    elif n==27 and k==3:
        at=37
        speed='같은 프레임에서 확인'
    elif n==29 and k in (2,3):
        at=58 if k==2 else 67
        speed='착지 직후' if k==2 else '12프레임 지난 뒤'
    if n in (27,30) and t>255:
        if n==27:
            at=37 if k==3 else 23+(t-255)//5%32
            area=(222,205,1442,895)
        else:
            area=(268,215,1652,993)
    for x,take,label in ((514,i,left),(1406,j,right)):
        f.text(x,204,label,42,Y if x==514 else G)
        sx,sy,scale=screen(f,shot(take,at),area,x,497,850,507)
        if n==26 and k in (2,3) and take==k-1:
            mark(f,round(sx+scale*(1242-area[0])),round(sy+scale*(518-area[1])),round(102*scale),dt-30)
    f.note(note)
    f.text(960,768,speed,31,M)

def render(scene,progress,grab):
    row=SCENES[scene]
    n=int(scene)
    idx=row['case']
    t=round(progress*60*REFERENCE_SECONDS[scene])
    k,dt=local(scene,t)
    tag=LABELS[CASES[idx][0]] if idx is not None else '유니티  ·  얌얌코딩 시연'
    f=Frame(row['title'],tag)
    if n>=25:
        knight(f,n,k,dt,t,grab)
    elif n in {2,3,5,7,10,12,14,16,18,20,24}:
        examine(f,grab,idx,t,k,dt,n==3)
    else:
        motion(f,grab,idx,t)
    return f.im
