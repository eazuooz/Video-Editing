"""Three camera beats per mini-lesson. Keep holds before and after the switch."""
import courier178 as model

VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60)for i in VIEWS)
LEFT=['drift','hold','hold','tween','tween','path','path','path','direct','direct',
      'direct','path','path','drift','drift','drift','sample','drift']
RIGHT=['lock','tween','tween','sample','sample','path','path','path','blend','blend',
       'blend','path','path','lock','lock','lock','wide','lock']


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Outside comparison')
    v=VIEWS[i]
    a,b=LEFT[v-1],RIGHT[v-1]
    cut=(0,18,36,60)
    if v in (2,3,4,5,17):cut=(0,14,30,60)
    if v in (9,10,11):cut=(24,30,38,48)
    if v in (6,7,8,12,13):cut=(0,19,40,60)
    if v==8:cut=(0,40,59,60)
    start,end=cut[i%3:i%3+2]
    t=start+((end-start)*tick+30)//60
    left=model.frame(a,t)
    right=model.frame(b,t)
    if v==8 and i%3==2 and tick>=25:
        right.update(intent=-600,choice=model.find((75,83),-600))
    # On the left we query with the same pose, ignoring all travel.
    if a=='path':
        left.update(intent=0,choice=model.find((75,83),0))
    return dict(id=i,view=v,tick=tick,clock=t,left=left,right=right)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Bad pose')
    return dict(slide=row['left']['toe']-row['right']['toe'],
                offset=row['left']['hip']-row['right']['hip'],
                motion=row['right']['choice'],search=LEFT[row['view']-1]=='path')


def poses():
    rows=[]
    for i in VIEWS:
        seq=[pose(i,t) for t in range(61)]
        marks={0,15,30,45,60}
        for t in range(1,61):
            p,q=seq[t-1],seq[t]
            if p['clock']==q['clock'] and p['right']['choice']==q['right']['choice']:continue
            if q['clock'] in (6,14,24,30,36,38,45,54) and q['clock']!=seq[-1]['clock']:
                marks.add(t)
            if abs(q['left']['arm']-p['left']['arm'])>20 or p['right']['choice']!=q['right']['choice']:
                marks.update([t-1,t])
        rows.extend(seq[t] for t in sorted(marks))
    return rows
