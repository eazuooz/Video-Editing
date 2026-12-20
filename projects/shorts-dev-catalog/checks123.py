"""Checks against the independent floor model and the measured Unity geometry."""
import math
from collections import Counter

import numpy as np

import passage123 as model
import score123 as score


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def xy(v):
    return v['x'],v['y']


def xyz(v):
    return v['x'],v['y'],v['z']


def near(a,b,epsilon=.0003):
    return len(a)==len(b) and math.dist(a,b)<epsilon


def projected(lens,p):
    x,z = p
    pivot = lens['centre']
    delta = (x-pivot['x'],-pivot['y'],z-pivot['z'])
    def offset(axis):
        return 1080*sum(a*b for a,b in zip(delta,xyz(lens[axis])))/lens['width']
    return 540+offset('right'),270-offset('up')


def metrics(data):
    check((data['width'],data['height'],data['radius'])==(140,80,3),'Wrong units')
    results = {}
    check([r['name'] for r in data['routes']]==list(score.ROUTES),'Missing path')
    for entry in data['routes']:
        k = entry['name']
        path = score.ROUTES[k]
        ref = model.metrics(path)
        check(near([entry['length']/10,entry['angle'],entry['minimum']],
                   [ref['metres'],ref['angle'],model.clearance(path)],.001) and
              entry['turns']==ref['turns'],(k,'Geometry',entry,ref))
        if k in ('point','direct'):
            slope = (path[1][1]-15)/(path[1][0]-15)
            for p,t,x in [('body','firstBody',27),('point','firstCentre',30)]:
                want = x,15+(x-15)*slope
                check(near(xy(entry[p]),want) and abs(entry[t]-math.dist(path[0],want))<.0002,
                      (k,'First contact',p,want))
            check(entry['firstBody']<entry['firstCentre'],'Disk touches first')
        else:
            check(entry['firstBody']==entry['firstCentre']==-1 and entry['minimum']>=3,
                  (k,'Not a disk-safe route'))
        results[k] = dict(metres=entry['length']/10,turns=entry['turns'],degrees=entry['angle'],
                          centreCm=10*entry['minimum'],freeCm=10*(entry['minimum']-3))
    return results


def cone(s,c):
    check(c['state']==s['state'],'Wrong aperture state')
    if s['state']=='none':
        return
    if s['state']=='pivot':
        check(near(xy(c['apex']),(30,50)) and near(xy(c['low']),(50,50)) and
              near(xy(c['high']),(50,80)) and near([c['lo'],c['hi'],c['gap']],[0.,1.5,30.]),
              'Next funnel must start at the previous lower endpoint')
        return
    x = s['section']
    lo = 35/15
    hi = 65/(x-15)
    gap = 65-(x-15)*lo
    check(near([c['lo'],c['hi'],c['section'],c['gap']],[lo,hi,x,gap],.00001),
          'Section does not intersect first portal')
    check(near(xy(c['apex']),model.START) and near(xy(c['low']),(x,15+(x-15)*lo)) and
          near(xy(c['high']),(x,80)),'Aperture endpoints')
    check(c['state']==('touch' if abs(gap)<1e-6 else 'closed' if gap<0 else 'open'),
          'Lost direction before or after threshold')


def audit(s):
    i,v,t = s['id'],s['view'],s['tick']
    out = s['items']
    pos,_ = score.at(s['route'],s['arc'])
    check(near(pos,(s['x'],s['z'])),'Robot off line')
    check(abs(model.clearance([pos,pos])-s['distance'])<.0001,'Incorrect separation')
    if s['route'] in ('safe','grid','middle'):
        check(s['distance']>=3.999,'Unsafe path')
    if v==5:
        check(s['distance']>=2.999 and (i==18 or abs(s['distance']-3)<1e-5),'Direct stop')
    if v==13:
        check((i==46 and s['distance']>=2.999 or i==47 and s['distance']<=3.0001 or
               i==48 and s['distance']<1e-6),'Collision before and after')
    if i in (49,50,54,55):
        check(abs(s['distance']-4)<.0001,'Not a 10 cm gap')
    if v==16:
        check(s['route'] in ('safe','grid') and all(p['group'] in (1,3) for p in out if p['kind']=='trail'),
              'Only the grid and disk-safe routes are comparable')
    if v in (10,11):
        check(s['state']=='open' and s['gap']>0,'The moving section should still have a common direction')
    if i==42:
        check(s['state']==('open' if t<10 else 'touch' if t==10 else 'closed'),'Wrong crossing time')
    if i>=67:
        check(s['speed']>=0 and s['speed']<=17.0001 and abs(s['rate'])<=135.0001 and
              s['speed']*s['rate']==0,'Drive limits')
    visits = sorted((p['group'],(p['x'],p['z'])) for p in out if p['kind']=='tile' and p['group'])
    if visits:
        check(visits==list(enumerate(score.GRID['lookedAt'][:s['seen']],1)),'Wrong visit order')
    if i in (25,26,27,29,30):
        edges = [p for p in out if p['kind']=='ray']
        check(len(edges)==2*(s['seen']-1),'Wrong adjacency graph')
        for p in edges:
            check(model.clearance([(p['x'],p['z']),(p['u'],p['v'])])>0,'Graph crosses a crate')
    for p in out:
        if p['kind']=='gate':
            gates = score.SAFE if s['margin']==4 else score.POINT
            check((p['x'],p['z'],p['v'])==gates['gates'][p['index']] and p['x']==p['u'],'Door opening')
        elif p['kind']=='trail':
            route = list(score.ROUTES.values())[p['group']-1]
            a,b = route[p['index']:p['index']+2]
            check((p['x'],p['z'])==a and model.point_to_line((p['u'],p['v']),a,b)<.00001,'Wrong route')
    if i>=59 and i<=60 and t==60:
        for tint,want in [(score.BLUE,450),(score.MINT,score.SAFE['metrics']['angle'])]:
            angle = sum(abs(p['v']) for p in out if p['kind']=='turn' and p['tint']==tint)
            check(abs(angle-want)<.001,'Sum of absolute turns')
    return dict(Counter(o['kind'] for o in out))


def measure(frame,s,panel,lens):
    tags = audit(s)
    check((frame,panel,s['view'],s['tick'],s['id'])==tuple(lens[k] for k in
          ('frame','panel','view','tick','id')),'Wrong shot clock')
    a = math.radians(s['pitch'] if panel else 90)
    check(near(xyz(lens['right']),(1,0,0)) and near(xyz(lens['up']),(0,math.cos(a),math.sin(a))),
          'Camera axes')
    check(near(xyz(lens['centre']),(s['fx'],0,s['fz']) if panel else (70,0,40)) and
          abs(lens['width']-(s['width'] if panel else 184))<.001,'Camera crop')
    footprints = {(x,z,x+10,z+10) for a,b,c,d in model.WALLS for x in range(a,c,10) for z in range(b,d,10)}
    check(lens['triangles']>100 and lens['crates']==20 and
          {(r['x'],r['z'],r['u'],r['v']) for r in lens['footprints']}==footprints,'Crate footprint')
    check(abs(lens['height']-(.36 if panel and s['cutaway'] else 6))<.00001,'Cutaway')
    pos = xy(lens['position'])
    q = xy(lens['wall'])
    check(near(pos,(s['x'],s['z'])) and abs(lens['distance']-s['distance'])<.0003 and
          abs(math.dist(pos,q)-s['distance'])<.0003 and abs(score.point_gap(q)[1])<.0003,
          'Closest point on crate or floor boundary')
    check(near(xy(lens['centrePixel']),projected(lens,pos),.032) and
          near(xy(lens['wallPixel']),projected(lens,q),.032),'Gauge projection')
    if s['brush']:
        yaw = math.radians(s['heading'])
        brush = (pos[0]+1.795*math.cos(yaw),pos[1]+1.795*math.sin(yaw))
        check(lens['radius']==3 and 2.65<lens['reach']<=3 and near(xy(lens['brush']),brush),
              'Brush outside radius or wrong heading')
    cone(s,lens['aperture'])
    check(lens['lit']==tags.get('tile',0),'Grid cell count')
    visits = sum(p['kind']=='node' or p['kind']=='tile' and p['group']>0 for p in s['items'])
    check(lens['visits']==visits,'Wrong observed markers')
    area = sum((p['u']-p['x'])*(p['v']-p['z']) for p in s['items'] if p['kind']=='room')
    check(abs(lens['area']-area)<.0001,'Corridor area')
    for want,have,projection in zip(s['items'],lens['features'],lens['pixels'],strict=True):
        check(all(want[k]==have[k] for k in ('kind','index','group','tint')) and
              near([want[k] for k in ('x','z','u','v','w')],[have[k] for k in ('x','z','u','v','w')]),
              'Wrong geometry')
        check(near(xy(projection),projected(lens,(want['x'],want['z'])),.035),'Mismatched overlay')
    return dict(primitives=tags,triangles=lens['triangles'],centreCm=lens['distance']*10,
                ringGapCm=lens['distance']*10-30 if s['brush'] else None,lit=lens['lit'],
                roomAreaM2=area/100,position=pos,brushReachCm=10*lens['reach'],
                cone=lens['aperture'],centre=xy(lens['centrePixel']),wall=xy(lens['wallPixel']))


def pixels(tile,s,records):
    # Evaluate the native downsample before guide marks are added.
    check(tile.shape==(375,375,3),'Phone scale')
    rgb = tile.astype(np.int16)
    warm = (rgb[:,:,0]>100)&(rgb[:,:,0]>rgb[:,:,2]+22)
    boxes = []
    for b in records[0]['footprints']:
        x,y = projected(records[0],(b['x']+5,b['z']+5))
        x,y = round(x*375/1080),round((y+27)*375/1080)
        boxes.append(int(warm[y-8:y+9,x-8:x+9].sum()))
    check(min(boxes)>24,'One or more missing crates')
    std = [float(rgb[a:b].std()) for a,b in [(20,184),(207,372)]]
    check(min(std)>12,'Flat view')
    green = 0
    if s['brush'] and s['view'] in (1,4,5,13,14,15,17):
        x,y = projected(records[1],xy(records[1]['brush']))
        x,y = round(x*375/1080),round((y+567)*375/1080)
        if 14<x<361 and 213<y<358 and records[1]['width']<55:
            r,g,b = np.moveaxis(rgb[y-14:y+15,x-14:x+15],-1,0)
            green=int(((g>115)&(g>r+25)&(b>90)).sum())
            check(green>=3,'Inspect the cleaning brush at 375 px')
    return dict(minimumCratePixels=min(boxes),contrast=std,brushPixels=green)
