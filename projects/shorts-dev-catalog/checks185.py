"""Native checks for the two-island experiment. Read back lit segments and projected cells."""
from math import isclose
import score185 as score


BITS=(63,6,91,79,102,109,125,7,127,111)


def digits(row):
    e=score.expected(row)
    if row['view'] in score.MACHINE:
        output=f"{e['readout']:02d}".rjust(4)
        output+=''.join(item['digits'] for item in e['frame']['calls']).ljust(8)
    elif row['view']==15:
        output='1754' if row['id']==47 and row['tick']>=30 else '17  '
    else:
        output=''
    return [BITS[int(d)] if d!=' ' else 0 for d in output]


def position(obj):
    return -1 if obj is None else 24+obj['x']+7*obj['z']


def height(n):
    return 0. if not n else .1+.31*n


def geometry(row):
    e=score.expected(row)
    centres,marks=[],[]
    for j,grid in enumerate(e['grids']):
        cam=score.camera(row,j)
        for k,h in enumerate(grid):
            centres.extend(score.project(cam,k%7-3,height(h),k//7-3))
        if row['id']==44 or row['id']==43 and row['tick']>=30:
            for k in e['diff']:
                marks.extend(score.project(cam,k%7-3.2,height(grid[k]),k//7-3))
    return dict(calls=[c['value'] for c in e['frame']['calls']],panels=len(e['panels']),
                grid=sum(e['grids'],[]),readout=e['readout'],variants=e['variants'],
                tree=[position(a['tree']) for a in e['panels']],
                enemy=[position(a['enemy']) for a in e['panels']],
                centres=centres,markers=marks,diff=e['diff'])


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert (report['seed'],report['mul'],report['add'],report['mod'])==(17,21,17,100)
    state=trace['state']
    geo=geometry(row)
    for k,expected in geo.items():
        if k in ('centres','markers'):
            assert all(isclose(a,b,abs_tol=.002) for a,b in zip(state[k],expected,strict=True)),(k,i)
        else:
            assert state[k]==expected,(k,i,state[k],expected)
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
    require(trace['digits']==digits(row),'Incorrect decimal display',trace['digits'],digits(row))
    assert len(state['pins'])==14*len(digits(row))
    assert len(trace['samples'])==len(geo['grid'])
    for j in range(geo['panels']):
        tag=1+9*j
        require(px[tag]>32000,'Water missing',j,px[tag])
        for offset,name in ((5,'tree'),(6,'enemy')):
            k=geo[name][j]
            if k<0:
                require(px[tag+offset]==0,'Unexpected object',name,j)
                continue
            size=px[tag+offset]
            require(size>900,'Missing object',name,j,size)
            x,y=geo['centres'][j*98+k*2:j*98+k*2+2]
            l,t,r,b=box(tag+offset)
            require(l<=x<=r and t<=y<=b+4,'Ground contact',name,j,[x,y],box(tag+offset))
        for k,n in enumerate(geo['grid'][49*j:49*(j+1)]):
            if not n:
                continue
            actual=trace['samples'][49*j+k]
            allowed={tag+1+n,tag+5,tag+6,tag+7,tag+8}
            if v in (6,7,8):
                allowed.add(20)
            require(actual in allowed,'Wrong top surface',j,k,n,actual)
    if geo['markers']:
        require(trace['marks']==[9]*16+[18]*16,'Changed cell markers')
    else:
        require(not trace['marks'],'Unexpected changes')
    if v in score.MACHINE:
        require(px[21]>5000 and px[23]>9000,'Unlit generator')
    if v==9:
        if geo['variants']:
            require(min(px[25],px[26],px[27])>1500,'Room geometry')
        if row['id']==29:
            require(px[28]>4500,'Missing connections')
    require(px[32]>=1300,'Reference box')
    centre(32,84,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,readout=geo['readout'],digits=trace['digits'],
                draws=geo['calls'],levels=geo['grid'],tree=geo['tree'],enemy=geo['enemy'],
                diff=geo['diff'],samples=trace['samples'],marks=trace['marks']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        if image(i,29)==image(i,30):
            flags.append([i,'Missing transition'])
    for i in (*score.MOVES,26,28):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Movement not visible'])
    for a,b in (((3,0),(5,60)),((13,60),(14,60)),((31,60),(54,60)),((35,60),(56,60)),
                ((38,60),(42,0)),((49,60),(52,60)),((51,0),(48,0))):
        if image(*a)!=image(*b):
            flags.append([a,b,'Island replay mismatch'])
    return dict(four=ids[13,60],repeat=ids[14,60],land=[ids[i,60] for i in (17,20,23,25)],
                order=[ids[38,60],ids[41,60]],changed=ids[44,60],isolated=[ids[49,60],ids[52,60]],
                objects=[ids[54,60],ids[56,60]],note='Synthetic rules. The clock represents explanatory playback only.')
