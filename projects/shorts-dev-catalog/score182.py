"""Street experiment, sampling explicitly around arrival, puddle and roof events."""
import rain182 as model
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60)for i in VIEWS)
SCENES=["dry","drop","drop","twins","same","scatter","scatter","dry","dark","reflect","pool","ripple","splash","splash","leak","storm","dry","storm"]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid lesson clock')
    view=VIEWS[i]
    case=SCENES[view-1]
    cuts=(0,20,40,60)
    if view in (2,3,4,5):cuts=(0,1,30,40)
    if view in (12,13,14):cuts=(39,40,46,54)
    if view in (15,16):cuts=(10,24,35,40)
    a,b=cuts[i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    row=model.frame(case,t)
    # Render references pass only the frame clock to C#. The two clocks are independent.
    return dict(id=i,view=view,tick=tick,clock=t,caseName=case,**{k:v for k,v in row.items()if k!='drops'})


def expected(row):
    if row!=pose(row['id'],row['tick']):raise ValueError('Clock mismatch')
    values=model.frame(row['caseName'],row['clock'])
    drops=values['drops']
    return dict(total=len(drops),under=values['below'],hits=values['hits'],first=drops[0]['y'],
                rings=sum(bool(d['radius']) for d in drops),sparks=sum(bool(d['spray']) for d in drops),
                y2=drops[1]['y']if len(drops)>1 else -1,
                reach=sum(d['x']-d['y']+3*d['z']+5*d['radius']+7*d['spray']for d in drops))


def poses():
    rows=[]
    for i in VIEWS:
        seq=[pose(i,t) for t in range(61)]
        phase={0,15,30,45,60}
        if VIEWS[i] in (3,4,5,12,13,14,15,16):
            for t in range(1,61):
                v=seq[t]['clock']
                if v!=seq[t-1]['clock'] and v in (30,40,41,46,52):phase.update([t-1,t])
        rows.extend(seq[t] for t in sorted(phase))
    return rows
