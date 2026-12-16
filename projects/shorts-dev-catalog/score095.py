"""Storyboard and exact 8 by 8 raster experiments for the street and chip panels."""
from math import radians,sin,cos,pi
from tiles095 import blocks,scene,direct,simulate,image,stores,bins

SCENES=[[2,3],[4,4],[5,5],[6,6],[7,8],[10,10],[11,12],[13,13],[14,15],[16,17],[18,19],[20,20],[21,21],[22,22],[23,23],[25,25],[26,27],[28,28],[29,30],[31,31],[32,33],[35,35],[36,36],[37,38],[39,39],[40,40],[41,42],[43,43],[44,44],[45,45],[46,47],[48,48],[49,49],[50,51],[52,52],[53,53],[54,55],[57,58],[59,60],[61,62],[64,64],[65,66],[67,68],[69,70]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(56 if v in (1,2,3,4,6,7,9,11,14,18,23,25,27,30,31,32,38,39,41,44) else 32)
       for i,v in VIEWS.items()}
COLORS={'road':1,'paint':2,'car':3}
PATCHES=list(blocks(4))
PIXELS,=blocks(8)
INDEX=(3,3)
FACES=scene()
DIRECT=direct(FACES)
LAYERS=[image(DIRECT[i:i+2]) for i in (0,2,4)]
TILES=simulate(FACES)
GROUPS=bins(FACES,4)
FULL=image(TILES)
HIDDEN=image(DIRECT[:4])
TRIANGLE=4

def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span

def ease(t,a=0,b=1):
    u=min(max((t-a)/(b-a),0),1)
    return u*u*(3-2*u)

def lerp(a,b,t):
    return a+(b-a)*t

def between(a,b,t):
    return tuple(lerp(m,n,t) for m,n in zip(a,b,strict=True))


def sample_raster(log,length):
    partial={}
    for group in log:
        for p,c in sorted(group.items(),key=lambda kv:kv[0][1]*8+kv[0][0]):
            if length<=0:return partial
            partial[p]=c
            length-=1
    return partial

def drawing(v,t):
    # Left and right are always in screen coordinates, even when one patch is enlarged.
    layer=3
    tile=-1
    left=right=FULL
    count=0
    route=0
    hits=[]
    shift=2
    if v==3:
        layer=min(3,1+int(t*3))
        left=image(LAYERS[:layer])
    elif v==4:
        count=min(64,int(76*t))
        right=sample_raster(TILES,count)
        tile=min(3,count//16)
    elif v==5:
        count=sum(left[p]!=right[p] for p in PIXELS)
    elif v in (6,41):
        distance=ease(t,.14,.85)
        if v==6:distance=1-distance
        shift=2+round(2*distance)
        right=image(simulate(scene(shift)))
    elif 7<=v<=9:
        left=image(LAYERS[:min(3,1+int(t*3))])
    elif v==10:
        left=DIRECT[0]
        count=min(len(left),int(1+t*len(left)*1.33))
        right=sample_raster([left],count)
        layer=1
    elif v in (11,12,13,14,15,16,17,18):
        if 12<=v<=14:
            layer=v-11
            left=image(LAYERS[:layer])
            count=layer-1+int(t>=.6)
        else:
            count=min(3,int(3*ease(t,.04,.83)+.5)) if v==11 else 3
            layer=min(3,count+1) if v==11 else 3
            left=image(LAYERS[:layer])
        route=int(v<=14 or v==18 or (v==17 and t>.5))
        right=image(LAYERS[:count])
    elif v in (19,20):
        right={p:FULL[p] for p in PATCHES[0]}
        count=16
    elif v in (21,22,33):
        tile=min(3,int(t*4))
        hits=list(range(4))
    elif v in (23,24,37):
        left=DIRECT[TRIANGLE]
        hits=[k for k,g in enumerate(GROUPS) if TRIANGLE in g]
        tile=hits[min(len(hits)-1,int(len(hits)*t))]
    elif 25<=v<=32:
        tile=0
        left=right={}
        if v<=26:
            left=TILES[0]
            right=FULL
        if v in (27,28,29):
            layer=min(3,1+int(3*t)) if v==27 else 3
            left={p:c for p,c in image(LAYERS[:layer]).items() if p in PATCHES[0]}
        if v==30:
            left=TILES[0]
            count=int(16*ease(t,.12,.76))
            route=1
            right=sample_raster(TILES,count)
        if v==31:
            tile=int(t>=.5)
            left=sample_raster([TILES[tile]],round(16*(1-ease(t,.08,.38) if not tile else ease(t,.58,.9))))
            right=TILES[0]
            count=16
        if v==32:
            count=16+round(48*ease(t,.05,.86))
            tile=min(count//16,3)
            left=TILES[tile]
            right=sample_raster(TILES,count)
            route=1
    elif v in (34,35,36):
        count=(round(64*ease(t,0,.46))+round(16*ease(t,.51,.69))+round(16*ease(t,.73,.92)) if v==34 else
               stores(DIRECT) if v==35 else round(stores(TILES)*ease(t,0,.82)))
        right=sample_raster(TILES if v==36 else LAYERS,count)
        route=1
    elif v in (38,39,40):
        left=HIDDEN
        count=(round(64*ease(t,.1,.83)) if v==38 else 64+round(64*ease(t,.45,.84)) if v==39 else stores(simulate(FACES,flush_after=(3,))))
        right=sample_raster([HIDDEN],count) if count<=64 else sample_raster([FULL],count-64)
        route=int(v<40)
        layer=2 if v==38 or (v==39 and t<.5) else 3
    elif v==42:
        hits=[0,2]
    elif v==43:
        count=stores(TILES)
        left=image(LAYERS)
    elif v==44:
        layer=min(3,1+int(4*t))
        tile=0
        left={p:c for p,c in image(LAYERS[:layer]).items() if p in PATCHES[0]}
        right=TILES[0] if t>=.76 else {}
        count=int(INDEX in right)
        route=int(.58<t<.91)
    small=25<=v<=32 or v==44
    def codes(mapping,points):
        return [COLORS.get(mapping.get(p),0) for p in points]
    return dict(step=layer,tile=tile,shift=shift,count=count,route=route,hit=hits,
        west=codes(left,PATCHES[tile] if small else PIXELS),
        east=codes(right,PATCHES[0] if v in (19,20) else PIXELS))

def cell(k,index,n):
    side=4 if n==16 else 8
    scale=1.12 if side==4 else .64
    return [(4.12 if k else -4.12)+(index%side-(side-1)/2)*scale,.1,((side-1)/2-index//side)*scale]

def pose(i,tick):
    v=VIEWS[i]
    if not 0<=tick<=TICKS[i]:raise ValueError('Bad phase')
    a,b=SCENES[v-1]
    t=(i-a+tick/TICKS[i])/(b-a+1)
    data=drawing(v,t)
    # A view is a separate experiment. Travel and spin share one odometer.
    x=0
    if v in (6,41):x=2.7*ease(t if v==41 else 1-t,.14,.85)
    running=v in (1,2,5,6,7,8,17,18,19,20,33,37,41,42,43,44)
    travel=(i-a+tick/TICKS[i])*4.6 if running else 0
    if v==2:
        cam=[78,0,15.8,0,.64,-.3]
    elif running:
        cam=[(26 if v==1 else 53 if v in (6,7,8,33,41,42) else 34),-13+6*sin(pi*t),13.4,x*.57,.8,-.06]
    else:
        cam=[53,-14+8*sin(pi*t),17.8,0,1,-.25]
    data.update(id=i,view=v,tick=tick,x=x,t=t,travel=travel,street=int(running),
                above=cam,below=[90,0,16.8,0,0,0])
    return data

def markers(s,k):
    if k:
        return [cell(0,15 if len(s['west'])==16 else 27,len(s['west'])),
                cell(1,15 if len(s['east'])==16 else 27,len(s['east'])),[0,.12,0]]
    if s['street']:
        return [[s['x'],1.31,0],[0,.05,-2.39],[2.92,.05,.4]]
    return [[-.4,.18,.4],[.4,.22,2.42],[1.2,.32,-1.2]]

def testposes():
    for i,last in TICKS.items():
        for tick in (0,last//4,last//2,last*3//4,last):
            yield pose(i,tick)
