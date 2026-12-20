"""Validate the independent native swing integration, candidate scores and projected marks."""
from math import isclose
import score195 as score
import swing195 as model


def geometry(row):
    v,i,t=row['view'],row['id'],row['tick']
    f=score.expected(row)
    out=dict(plane=[],rays=[],hits=[],scores=[],selected=-1,probes=[],centres=[],camera=[])
    tags=[]
    if row['depth']:
        n=0 if i==6 else t//20 if i==7 else 3
        for j in range(-n,n+1):
            ray=model.ray(row['depth'],j)
            out['plane'].extend(ray['plane'])
            if ray['hit'] is not None:
                out['hits'].extend(ray['hit'])
                out['rays'].append(j)
        out['probes']=[540,839]
        tags=[19]
    elif v in (4,5):
        out['selected']=0
        for j,c in enumerate(model.candidates()):
            out['scores'].extend(c['point']+[c[key] for key in ('direction','length','tilt','score')])
            if i>14 or i==14 and t>=30:
                x,y,z=[780*(a-b) for a,b in zip(c['point'],model.box(3))]
                out['probes'].extend([306+.8*x-.6*z,530+.3*x-.75**.5*y+.4*z])
                tags.append(20+j)
    else:
        cam=score.lens(row)
        out.update(camera=cam,theta=f['angle'])
        for key in ('position','velocity','acceleration','bottom'):
            out[key]=dict(zip('xyz',f[key]))
        for key in ('pull','visible','length','omega','clearance'):
            out[key]=f[key]
        for k in ('latch','pivot','position','bottom'):
            out['centres'].extend(score.project(cam,f[k]))
        if v not in score.PLAN:
            count=2 if f['pivot']!=f['latch'] and v!=1 else 1
            out['probes']=out['centres'][:2*count]
            tags=[7,8][:count]
    return out,tags


def validate(data,want):
    for k,value in want.items():
        a=data[k]
        if k in ('rays','selected'):
            assert a==value,(k,a,value)
        elif type(value)==list:
            tol=.002 if k in ('centres','probes') else .00005
            assert all(isclose(x,y,abs_tol=tol) for x,y in zip(a,value,strict=True)),(k,a,value)
        elif type(value)==dict:
            assert all(isclose(a[j],x,abs_tol=.00002) for j,x in value.items()),(k,a,value)
        else:
            assert isclose(a,value,abs_tol=.00002),(k,a,value)


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert (report['g'],report['radius'],report['end'])==(9.81,.25,105)
    state=trace['state']
    geo,tags=geometry(row)
    validate(state,geo)
    px,safe,x0,y0,x1,y1=(trace[p] for p in ('pixels','safe','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,x0,y0,x1,y1))
    assert all(type(n)==int and n>=0 for n in px+safe)
    assert sum(px)==1080**2 and sum(safe)==1024*780
    flags=[]
    def require(ok,reason,*info):
        if not ok:
            flags.append([i,reason,*info])
    def box(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def centre(tag,x,y,tol=1.5):
        require(abs(x0[tag]+x1[tag]+1-2*x)<2*tol and abs(y0[tag]+y1[tag]+1-2*y)<2*tol,
                'Projection',tag,[x,y],box(tag))
    for tag in range(1,40):
        require(px[tag]==safe[tag],'Outside guide',tag,px[tag],safe[tag])
        if px[tag]:
            x,y,r,b=box(tag)
            require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                    'Safe bounds',tag,box(tag))
    v=row['view']
    require(trace['tags']==tags,'Wrong attachment, pivot or face',trace['tags'],tags)
    palette={7:0xffcf56,8:0x4df5e2,19:0xffcf56,20:0x102332,21:0x102332,22:0x102332}
    require([palette[k] for k in tags]==trace['tones'],'Missing or occluded marker')
    if row['depth']:
        require(px[15]>1800 and px[16]>2600,'Fan or box missing')
        require((px[17]>120)==bool(geo['rays']),'Intersection markers',geo['rays'])
        if row['id']>=8:
            require(px[18]>250,'Gap ruler')
    elif v in (4,5):
        require(min(px[1:4])>20500,'Missing candidate face')
        require(min(px[20:23])>900 and px[12]>29000,'Score display')
        if row['id']==17:
            require(px[23]>2900,'No winning point')
    else:
        x,y=geo['centres'][4:6]
        centre(3,x,y,3)
        require(px[5]+px[6]>245 and min(px[5],px[6])>22,'Bear missing')
        require(px[24]>1100 and px[25]+px[26]>3400,'Bear detail missing')
        if v not in score.PLAN:
            require(px[7]>1180,'Visible cord')
            require((px[8]>600)==(8 in tags),'Pivot or guide missing')
        if v==6:
            require((px[9]>500)==(row['id']>=19) and (px[10]>500)==(row['id']==20),'Force arrows')
        if v in (16,17):
            require(px[13]>3200 and px[14]>10000,'Cord length comparison missing')
        if v in (14,15):
            require(px[11]>450,'Bottom clearance marker')
    require(px[32]>=1300,'Reference box')
    centre(32,85,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,probes=trace['tags'],reading=state),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        if image(i,29)==image(i,30):
            flags.append([i,'Missing transition'])
    for i in (5,7,21,22,23,24,25,27,28,34,35,38,40,43,44,46,50,52,56):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Motion not visible'])
    for a,b in (((8,60),(9,0)),((25,60),(40,60)),((32,60),(33,0)),((35,60),(56,60)),
                ((38,0),(39,0)),((47,60),(46,60))):
        if image(*a)!=image(*b):
            flags.append([a,b,'Replay drift'])
    return dict(search=[ids[8,60],ids[11,60],ids[17,60]],forces=ids[20,60],
                sides=[ids[25,60],ids[28,60]],pivot=[ids[31,t] for t in (29,30)],
                turns=[ids[i,60] for i in (35,38,40)],low=[ids[44,t] for t in (1,2,60)],
                length=[ids[i,60] for i in (46,50,52)],end=ids[56,60],
                note='Independent releases. Analytic bottom and first crossing sample kept separate.')
