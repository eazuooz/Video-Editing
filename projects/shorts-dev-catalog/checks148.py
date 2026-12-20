"""Raw plaza readback contract. Per-observer masks never use caption pixels."""
from math import isclose
import phase148
import score148 as score


def expected(row):
    state=score.expected(row)
    assert state['groups'][4]==3 and state['groups'][5]==2
    for j in range(2):
        a,b=row['viewers'][j],row['targets'][j]
        assert a!=b and state['visible'][6*j+a]
        assert state['visible'][6*j+b]==state['rules'][j]&1
        if state['coincident']:
            assert not (state['visible'][6*j] and state['visible'][6*j+2])
        for k,(w,h) in enumerate(((67,54),(67,54),(67,54),(60,45),(54,60),(54,60))):
            u,v=score.point(state,j,k)
            assert 275<=u-w and u+w<=1032 and score.BASE[j]-170<=v-h<v+h<=score.BASE[j]+170
    return state


def assess(row,i,trace,report_model):
    assert report_model==phase148.report()
    assert trace['frame']==i and trace['pose']==row
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert (trace['cx'],trace['cz'],trace['span'])==(0,0,1080)
    assert isclose(trace['elevation'],53.130102354,abs_tol=.0001)
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    want=expected(row)
    state=trace['state']
    assert state.keys()==want.keys()
    for k,v in want.items():
        if k=='wheelRadians':
            assert isclose(state[k],v,abs_tol=.0001)
        else:
            assert state[k]==v,(i,k,state[k],v)
    pixels,safe,rgb=(trace[k] for k in ('pixels','safe','colours'))
    assert all(len(trace[k])==32 for k in ('left','top','right','bottom','pixels','safe','colours'))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(0<=s<=n and 0<=c<=n for s,n,c in zip(safe,pixels,rgb))
    flags=[]
    def check(test,*msg):
        if not test:
            flags.append([i,*msg])
    check(trace['badIndicators']==0,'Incorrect check or cross colour',trace['badIndicators'])
    check(safe[31]==pixels[31]==2*184*8*row['aim'],'Target command lights',pixels[31])
    check(rgb[31]==184*8*sum(state['locks']),'Accepted target commands',rgb[31])
    panels=[]
    for j,y in enumerate(score.BASE):
        start=15*j
        def inspect(local,present,count,colour=0,rect=None,centre=None):
            tag=start+local
            n=pixels[tag]
            if not present:
                check(n==0,'Unexpected pixels',tag,n)
                return
            check(safe[tag]==n and n>=count,'Coverage',tag,n,safe[tag],count)
            check(rgb[tag]>=colour,'Colour',tag,rgb[tag],colour)
            l,t,r,b=(trace[key][tag]+int(key in ('right','bottom'))
                     for key in ('left','top','right','bottom'))
            check(28<=l<r<=1052 and y-183<=t<b<=y+183,'Panel breach',tag,l,t,r,b)
            if rect:
                x,z,w,h=rect
                check(x-w<=l<r<=x+w and z-h<=t<b<=z+h,'Bounds',tag,l,t,r,b,rect)
            if centre:
                x,z,dx,dz=centre
                check(abs((l+r)*.5-x)<=dx and abs((t+b)*.5-z)<=dz,
                      'Centre',tag,(l+r)*.5,(t+b)*.5,x,z)
        for k,(required,tint,w,h) in enumerate((
                (4300,550,56,45),(4300,550,56,45),(4300,550,56,45),
                (3600,1400,48,34),(2100,360,37,55),(900,380,46,52))):
            x,z=score.point(state,j,k)
            inspect(k+1,state['visible'][j*6+k],required,tint,(x,z,w,h),(x,z,8,10))
        inspect(7,True,1700,rect=(979,y-68,43,45),centre=(979,y-68,14,16))
        for k in range(3):
            inspect(8+k,True,235,235,centre=(75,y-16+k*62,3,3))
        target=row['targets'][j]
        x,z=score.point(state,j,target)
        inspect(11,state['visible'][j*6+target],555,centre=(x,z,2,2))
        inspect(12,state['locks'][j],1120,770,centre=(x,z,2,2))
        inspect(13,state['blocked'],360,360,centre=(596,y+56,2,2))
        inspect(14,j==0 and row['drive'],2200,160,rect=(650,y+148,312,17))
        inspect(15,True,75000,centre=(150,y,1,1))
        panels.append(dict(observer=score.NAMES[row['viewers'][j]],test=score.NAMES[target],
                           rules=state['rules'][j],lock=state['locks'][j],
                           pixels=pixels[start+1:start+16],colours=rgb[start+1:start+16]))
    return dict(frame=i,id=row['id'],view=row['view'],clock=row['clock'],mode=score.MODES[row['mode']],
                state=state,panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Readback orientation changed')
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    def end(i):
        return trace[ids[i,60]]['state']
    # The raw images contain no text. Identical geometry and permissions
    # must give identical results even across separate groups of cues.
    for a,b in ((3,56),(11,46),(12,46),(21,22),(25,26),(34,35),(43,44),(49,50)):
        if image(a)!=image(b):
            flags.append([a,b,'Unexpected change'])
    for a,b in ((3,5),(12,13),(13,14),(16,17),(18,19),(22,23),(24,26),(27,28),
                (28,29),(30,32),(32,33),(33,35),(36,37),(37,38),(39,41),(42,44),(42,45),
                (46,47),(48,49),(51,53),(53,54)):
        if image(a)==image(b):
            flags.append([a,b,'Missing change'])
    for i in score.CHANGES:
        if image(i,29)==image(i,30):
            flags.append([i,'Group switch not seen'])
    assert end(3)['relations']==end(56)['relations']
    assert end(13)['x']==end(19)['x']==end(27)['x']==542
    assert end(13)['blocked']==end(19)['blocked']==1 and not end(27)['blocked']
    assert end(23)['want']==end(29)['want']==950
    assert end(23)['x']==542 and end(29)['x']==950
    assert end(28)['coincident'] and end(28)['x']==650
    assert end(50)['coincident'] and end(50)['x']==650
    assert end(23)['rules']==[6,6] and end(26)['rules']==[0,0]
    assert end(32)['locks']==[1,1] and end(35)['locks']==[0,0]
    assert end(38)['rules']==[0,1] and end(41)['rules']==[7,7]
    assert end(44)['rules']==end(53)['rules']==[1,0]
    return dict(ruleBits={'visible':1,'solid':2,'targetable':4},
                examples={str(i):end(i) for i in (3,14,23,26,28,29,32,35,38,41,44,47,50,53,56)})
