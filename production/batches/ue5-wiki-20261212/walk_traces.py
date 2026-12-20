"""Trace measured UE pins with the teacher's pointer, timed by spoken clauses."""
from PIL import ImageDraw
from opening import ramp
GREEN='#A4F64B'
TEAL='#56F1C6'
BLUE='#59C9FF'
PINK='#FF76C8'
POSE='#FFF7DE'
VECTOR='#FFE479'
BOOL='#FF6965'
# Source dimensions, then caption number from zero, endpoint centres, wire colour.
WIRES={
 ('6.2',13):((1100,457),(1,149,119,124,297,GREEN)),
 ('6.2',15):((1150,410),(0,409,249,506,249,GREEN)),
 ('6.3',14):((1100,273),(0,602,119,823,134,BLUE),(3,602,119,823,134,BLUE)),
 ('6.3',18):((840,347),(0,157,241,320,248,'#FF51DE'),(0,493,248,590,126,PINK)),
 ('6.4',18):((875,323),(0,147,200,276,175,TEAL),(2,381,194,581,104,TEAL)),
 ('6.4',19):((901,246),(2,185,104,342,120,TEAL),(2,427,120,567,122,'#FF51DE')),
 ('7.2',15):((1150,341),(0,192,201,374,196,BLUE),(2,600,196,848,137,BLUE)),
 ('7.2',16):((1570,547),(0,1160,306,1266,165,VECTOR),(1,146,88,1266,104,POSE)),
 ('7.3',8):((1415,490),(0,613,310,810,121,BOOL),(2,211,90,810,90,POSE),(3,949,90,1103,105,POSE)),
 ('7.3',11):((1760,490),(0,1276,105,1453,105,POSE),(2,210,121,1453,137,BLUE)),
 ('7.4',8):((870,347),(1,209,121,522,121,BLUE),(2,209,152,522,152,BLUE)),
 ('7.4',34):((970,290),(1,493,218,707,134,BLUE),(2,237,87,380,104,GREEN),(3,516,104,707,104,TEAL)),
 ('7.4',39):((1530,402),(3,957,104,1090,249,TEAL)),
 ('5.4',19):((1065,508),(0,227,211,363,214,POSE),(1,216,428,363,260,POSE)),
 ('5.4',21):((1174,384),(0,669,118,900,182,POSE)),
 ('5.4',28):((1314,702),(1,796,132,999,493,POSE)),
}
def windows(key,n,row):
    item=WIRES.get((key,n))
    if not item:return []
    cues=row['cues'];pts=[x[0]/60 for x in cues]+[row['frames']/60]
    output=[]
    for i,(c,x,y,a,b,col) in enumerate(item[1:],1):
        count=sum(w[0]==c for w in item[1:])
        slot=sum(w[0]==c for w in item[1:i])
        dt=(pts[c+1]-pts[c])/count
        start=pts[c]+dt*slot+min(dt*.11,.23)
        length=min(1.85,dt*.87)
        output.append((start,length,(x,y,a,b),col))
    return output
def gesture(key,n,t,row,im,pic,cursor):
    if (key,n) not in WIRES:return cursor
    assert pic.size==WIRES[key,n][0],(key,n,pic.size)
    f=min(2.24,1800/pic.width,715/pic.height)
    ox=(1920-round(pic.width*f))//2;oy=152+(758-round(pic.height*f))//2
    for start,dt,ref,color in windows(key,n,row):
        if not start<=t<start+dt:continue
        x,y,a,b=[p*f+q for p,q in zip(ref,(ox,oy,ox,oy))]
        # UE wires leave their pin horizontally. Even a return wire, e.g. the
        # green Delta Seconds wire, starts rightward before bending back.
        bend=min(max(32,abs(a-x)*.48),210)
        if a<x:bend=128
        def point(q):
            u=1-q
            return (round(x*u**3+3*(x+bend)*u*u*q+3*(a-bend)*u*q*q+a*q**3),round(y+(b-y)*q*q*(3-2*q)))
        q=(t-start)/dt
        dist=ramp(q,.13,.79)
        j=round(84*dist)
        d=ImageDraw.Draw(im)
        line=[point(i/84) for i in range(j+1)]
        if j:
            d.line(line,fill='#10171A',width=10,joint='curve')
            d.line(line,fill=color,width=5,joint='curve')
        for px,py in [(x,y)]+([(a,b)] if dist>.92 else []):
            ring=13 if dist<.94 else 13+round(ramp(q,.8,.98)*5)
            rect=(px-ring,py-ring,px+ring,py+ring)
            d.ellipse(rect,outline='#12191E',width=6)
            d.ellipse(rect,outline=color,width=3)
        cx,cy=line[-1]
        if cursor:
            blend=ramp(q,0,.12)*(1-ramp(q,.88,1))
            return tuple(round(c+(p-c)*blend) for c,p in zip(cursor,(cx,cy)))
        return cx,cy
    return cursor

# Measured subject positions in the editor viewport for scenes without nodes.
WORLD={('2.3',16),('2.3',17),('7.1',13),('7.1',18),('7.1',24),('7.1',25)}
def world(key,n,im,j,cursor,u,src):
    import math
    if (key,n) not in WORLD:return cursor
    assert src.size==(1280,720)
    d=ImageDraw.Draw(im)
    def line(path,c):
        d.line(path,fill='#121C23',width=10,joint='curve')
        d.line(path,fill=c,width=5,joint='curve')
    # This full-room shot has no focused field. It uses the centred pan in screen().
    shift=-66 if (key,n)==('2.3',17) else 0
    def point(x,y):return (round(x*1.5),round(y*1.5)+shift)
    def arrow(x,y,a,b,q,c):
        if q<=0:return
        angle=math.atan2(b-y,a-x)
        tip=point(x+(a-x)*q,y+(b-y)*q)
        line([point(x,y),tip],c)
        if q>.21:
            head=[(tip[0]-22*math.cos(angle+i),tip[1]-22*math.sin(angle+i)) for i in (-.48,.48)]
            line([head[0],tip,head[1]],c)
    def halo(x,y,r,q,col):
        cx,cy=point(x,y)
        if q:
            for c,w in (('#172326',10),(col,5)):
                d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+359*q,fill=c,width=w)
    if key=='2.3':
        if n==16:
            if u>.5:
                arrow(714,355,714,197,ramp(u,.5,.63),BLUE)
                if u>.62:
                    pts=[point(714+97*math.cos(i*.054),352+26*math.sin(i*.054)) for i in range(1+round(115*ramp(u,.62,.9)))]
                    if len(pts)>1:line(pts,VECTOR)
                    return pts[-1]
        else:
            arrow(701,317,646,296,ramp(u,.01,.17),VECTOR)
            if u>.22:arrow(509,319,568,319,ramp(u,.22,.39),TEAL)
            # Keep the diagonal chair and its actual angle visible. The arc
            # describes which handle to drag, without rotating a flat image.
            if u>.68:
                pts=[point(704+99*math.cos(i*.032),354+26*math.sin(i*.032)) for i in range(1+round(48*ramp(u,.68,.91)))]
                if len(pts)>1:line(pts,VECTOR)
                return pts[-1]
    if key=='7.1':
        if n==13:
            halo(612,370,47,ramp(u,.13,.31),VECTOR)
            if u>.54:arrow(687,374,687,243,ramp(u,.54,.79),BLUE)
        if n==18:
            # A brush footprint follows the clear strip in the recorded level.
            if u>.46:
                q=ramp(u,.48,.92);x=502+159*q-19*math.sin(math.pi*q);y=475-193*q-22*math.sin(math.pi*q)
                halo(x,y,40,1,TEAL)
                return point(x,y)
        if n==24 and u>.55:
            halo(617,348,37,ramp(u,.55,.75),VECTOR)
            if u>.71:arrow(673,368,673,277,ramp(u,.71,.94),BLUE)
        if n==25:
            if u<.65:
                q=ramp(u,.07,.34)
                for y in (222,340):arrow(476,242,623,y,q,TEAL)
            else:
                halo(676,286,63,ramp(u,.65,.81),VECTOR)
                if u>.81:arrow(676,322,676,273,ramp(u,.81,.97),VECTOR)
    return cursor
