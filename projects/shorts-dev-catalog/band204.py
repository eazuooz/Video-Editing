"""Original pixel drummer. Integer cells, top left origin, transparent zero.

This models a stack of four parallel cutouts on a toy stage. Indexing a sprite
uses the same 32 by 32 registration grid on every plane. Colors are packed RGB.
All artwork below comes from the little drummer's own joints and patterns.
"""
from functools import lru_cache
from math import dist

FPS,HOLD,FRAMES=60,12,4
CYCLE=HOLD*FRAMES
END=2*CYCLE-1
CHANGE=30
SIZE=32
ORDER=('back','body','front','hat')
CASES=('body','held','front_first','back_last','matched','swap_hat','swap_coat')
HATS=(0xffbf37,0x78eeef,0xff8eba,0xbec2ff,0xacdf54)
COATS=(0x098f92,0xd54c5e,0x6855b6,0x397bc2,0x41834c,
       0xba6025,0xa14383,0x517b93,0x9d8525,0x4563a1)
INK,BRASS,WOOD,IVORY=0x24243d,0xffcf63,0xe88a54,0xfff0cf
# Inclusive bounds in the same grid. The drum is a stage prop, not clothing.
DRUM=(25,21,30,27)
BOB=(2,1,0,1)
CUFF=((21,19),(22,14),(21,10),(22,16))
HAND=((23,20),(24,13),(23,9),(24,16))
MALLET=((27,19),(27,10),(25,4),(28,14))
PROBES={'shin':(10,24),'chest':(13,19)}


def _index(i,n):
    if type(i)!=int or not 0<=i<n:
        raise ValueError('Bad drummer index')
    return i


def _at(x,y):
    return _index(y,SIZE)*SIZE+_index(x,SIZE)


def _line(a,b):
    x,y=a
    u,v=b
    n=max(abs(u-x),abs(v-y))
    if not n:
        return [a]
    return [(x+round((u-x)*i/n),y+round((v-y)*i/n)) for i in range(n+1)]


def _arm(i):
    return frozenset(_at(x+dx,y+dy)
                     for x,y in _line((16,15+BOB[i]),CUFF[i])
                     for dx in (-1,0,1) for dy in (-1,0,1))


@lru_cache(None,typed=True)
def sprite(part,i,option=0):
    """All layers share the foot anchor. A costume includes a back and a front."""
    _index(i,FRAMES)
    if part not in ORDER:
        raise ValueError('Bad part')
    _index(option,1 if part=='body' else len(HATS) if part=='hat' else len(COATS))
    cells=[0]*(SIZE*SIZE)
    def box(x,y,u,v,c):
        for b in range(y,v+1):
            for a in range(x,u+1):
                cells[_at(a,b)]=c
    b=BOB[i]
    if part=='body':
        for x in (9,14):
            box(x,22,x+2,29,0x516184)
            box(x,26,x+2,26,BRASS)
            box(x-1,29,x+3,30,INK)
        box(9,15+b,16,22,WOOD)
        box(7,15+b,9,19+b,0x9d5639)
        box(7,19+b,9,20+b,IVORY)
        box(11,13+b,14,16+b,BRASS)
        box(8,7+b,17,13+b,WOOD)
        box(9,8+b,17,12+b,IVORY)
        box(7,10+b,8,12+b,BRASS)
        box(11,9+b,11,10+b,INK)
        box(15,9+b,15,10+b,INK)
        box(17,11+b,18,11+b,BRASS)
        box(13,12+b,15,12+b,INK)
        for k in _arm(i):
            cells[k]=WOOD
        for a,c in ((CUFF[i],HAND[i]),(HAND[i],MALLET[i])):
            for x,y in _line(a,c):
                cells[_at(x,y)]=BRASS
        x,y=HAND[i]
        box(x-1,y-1,x+1,y+1,IVORY)
        x,y=MALLET[i]
        box(x-1,y-1,x+1,y+1,0xff695a)
    elif part=='hat':
        c=HATS[option]
        box(7,6+b,18,7+b,c)
        box(9,3+b,16,5+b,c)
        box(9,5+b,16,5+b,INK)
        jewel=10+(0,1,3,2)[i]
        box(jewel,4+b,jewel+1,5+b,IVORY)
        # Distinct crown shapes remain distinguishable in a small thumbnail.
        for x,h in enumerate(((0,0,1,2,2,1,0,0),(2,2,1,1,1,1,2,2),
                              (0,0,0,1,1,2,2,2),(1,1,1,1,1,1,1,1),
                              (2,1,0,0,0,0,1,2))[option]):
            box(9+x,3+b-h,9+x,3+b,c)
    else:
        c=COATS[option]
        trim=IVORY if option%2 else BRASS
        if part=='back':
            # Two swinging coat tails cross the legs but belong behind them.
            swing=(0,1,2,-1)[i]
            box(8,15+b,16,22,c)
            for j in range(6):
                left=7-(swing+j)//3
                right=17+(swing+j)//4
                box(left,21+j,11,21+j,c)
                box(13,21+j,right,21+j,c)
                box(left,21+j,left,21+j,trim)
                box(right,21+j,right,21+j,trim)
        else:
            box(9,15+b,16,22,c)
            box(7,15+b,9,18+b,c)
            box(7,18+b,9,18+b,trim)
            box(12,15+b,12,22,trim)
            box(10,21,15,21,INK)
            box(12,21,13,21,trim)
            box(10+option%5,18,10+option%5,19,trim)
            for k in _arm(i):
                cells[k]=c
            x,y=CUFF[i]
            box(x-1,y-1,x+1,y+1,trim)
    return tuple(cells)


def compose(layers):
    """Return the color and last opaque owner of each cell in the given order."""
    colors=[0]*(SIZE*SIZE)
    owners=[0]*len(colors)
    for row in layers:
        part=row['part']
        code=ORDER.index(part)+1
        for k,c in enumerate(sprite(part,row['index'],row['option'])):
            if c:
                colors[k],owners[k]=c,code
    return tuple(colors),tuple(owners)


def runs(layers):
    """Horizontal strips per plane for the 3D stage: depth, x, y, length, RGB."""
    for layer in layers:
        cells=sprite(layer['part'],layer['index'],layer['option'])
        for y in range(SIZE):
            x=0
            while x<SIZE:
                c=cells[y*SIZE+x]
                a=x
                x+=1
                while x<SIZE and cells[y*SIZE+x]==c:
                    x+=1
                if c:
                    yield layer['depth'],a,y,x-a,c


def layers_for(case,index,hat,coat):
    orders={'body':('body',),'front_first':('back','front','body','hat'),
            'back_last':('body','back','front','hat')}
    return [dict(part=name,depth=d,index=0 if case=='held' and name!='body' else index,
                 option=0 if name=='body' else hat if name=='hat' else coat)
            for d,name in enumerate(orders.get(case,ORDER))]


def frame(case,tick,hat=0,coat=0):
    if case not in CASES:
        raise ValueError('Bad stage case')
    _index(tick,END+1)
    _index(hat,len(HATS))
    _index(coat,len(COATS))
    i=tick//HOLD%FRAMES
    if tick>=CHANGE:
        if case=='swap_hat':
            hat=(hat+1)%len(HATS)
        if case=='swap_coat':
            coat=(coat+1)%len(COATS)
    layers=layers_for(case,i,hat,coat)
    colors,owners=compose(layers)
    probe={name:ORDER[owners[_at(*xy)]-1] for name,xy in PROBES.items()}
    sleeve=None if case=='body' else 0 if case=='held' else i
    x,y=MALLET[i]
    contact=DRUM[0]<=x<=DRUM[2] and y+2==DRUM[1]
    return dict(case=case,tick=tick,index=i,layers=layers,
                hand=list(HAND[i]),mallet=list(MALLET[i]),contact=contact,
                strike=contact and tick%HOLD==0,
                armEnd=list(CUFF[i]),cuff=None if sleeve is None else list(CUFF[sleeve]),
                cuffError=None if sleeve is None else dist(CUFF[i],CUFF[sleeve]),
                bareArm=sum(owners[k]==2 for k in _arm(i)),probes=probe,
                visible={part:owners.count(k+1) for k,part in enumerate(ORDER)},
                occupied=sum(bool(c) for c in colors))


def report():
    def change(case):
        before,after=(frame(case,t) for t in (CHANGE-1,CHANGE))
        pairs=list(zip(before['layers'],after['layers']))
        a,b=(compose(f['layers'])[0] for f in (before,after))
        return dict(indices=[before['index'],after['index']],
                    parts=[r['part'] for r,s in pairs if r!=s],
                    changedCells=sum(x!=y for x,y in zip(a,b)))
    h,c,n=len(HATS),len(COATS),FRAMES
    held=frame('held',2*HOLD)
    matched=frame('matched',2*HOLD)
    return dict(fps=FPS,ticksPerPose=HOLD,cycle=CYCLE,swapTick=CHANGE,size=SIZE,
                order=list(ORDER),drum=list(DRUM),strikeTicks=[t for t in range(CYCLE)
                                                               if frame('body',t)['strike']],
                raised={k:[held[k],matched[k]] for k in ('armEnd','cuff','cuffError','bareArm')},
                probes={case:frame(case,2*HOLD)['probes']
                        for case in ('front_first','back_last','matched')},
                changes={case:change(case) for case in ('swap_hat','swap_coat')},
                counts=dict(hats=h,coats=c,poses=n,outfits=h*c,fullBody=h*c*n,
                            body=n,hatFrames=h*n,coatFrames=2*c*n,layerFrames=n+h*n+2*c*n,
                            addCoatFull=h*n,addCoatLayers=2*n,addHatFull=c*n,addHatLayers=n),
                scope='Toy drummer. Count one grid per part per pose, both coat planes separately. '
                      'No estimate of labor, memory, or the internals of a game or mod.')
