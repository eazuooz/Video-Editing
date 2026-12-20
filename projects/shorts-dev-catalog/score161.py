"""Bookshop walk. One world track, different visibility choices."""
import veil161 as model

VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)
CASES=('front front solid','silhouette','front cut cut','mask','mask mask cut',
       'cut','cut','cut','fixed','cut','cut bothShelves bothShelves',
       'bothShelves bothShelves cut','front','cut cut solid','solid solid silhouette',
       'silhouette silhouette cut','silhouette cut cut')
WINDOWS=((0,20,40,40),(40,60,85,105),(45,50,55,60),(60,60,60,60),
         (60,60,60,60),(60,60,60,60),(60,60,60,60),(60,60,60,60),
         (0,30,60,120),(0,30,60,120),(60,60,60,60),(60,60,60,60),
         (60,70,90,120),(25,45,65,65),(0,30,60,90),(40,60,60,60),(0,40,80,120))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid cue or phase')
    a,b=WINDOWS[VIEWS[i]-1][i%3:i%3+2]
    return dict(id=i,view=VIEWS[i],tick=tick,clock=a+((b-a)*tick+30)//60)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Incorrect sample')
    v=row['view']
    cases=CASES[v-1].split()
    case=cases[0] if len(cases)==1 else cases[row['id']%3]
    return model.frame(case,row['clock'],{7:.25,8:.75}.get(v,.5))


def poses():
    return [pose(i,t) for i,v in VIEWS.items()
            for t in ((0,15,30,45,60) if v in (1,2,9,10,13,15,16,17) else (0,30,60))]
