"""Check bell geometry, light and sound indicators, plots and both reception channels."""
from math import isclose

import bell136 as model
import score136 as score


def compare(actual,want,key='reading'):
    if isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),(key,actual,want)
        for k,v in want.items():
            compare(actual[k],v,key+'.'+k)
    elif isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),(key,actual,want)
        for j,v in enumerate(want):
            compare(actual[j],v,f'{key}[{j}]')
    elif type(want)==float:
        assert type(actual) in (int,float) and isclose(actual,want,abs_tol=.00012),(key,actual,want)
    else:
        assert type(actual)==type(want) and actual==want,(key,actual,want)


def expected(row):
    s=score.expected(row)
    v=row['view']
    x,y,h=s['bell']
    assert 28<x-.4*h and x+.6*h<1052 and 150<y-.83*h and y+.55*h<595
    assert all(210<=u<=910 for u in s['marks'])
    if v<=4:
        assert s['elapsed']<0 or s['elapsed']%800==0
        assert s['audible']==int(s['elapsed']>=s['arrival'])
        assert 234<=s['progress']<=856
    if v>=10:
        # Both markers belong to a single row of the score. They are never
        # implemented as events on two different 60 Hz pictures.
        assert row['clock']==0 and s['elapsed']==s['arrival']==-1
        assert max(s['lr'])-min(s['lr']) in (0,24)
        assert s['marks'][0]-s['marks'][1]==25*(s['lr'][0]-s['lr'][1])
    return s


def assess(row,i,trace,report_model):
    s=expected(row)
    v=row['view']
    assert report_model==score.REPORT and not report_model['audioRendered']
    compare(trace['pose'],row)
    compare(trace['state'],s,'state')
    compare([trace[k] for k in ('cx','cz','span','elevation')],[540.,0.,1080.,30.],'camera')
    compare(trace['seconds'],row['clock']/model.FPS,'seconds')
    assert trace['frame']==i and trace['bells']==1 and trace['orientation'] in (-1,1)
    pixels,safe=trace['pixels'],trace['safe']
    assert sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(len(trace[k])==32 for k in ('pixels','safe','left','right','top','bottom'))
    assert all(0<=a<=b for a,b in zip(safe,pixels))
    flags=[]
    def check(ok,*msg):
        if not ok:
            flags.append([i,*msg])
    def show(tag,minimum=1,visible=True):
        check(safe[tag]>=minimum if visible else pixels[tag]==0,
              'Visibility',tag,safe[tag],minimum if visible else 0)
    def size(t):
        return trace['right'][t]-trace['left'][t]+1,trace['bottom'][t]-trace['top'][t]+1
    def center(t,x,y,dx=2,dy=2):
        u=(trace['left'][t]+trace['right'][t]+1)*.5
        w=(trace['top'][t]+trace['bottom'][t]+1)*.5
        check(abs(x-u)<=dx and abs(y-w)<=dy,'Projection',t,u,w,round(x,2),round(y,2))
    for t in range(2,32):
        check(safe[t]==pixels[t],'Margin',t,safe[t],pixels[t])
    for t,y in ((30,189),(31,899)):
        show(t,220)
        center(t,992,y)
    x,y,h=s['bell']
    show(2,.10*h*h)
    center(2,x,y-.15*h,.14*h,.17*h)
    width,height=size(2)
    check(.35*h<=width<=.66*h and .60*h<=height<=1.2*h,'Bell bounds',width,height,h)
    show(3,2000)
    show(4,450,v<=9)
    show(5,550,v<=9)
    show(6,450,bool(s['flash']))
    for t,cy in ((7,320),(8,415)):
        show(t,1000,v<=4)
        if v<=4:
            center(t,856,cy)
    colours=[0xf8f5e9 if s['light'] else 0x1b344b,0x66f1d8 if s['audible'] else 0x1b344b] if v<=4 else []
    check(trace['lenses']==colours,'Lens colours',trace['lenses'],colours)
    show(9,650,bool(s['light']))
    if s['light']:
        center(9,s['progress'],499)
    for j,x in enumerate(s['marks']):
        show(10+j,850,v>4 or bool(s['light']))
        if v>4 or s['light']:
            center(10+j,x,score.ROWS[j])
        length=x-(210 if v<=4 else 280)
        if v<10 and length>20:
            show(12+j,10*(length-20))
            check(abs(size(12+j)[0]-(length-8))<=12,'Bar length',j,size(12+j)[0],length)
        elif v>=10 or length==0:
            show(12+j,visible=False)
    show(14,240,v==9)
    if v==9:
        center(14,760,799)
    show(15,1100,5<=v<=7)
    for t in (16,17):
        show(t,2400,v in (8,9))
        if v in (8,9):
            ht=size(t)[1]
            target=113 if t==16 else 60 if v==8 else 14
            check(abs(ht-target)<=4,'Tone envelope',t,ht,target)
    show(23,300,v in (8,9))
    for j,x in enumerate((451,629)):
        show(18+j,1800,v>=10)
        show(24+j,820,v>=10)
        if v>=10:
            center(18+j,x,397)
            center(24+j,x,397)
    show(20,950,v>=10)
    if v>=10:
        center(20,540,356)
    show(21,10000,v in (15,16))
    show(22,10000,v==16)
    show(26,1150,v>=10 and s['marks'][0]!=s['marks'][1])
    return dict(frame=i,id=row['id'],view=v,clock=row['clock'],state=trace['state'],
                lenses=trace['lenses'],visible=safe[2:]),flags


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Orientation changed')
    def same(a,b):
        return hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']
    for i,v in score.VIEWS.items():
        if (score.VIEWS.get(i+1)==v and i!=37) or i==5:
            if not same((i,60),(i+1,0)):
                flags.append([i,'Changed shared boundary'])
    for a,b,label in ((3,4,'Strike'),(7,8,'Near'),(10,11,'Far'),(13,14,'400 m'),
                      (17,20,'Distance change'),(20,23,'Design choice'),(26,29,'High partial'),
                      (37,38,'Change side'),(41,44,'Front vs back'),(47,50,'Ear diagrams')):
        if same((a,60),(b,60)):
            flags.append([a,b,label])
    if not same((35,60),(53,60)):
        flags.append('Right bearing illustration changed')
    def state(i):
        return trace[ids[i,60]]['state']
    measured=dict(received=[state(i)['audible'] for i in (7,8,10,11,13,14)],
                  onsets=[state(i)['arrival'] for i in (8,11,14)],
                  levels=[state(i)['values'] for i in (17,20,23,26,29)],
                  lr=[state(i)['lr'] for i in (35,38,41,44,53)])
    compare(measured,dict(received=[0,1,0,1,0,1],onsets=[4800,48000,55977],
                          levels=[[0.,52.04119983],[0.,20.],[20.,8.],[0.,-6.],[0.,-24.]],
                          lr=[[4812,4788],[4788,4812],[4800,4800],[4800,4800],[4812,4788]]),
            'teaching examples')
    return measured
