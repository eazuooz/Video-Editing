"""A centred physical section, with the camera angle changed only above the slice."""
import paw202 as model
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60)for i in VIEWS)
SCENES=["compare","stamp","stamp","light","light","clip","clip","move","draw","cut","probe","compare","turn","turn","probe","open","open","open"]
CUTS=[(0,20,40,60),(0,20,40,60),(0,20,40,60),(0,10,20,28),(28,39,40,80),
      (120,60,15,0),(0,75,100,120),(0,60,120,120),(0,59,119,150),(0,10,90,120),
      (0,60,105,120),(0,30,60,90),(0,60,100,150),(30,80,120,150),
      (0,60,100,120),(0,139,140,160),(140,150,160,180),(0,0,0,140)]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid lesson clock')
    view=VIEWS[i]
    a,b=CUTS[view-1][i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    case={54:"stamp",55:"compare"}.get(i,SCENES[view-1])
    return dict(id=i,view=view,tick=tick,clock=t,caseName=case)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unexpected teaching pose')
    return model.frame(row['caseName'],row['clock'])


def poses():
    rows=[]
    for i in VIEWS:
        prev=None
        for t in range(61):
            row=pose(i,t)
            if t%15==0 or (row['clock']!=prev and row['clock'] in (39,40,41,59,60,61,119,120,121,139,140,141)):
                rows.append(row)
            prev=row['clock']
    return rows
