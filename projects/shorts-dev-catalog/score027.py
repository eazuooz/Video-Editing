"""All angles are in degrees. Open only the centre cell of the partition."""
def shot(i,t):
    t=round(max(0,min(1,t)),5)
    def ease(u):
        u=min(1,max(0,u))
        return round(u*u*(3-2*u),5)
    a=ease(t)
    view=next(j for j,(lo,hi) in enumerate([(3,8),(9,12),(14,18),(19,24),(25,29)])if lo<=i<=hi)
    yaw=gap=depth=light=0
    if view==0:
        yaw={5:90*a,6:90*(1-a),7:90*a,8:90}.get(i,0)
    if view==1:gap=a if i==12 else 0
    if view==2:
        gap=a if i==16 else int(i>=17)
        depth={15:a*7,16:7,17:7+7*a,18:14}.get(i,0)
    if view>=3:
        depth=1 if i<=20 else 1+2*a if i==21 else 3
        light=a if i==23 else int(i>=24)
        gap=a if i==25 else int(i>=26)
        if i==27:yaw=45*a
        if i==28:yaw=45*(1-a)
    return dict(id=i,view=view,t=t,yaw=yaw,gap=gap,depth=depth,light=light)

def samples():
    return [shot(i,t) for i in [*range(3,13),*range(14,30)]for t in (
        [0,.35,.68,1] if i in (5,7,15,17,21,25,27,29) else [0,1])]
