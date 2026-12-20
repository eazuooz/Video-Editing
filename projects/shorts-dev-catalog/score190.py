"""Each group of three cues shares one light sweep or turn."""
from brick190 import MODES,frame
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60)for i in VIEWS)
SCENES=["plain:plain","albedo:plain","plain:arrows","arrows:map","albedo:map","map:decoded","plain:lit","plain:lit","plain:lit","plain:lit","lit:reversed","sticker:badge","map:badge","turn:turn","turn:carved","turn:carved","plain:lit","turn:carved"]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid lesson clock')
    view=VIEWS[i]
    case=SCENES[view-1]
    cuts=(0,20,40,60)
    if view in (8,9): cuts=(0,0,0,0)
    if view==10: cuts=(0,30,60,60)
    if view==16: cuts=(0,55,60,60)
    a,b=cuts[i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=t,caseName=case)


def expected(row):
    if row!=pose(row['id'],row['tick']):raise ValueError('Clock mismatch')
    modes=row['caseName'].split(':')
    return dict(modes=[MODES.index(m) for m in modes],
                yaw10=[frame(m,row['clock'])['yaw10'] for m in modes])


def poses():
    return [pose(i,t)for i in VIEWS for t in (0,15,30,45,60)]
