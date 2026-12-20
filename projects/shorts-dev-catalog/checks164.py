"""Independent pose, attachment, water, contact and screen checks for the two rigs."""
import math
import pivot164 as model

import score164 as score


def compare(actual,want,field='reading'):
    if isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),field
        for a,b in zip(actual,want):
            compare(a,b,field)
    elif isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),field
        for k,v in want.items():
            compare(actual[k],v,k)
    elif type(want)==float:
        assert type(actual) in (float,int) and math.isclose(actual,want,abs_tol=0.00001),(field,actual,want)
    else:
        assert type(want)==type(actual) and want==actual,(field,actual,want)


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Different pivot model')
    return [score.state(row,j) for j in range(2)]


def points(r):
    return list(zip(r['x'],r['y'],strict=True))


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    for j,r in enumerate(expected(row,score.MODEL)):
        p=points(r)
        def fit(pt,margin):
            x,y=score.project(r,j,*pt)
            assert 282+margin<x<1039-margin and abs(y-score.BASE[j])+margin<183,(row,j,pt,x,y)
        dish=r['device']=='bowl'
        coupling=r['device']=='link'
        dist=.066 if dish else .275
        compare(math.dist(p[0],p[1]),dist)
        compare(math.dist(p[1],p[2]),dist)
        compare(r['orangeDeg']-r['blueDeg'],r['angle'])
        if r['name']=='rigid':
            compare(r['angle'],0.)
        for pt in p[:3]:
            fit(pt,24 if dish else 48)
        if dish:
            assert len(p)==11
            for pt in p[3:]:
                fit(pt,12)
            if score.focus(row,j)=='lip':
                fit(p[3],27)
            compare(p[7][1],p[8][1])
            assert p[3][1]>=p[7][1]-model.EPS
            # Integrate the visible polygon, independent of the timing law.
            water=[p[7],p[4],p[5],p[8]]
            area=abs(sum(x*v-y*u for (x,y),(u,v) in zip(water,water[1:]+water[:1])))/2
            compare(r['remaining'],float(area*model.DEPTH*1e6))
            compare(r['remaining']+r['loss'],1200.)
            if r['name']=='hinged':
                compare(r['blueDeg'],0.)
                compare(r['loss'],0.)
        elif coupling:
            assert len(p)==5
            if row['view']==9:
                for k in (0,1):
                    x,y=p[3+k]
                    fit((x+(2*k-1)*.206,y),9)
                    compare(math.dist(p[k*2],(x,y)),.11*(1-row['slide'][k]/60))
        else:
            assert len(p)==9 and p[1]==p[4]
            for a,b in zip(p[3:5],p[4:6]):
                compare(math.dist(a,b),model.ARM)
            for k,w in enumerate(p[3:6]):
                fit(w,model.RADIUS*r['scale']+1)
                fit(p[6+k],16)
                compare(math.dist(w,p[6+k]),model.RADIUS+r['gap'][k])
                assert model.clearance(*w)>=-model.EPS
            assert r['touching']==r['gap'].count(0.)>=2
            if r['name']=='hinged':
                assert r['touching']==3


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==2
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert len(trace['dotTags'])==len(trace['dotRgb'])==6
    flags=[]
    panels=[]
    for j,r in enumerate(trace['state']):
        start=2+23*j
        base=score.BASE[j]
        projected=[score.project(r,j,*point) for point in points(r)]
        def need(part,minimum,show=True):
            tag=start+part
            if not show:
                if pixels[tag]:
                    flags.append([i,j,'Unexpected surface',part,pixels[tag]])
                return
            if clear[tag]<minimum or clear[tag]!=pixels[tag]:
                flags.append([i,j,'Occlusion or area',part,minimum,clear[tag],pixels[tag]])
            if pixels[tag]:
                l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
                if not (282<l<=h<1039 and base-185<=t<=b<=base+185
                        and pixels[tag]<=(h-l+1)*(b-t+1)):
                    flags.append([i,j,'Outside panel',part,l,h,t,b])
        def box(part,x,y,radius):
            tag=start+part
            for a,b,mid in (('left','right',x),('top','bottom',y)):
                if abs(trace[a][tag]-(mid-radius))>2 or abs(trace[b][tag]+1-mid-radius)>2:
                    flags.append([i,j,'Marker bounds',part,a,mid,trace[a][tag],trace[b][tag]])
        for part in (0,1,2):
            need(part,450)
        for k,rgb in enumerate((0x92edff,0xfff6da,0xffdc85)):
            need(12+k,98)
            box(12+k,*projected[k],6)
            if trace['dotTags'][3*j+k]!=start+12+k or trace['dotRgb'][3*j+k]!=rgb:
                flags.append([i,j,'Wrong axle marker',k])
        need(9,660)
        need(10,210,bool(score.focus(row,j)))
        need(11,410,r['device']=='cart' or (r['device']=='link' and 60 in row['slide']))
        def bound(part,a,b):
            k=start+part
            return trace[a][k],trace[b][k]
        if r['device']=='bowl':
            need(3,9200)
            need(4,700)
            need(5,1800)
            need(6,75,r['loss']>0 and row['clock']<=90)
            need(7,0,False)
            need(8,0,False)
            top,bottom=bound(4,'top','bottom')
            left,right=bound(4,'left','right')
            # Allow the very end of the line to meet the rim.
            if (abs((top+bottom+1)*.5-projected[7][1])>1.2 or bottom-top>5
                    or abs(left-projected[7][0])>6 or abs(right+1-projected[8][0])>6):
                flags.append([i,j,'Waterline',left,right,top,bottom])
        elif r['device']=='link':
            for part in (3,4):
                need(part,3800,row['view']==9)
            for part in range(5,9):
                need(part,0,False)
        else:
            for k in range(3):
                need(3+k,10200)
                need(6+k,85)
                x,y=projected[3+k]
                l,h=bound(3+k,'left','right')
                if abs(l-(x-r['scale']*.30))>3 or abs(h+1-(x+r['scale']*.30))>3:
                    flags.append([i,j,'Wheel width',k,l,h])
                a,b=projected[6+k]
                l,h=bound(6+k,'left','right')
                t,u=bound(6+k,'top','bottom')
                if not (l-1<=a<=h+1 and t-1<=b<=u+1):
                    flags.append([i,j,'Missed road contact',k])
                if r['gap'][k]==0:
                    box(6+k,a,b,r['scale']*.026)
                elif abs(x-a)<.01 and abs(u+1-t-(r['gap'][k]+.016)*r['scale'])>2:
                    flags.append([i,j,'Gap projection',k])
        for part in range(15,23):
            need(part,0,False)
        panels.append(dict(panel=j,name=r['name'],device=r['device'],projected=projected,
                           angle=r['angle'],remainingMl=r['remaining'],gap=r['gap'],
                           touching=r['touching'],pixels=clear[start:start+15]))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def states(i):
        return trace[ids[i,60]]['state']
    def pair(i,key):
        return [r[key] for r in states(i)]
    for a,b in ((3,4),(5,6),(9,10),(10,11),(11,12),(12,13),(14,15),(17,18),
                (18,19),(20,21),(21,22),(23,24),(24,25),(25,26),(26,27),(27,28),
                (28,29),(29,30),(30,31),(31,32),(32,33),(33,34),(34,35),(35,36),
                (36,37),(37,38),(38,39),(41,42),(42,43),(43,44),(44,45),(45,46),
                (46,47),(47,48),(48,49),(49,50),(50,51),(51,52),(52,53),(53,54)):
        if hashes[f'{ids[a,60]:05}.png']==hashes[f'{ids[b,60]:05}.png']:
            flags.append([a,b,'Missing change'])
    by_id={v:{r['pose']['clock']:r['state'] for r in trace if r['pose']['view'] in group}
           for v,group in [('dish',range(3,7)),('vehicle',range(11,17))]}
    assert set(by_id['dish'])==set(range(181))
    assert set(by_id['vehicle'])==set(range(241))
    assert by_id['dish'][60][0]['loss']==0 and by_id['dish'][61][0]['loss']>0
    compare(pair(14,'loss'),[200.,0.])
    compare(pair(17,'blueDeg'),[16.699244,0.])
    compare(pair(20,'remaining'),[1000.,1200.])
    compare(pair(20,'blueDeg'),[0.,0.])
    compare(pair(26,'angle'),[0.,16.699244])
    compare(pair(32,'angle'),[0.,11.536959])
    compare(pair(41,'gap'),[[0.,.09,0.],[0.,0.,0.]])
    compare(pair(45,'angle'),[0.,-11.536959])
    compare(pair(47,'gap'),[[.18,0.,0.],[0.,0.,0.]])
    compare(pair(50,'touching'),[3,3])
    compare(pair(56,'device'),['bowl','cart'])
    compare(pair(56,'blueDeg'),[0.,0.])
    compare(pair(56,'orangeDeg'),[16.699244,11.536959])
    return dict(dishTicks=[0,180],vehicleTicks=[0,240],spillMl=pair(14,'loss'),
                middleGap=pair(41,'gap'),rearGap=pair(47,'gap'),finalAngles=pair(56,'angle'))
