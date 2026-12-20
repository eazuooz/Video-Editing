"""Compare geometry, exact cell-centre tests and native readback separately."""
from math import cos,isclose,radians,sin
import score181 as score
import turn181 as model


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert report['card']==[14,20] and report['lensPx']==960 and report['pixelMetres']==.08
    f=score.expected(row)
    state=trace['state']
    v=row['view']
    assert state['face']==score.FACES.index(f['face']) and state['ink']==f['opaque']
    for k in ('front','edge','depthTest','blocked','visible'):
        assert state[k]==f[k],(k,i)
    for k in ('yaw','radius','width','height','bearing','heading'):
        assert isclose(state[k],f['camera'][k] if k in ('yaw','radius')
                       else f[k],abs_tol=.001),(k,i)
    centres=[]
    if f['front'] and f['width']>=45:
        for j,line in enumerate(f['rows']):
            for u,c in enumerate(line):
                if c!='.':
                    p=model.world(f['anchor'],f['right'],u+.5,j+.5)
                    centres.extend(model.project(f['camera'],p)[:2])
    expected=dict(eye=f['camera']['eye'],anchor=f['anchor'],boot=f['support'] or [],
                  corners=sum(f['screen'],[]),basePx=f['base'],centres=centres)
    for k,values in expected.items():
        tol=.002 if k in ('corners','basePx','centres') else .00001
        assert all(isclose(a,b,abs_tol=tol) for a,b in zip(state[k],values,strict=True)),(k,i)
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
    require(px[1:9]==trace['ink'],'Wrong courier colour')
    require(px[9]>55000 and sum(px[12:15])>13000,'Village or road missing',px[9],sum(px[12:15]))
    want=score.raster(f)
    require(trace['samples']==want,'Wrong colour or occlusion at a projected cell',
            [[j,a,b] for j,(a,b) in enumerate(zip(trace['samples'],want)) if a!=b][:5])
    area=sum(px[1:9])
    if not f['front'] or f['visible']==0 and row['kind']=='behind':
        require(area==0,'Expected no courier surface',area)
    elif f['visible']>0 and f['width']>=45:
        require(area>25*f['visible'],'Small courier area',area)
    if f['pillar'] and f['blocked']:
        require(px[11]>3000,'Missing foreground pillar')
    if v in (7,8,17):
        require(px[23]==36*sum(280-a.count('.') for a in score.ATLAS),'Four swatches')
    elif v==13:
        for tag,n in ((23,f['visible']),(24,len(f['blocked']))):
            require(abs(px[tag]-81*n)<=max(1,n*8),'Visibility inset',tag,n,px[tag])
    else:
        yaw=radians(f['camera']['yaw'])
        centre(20,906+77*sin(yaw),804+77*cos(yaw))
    if 3<=v<=6 or v==9:
        require(px[21]>=288,'Missing ruler')
    if v==10:
        x,y,_=model.project(f['camera'],f['support'])
        centre(26,x,y+20)
    require(px[32]>=1300,'Reference box')
    centre(32,84,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,cardWidth=state['width'],cardHeight=state['height'],
                face=f['face'],boot=state['boot'],total=state['ink'],centresVisible=state['visible'],
                centresBlocked=len(state['blocked']),nativeSamples=trace['samples']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.VIEWS:
        a,b=score.pose(i,0)['clock'],score.pose(i,60)['clock']
        if abs(b-a)>=10 and len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Movement not visible'])
        if i%3!=2 and image(i,60)!=image(i+1,0):
            flags.append([i,'Unexpected pose change'])
    for i in (11,25):
        if image(i,29)==image(i,30):
            flags.append([i,'Missing edge or sector switch'])
    if image(35,60)==image(36,0):
        flags.append(['Missing overlay counterexample'])
    for a,b in ((45,56),(46,55),(47,54)):
        if image(a,0)!=image(b,60) or image(a,60)!=image(b,0):
            flags.append([a,b,'Reverse orbit end points disagree'])
    return dict(edge=[ids[11,t] for t in (29,30)],billboard=ids[16,60],
                direction=[ids[25,t] for t in (29,30)],dolly=[ids[27,0],ids[28,60]],
                footing=[ids[30,t] for t in (0,15,30,45)],overlay=[ids[35,60],ids[36,0]],
                order=[ids[39,60],ids[42,60]],orbit=[ids[i,60] for i in (45,46,47)],
                note='Centre-ray tests and nearest native samples use different positions. Width is measured at ground level.')
