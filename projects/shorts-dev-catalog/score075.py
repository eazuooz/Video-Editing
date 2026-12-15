"""Delivery, inside a cutaway loading bay. All heights are in metres."""
from math import pi,cos,sin
import aisle075 as bay
from aisle075 import WIDTH,FRONT,BACK,SIDE,REAR,GAP,THICK,DOCK,HOME,BUTTON,TRAY,ease
import planner075 as planner

SCENES=[[3,6],[7,9],[12,15],[16,20],[21,24],[25,27],[30,34],[35,39],[40,49],[50,53],[56,57],[58,60],[61,64],[65,68],[71,76],[77,82],[85,89],[90,92],[93,97]]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1)for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
SHORT={4,8,10,12,14,17,20,22,24,25,30,31,33,35,36,39,40,43,47,50,52,53,56,59,60,62,64,65,66,71,72,73,79,81,82,85,86,88,91,92,93,95}
LONG={6,34,67,75,90,94}
TICKS={i:90 if i in LONG else 30 if i in SHORT else 60 for i in VIEWS}
EXAMPLE=bay.paths()
SEARCH=planner.deliver()[0]['trace']
COST={act.name:act.cost for act in planner.EXPANDED}
TOTALS=[EXAMPLE[x]['forecast'][-1]for x in ['clear','frontOnlyLocked','detour']]

def dispatch(i,u):
    """Path and its phase, starting from the last observation for each shot."""
    if i==5:return 'switch',u
    if i==6:return 'rear',u
    if i==15:return 'front',ease((u-.31)*2)
    if i==18:return 'front',u
    if i==24:return 'front',1.
    if i==26:return 'front',u
    if i==34:return 'front',ease((u-.31)*2)
    if i==51:return 'front',ease((u-.31)*2)
    if i==67:return 'switch',u
    if i in (68,71,72,73,74,85,86,87,88,89,93):return 'switch',1.
    if i==75:return 'rear',u
    if i==76:return 'rear',1.
    if i==90:return 'side',ease(u*1.42)
    if i in (91,92):return 'side',1.
    if i==94:return 'rear',u
    if i==97:return 'side',u
    return 'front',0.

def items(i,u):
    key,p=dispatch(i,u)
    (x,z),heading,distance=bay.ride(key,p)
    if i in (12,13,14,19,20,21,22,23):x,z=DOCK
    if i in (58,59,60):z=HOME[1]+.46*(u if i==58 else 1.)
    if i==61:z=HOME[1]+.46*(1-u)
    lower=u if i==87 else int(i in (88,89,90,91,92,93,94,97))
    rack=1.1-.60*lower
    drop=0.
    if i in (15,34,51):drop=ease((u-.81)/.19)
    elif i in (13,19,76):drop=u
    elif i in (20,21,91,92):drop=1.
    elif i==22:drop=1-u
    elif i==90:drop=ease((u-.71)/.29)
    if drop:
        _,rack,cz=bay.unload(drop,lower==1)
    else:cz=z
    front=0.
    if i in (15,34,51):front=ease(u/.30)
    elif i in (18,19,20,21,22,23,24,26,31,33):front=1.
    elif i==32:front=u
    opening=0.
    if i==68:opening=1.20*u
    elif i in (71,72,73,74,75,76,77,78,79,80,81,82,85,86,87,88,89,90,91,92,97):opening=1.20
    elif i in (93,94):opening=.99
    handle=sin(pi*u)*1.22 if i==58 else 0.
    return (x,z,heading,distance,rack,cz,front,opening,handle)

def pose(i,tick):
    if i not in VIEWS or not 0<=tick<=TICKS[i]:raise ValueError((i,tick))
    t=tick/TICKS[i];u=ease(t);view=VIEWS[i]
    x,z,heading,distance,rack,cz,front,opening,handle=items(i,u)
    overview=i in (5,6,7,8,9,15,18,25,26,27,34,50,51,52,53,61,62,63,64,65,66,67,74,75,90,94,95,96,97)
    costPanel=view in (8,9,16) or i in (56,57,91,92)
    sidePanel=i in (68,71,72,73,85,86,87,88,89,93)
    delivery=i in (12,13,14,19,20,21,22,23,24,76)
    pitch,yaw,scale,focus=61.,0.,100.,.52
    ox,oz=-.34,.37
    if costPanel:
        pitch=41.;scale=124.;focus=.58
        oz=-.10;ox=-.2
    elif sidePanel:
        ox,oz=-3.05,SIDE
        pitch=12.;yaw=13.;scale=227.;focus=1.09
    elif delivery:
        ox,oz=0.,.55
        pitch=32.;yaw=-23.;scale=242.;focus=.73
    elif not overview:
        pitch,yaw,scale,focus=26.,-23.,215.,.91
        ox,oz=0.,-1.58
    things=[];lines=[];marks=[]
    def point(a,b,c):return (a-ox,b,c-oz)
    def obj(k,a,b,c,w,h,d,col,ang=0.):
        things.extend((*point(a,b,c),w,h,d,ang,col,k))
    def box(a,b,c,w,h,d,col):obj(-1,a,b,c,w,h,d,col)
    def rod(a,b,col,r=.026):
        if a!=b:lines.extend((*point(*a),*point(*b),col,r))
    def ball(a,b,c,col,r=.05):obj(4,a,b-r,c,2*r,2*r,2*r,col)
    def mark(a,b,c):marks.extend(point(a,b,c))
    box(0,-.064,.35,9.66,.056,6.95,14)
    box(0,-.008,.5,4.9,.008,3.,15)
    for j in range(9):
        box(-4+j,-.007,.3,.012,.003,6.65,4)
    for j in range(-2,4):
        box(0,-.007,j,9.45,.003,.012,4)
    if costPanel:
        # Three rows are alternatives. A ledger uses one row for the costs actually paid.
        bars=[[2,2,1],[1,5,1],[8,1]]
        if view==16:bars=[[2,1,9]]
        if view==18:bars=[[2,1,1,5,1]]
        if view==8:
            j=0 if i<37 else 1 if i==37 else 2 if i==38 else 3
            _,cost,estimate,_=SEARCH[j]
            bars=[[cost,estimate]]
        visible={40:[0,0,0],41:[0,1,0],42:[1,1,0],43:[1,1,0],44:[1,2,0],45:[1,3,0],46:[1,3,0],47:[2,3,0],48:[3,3,0],
                 77:[1],78:[2],79:[3],80:[3],81:[3],82:[3],91:[5],92:[5]}
        for j,row in enumerate(bars):
            zz=1.72-j*1.68 if len(bars)>1 else -.5
            shown=visible.get(i,[len(r)for r in bars])[j]
            previous=visible.get(i-1,[len(r)for r in bars])[j] if i not in (40,77,91) else 0
            width=.45 if len(bars)>1 else .37
            corner=-2.65
            box(0.,.013,zz,5.7,.10,1.03,16)
            for k,points in enumerate(row[:shown]):
                rgb=([1,2,6] if view!=16 else [3,2,6])[k%3]
                for step in range(points):
                    factor=ease(u*points-step)if k>=previous else 1.
                    if factor>0:box(corner+width*.5,.113,zz,width*.9,.48*factor,.75,rgb)
                    corner+=width
            mark(-2.65,.17,zz);mark(corner,.25,zz)
        obj(0,2.87,0.,2.49,.65,.54,.58,8)
        obj(3,-2.85,.0,2.54,1.04,.98,1.03,7,90)
        mark(2.87,.27,2.49)
        stats=[sum(row[:qty])for row,qty in zip(bars,visible.get(i,[len(r)for r in bars]))]
    else:
        for xa,za,xb,zb in bay.WALLS:
            if delivery and za==zb==FRONT:continue
            w=xb-xa+THICK;d=zb-za+THICK;xx=(xa+xb)/2;zz=(za+zb)/2
            box(xx,0.,zz,w,.38,d,4)
            box(xx,.38,zz,w,.034,d,9)
        if not delivery:
            for name,(ax,az) in bay.ARCHES.items():
                tint={'front':1,'side':2,'rear':6}[name]
                side=name=='side'
                h=.56 if overview or name=='rear' else 2.23
                for k in [-1,1]:
                    px=ax+(0 if side else .815*k);pz=az+(.815*k if side else 0)
                    box(px,0.,pz,.12,h,.12,tint)
                box(ax,.003,az,.24 if side else GAP*2,.017,GAP*2 if side else .24,tint)
            # Cutaway at wide angles. Full door height in the frontal and side closeups.
            if not sidePanel:
                hh=.58 if overview else 2.12
                xx=front*1.65
                box(xx,0.,FRONT,GAP*2,hh,.105,17)
                box(xx,hh-.07,FRONT,GAP*2,.07,.125,1)
                for n in range(3):box(xx-.49+n*.49,.06,FRONT-.06,.027,hh-.14,.018,1)
                if not overview:
                    ball(.51+xx,.87,FRONT-.115,7,.069)
                    rod((.51+xx,.87,FRONT-.13),(.51+xx-.27*cos(handle),.87-.27*sin(handle),FRONT-.13),7,.035)
                    mark(.51+xx,.87,FRONT-.115)
            if sidePanel:
                box(-WIDTH,opening,SIDE,.09,2.22-opening,1.52,10)
                for n in range(9):
                    level=opening+.13+n*.21
                    if level<2.21:box(-WIDTH-.05,level,SIDE,.03,.029,1.52,8)
                box(-WIDTH-.05,opening,SIDE,.13,.055,1.54,2)
                mark(-WIDTH,opening,SIDE)
            elif not opening:
                box(-WIDTH,0.,SIDE,.11,.51,1.50,10)
            box(-3.7,0.,1.15,.34,.54,.24,4)
            ball(-3.7,.57,1.15,6 if opening else 3,.093)
        obj(1,0.,.01,TRAY[1],.93,.31,.78,10)
        if delivery:mark(0.,.32,TRAY[1])
        if not delivery and not sidePanel:
            obj(2,1.25,0.,-1.57,.29,.47,.29,2)
            obj(2,-1.28,0.,-1.57,.29,.47,.29,2)
        if overview:
            obj(3,3.37,0.,1.24,1.01,1.07,1.43,8,180.)
            for a,b in [(3.27,-.08),(3.86,-.08)]:obj(0,a,0.,b,.52,.51,.51,10)
            if i in (7,8,9,27,50,52,53,61,62,63,64,65,66,74,95,96):
                for key,col in [('front',1),('switch',2),('side',2),('rear',6)]:
                    if key=='front' and i>=61 or key=='side' and i>=74 and i!=96:continue
                    route=bay.ROUTES[key]
                    for a,b in zip(route,route[1:]):rod((a[0],.086,a[1]),(b[0],.086,b[1]),col,.043)
            for a,b in bay.ARCHES.values():mark(a,.34,b)
        obj(5,x,0.,z,.646,rack,distance,1,heading)
        obj(0,x,rack,cz,.55,.5,.55,7,-heading)
        mark(x,.2,z);mark(x,rack+.25,cz)
        stats=[round(x,4),round(z,4),round(rack+.5,4),round(cz,4),round(front,4),round(opening,4),round(distance,4)]
    return dict(id=i,tick=tick,view=view,step=int(t*10),flags=int(costPanel),pitch=pitch,yaw=yaw,focus=focus,scale=scale,
                progress=t,stats=stats,marks=marks,things=things,lines=lines,faces=[],offset=[ox,oz])

def testposes():
    for i,count in TICKS.items():
        for tick in sorted(set(range(0,count+1,5 if i in LONG or i in [13,19,22,32,58,68,76,87]else 10))|{count//2}):
            yield pose(i,tick)
