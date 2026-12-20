"""One new star; compare a full register, a closed gate and early redemption."""
import carry170 as model

VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)

# The score only sends the action and the playhead. Unity computes the actual lamps.
SCRIPT=[
 ('show',255,0,60),('show',255,60,120),('show',0,0,30),
 ('show',0,0,30),('wrap',0,0,180),('show',1,0,45),
 ('wrap',1,0,35),('wrap',1,35,155),('show',2,0,60),
 ('wrap',2,0,180),('wrap',3,0,35),('wrap',3,35,180),
 ('powers',0,0,4),('powers',0,4,7),('show',128,0,80),
 ('show',127,0,80),('show',127,80,150),('show',255,0,60),
 ('show',255,0,70),('down',255,0,255),('show',0,0,70),
 ('extend',255,0,36),('extend',255,36,110),('extend',255,110,119),
 ('extend',255,119,125),('extend',255,125,160),('extend',255,160,180),
 ('wrap',255,0,145),('wrap',255,145,180),('stop',255,0,43),
 ('stop',255,43,180),('show',255,0,60),('show',255,60,120),
 ('wrap',255,0,145),('print',0,0,0),('print',0,0,0),
 ('wrap',255,0,105),('wrap',255,105,179),('print',2,0,0),
 ('print',2,0,1),('print',2,1,2),('print',0,0,0),
 ('print',0,0,1),('print',0,1,1),('print',0,1,256),
 ('print',0,256,256),('guard',0,0,0),('show',255,0,60),
 ('show',255,60,120),('award',99,0,40),('award',99,40,130),
 ('award',99,130,180),('award',99,180,180),('award',99,180,180)
]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid cue or phase')
    mode,value,a,b=SCRIPT[i-3]
    return dict(id=i,view=VIEWS[i],tick=tick,mode=mode,start=value,clock=a+((b-a)*tick+30)//60)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Bad sample')
    mode,v,t=row['mode'],row['start'],row['clock']
    if mode in model.MODES:
        a=model.frame(v,mode,t)
        return dict(bits=a['bits'],ninth=a['ninth'],carry=a['outgoing'],reward=a['reward'],
                    blocked=a['blocked'],visible=a['visible'],stamps=-1)
    stamps=-1
    if mode in ('print','guard'):
        stamps=min(t,model.loop_count(v,mode=='guard'))
        v=(v-stamps)%256
    elif mode=='powers':
        v=1<<t
    elif mode=='down':
        v-=t
    return dict(bits=model.lamps(v),ninth=0,carry=0,reward=0,blocked=False,visible=v,stamps=stamps)


def poses():
    result=[]
    for i in VIEWS:
        seq=[pose(i,t) for t in range(61)]
        keys={0,15,30,45,60}
        if i not in (22,47):
            for t in range(1,61):
                if expected(seq[t-1])!=expected(seq[t]):
                    keys.update((t-1,t))
        if i==47:
            keys.update((1,59))
        result.extend(seq[k] for k in sorted(keys))
    return result
