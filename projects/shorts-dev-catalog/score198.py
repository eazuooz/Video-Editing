"""Two maps, a contact probe and a moving window at 60 Hz."""
import snow198 as model

VIEWS = {i:i//3 for i in range(3,57)}
KEYS = tuple((i,60)for i in VIEWS)
SCENES = ["press","lift","press","press","press","press","press","press","walk","walk","walk","walk","walk","walk","return","return","fill","fill"]
CUTS = [(0,30,60,90), (0,30,60,90), (0,18,48,90), (0,18,29,90),
        (30,60,90,105), (0,29,60,90), (0,29,30,72), (0,30,60,90),
        (30,59,60,86), (0,60,95,120), (120,120,120,120), (120,120,120,120),
        (90,105,120,121), (30,90,129,130), (130,133,139,150),
        (150,210,240,270), (30,60,100,120), (120,139,140,160)]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid lesson clock')
    view=VIEWS[i]
    a,b=CUTS[view-1][i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=t,caseName=SCENES[view-1])


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Inconsistent pose')
    return model.frame(row['caseName'],row['clock'])


def poses():
    for_all=[]
    for i in VIEWS:
        prev=-1
        for tick in range(61):
            row=pose(i,tick)
            if tick%15==0 or (row['clock']!=prev and row['clock'] in (
                29,30,31,59,60,61,89,90,91,119,120,121,129,130,131,132,133,134,138,139,140)):
                for_all.append(row)
            prev=row['clock']
    return for_all
