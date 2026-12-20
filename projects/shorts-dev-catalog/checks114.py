"""Independent model, camera and visibility checks for raw Unity evidence."""
from math import isclose
from PIL import ImageStat
import score114 as score


def compare(key,actual,want,tol=.00002):
    if isinstance(want,list):
        if not isinstance(actual,list) or len(actual)!=len(want):
            raise ValueError((key,'length',actual))
        for i,(a,b) in enumerate(zip(actual,want)):
            compare(f'{key}[{i}]',a,b,tol)
    elif isinstance(want,dict):
        for k,v in want.items():
            compare(f'{key}.{k}',actual[k],v,tol)
    elif isinstance(want,float):
        if not isclose(actual,want,abs_tol=tol,rel_tol=0):
            raise ValueError((key,actual,want))
    elif actual!=want:
        raise ValueError((key,actual,want))


def compare_paths(paths):
    compare('paths',paths,[score.proof(k) for k in score.CASES])


def comparison(row,j):
    if row['view']!=9 or j!=1:
        return []
    result = []
    for mode in ('normal','short','zero'):
        q = score.simulation(mode).sample(row['time'])
        result.append(dict(centre=q.centre,picture=q.picture,score=q.score,splashes=q.splashes,
                           limit=score.simulation(mode).limit,remaining=q.remaining))
    return result


def match(row,frame,pair):
    if len(pair)!=2:
        raise ValueError(('Two views required',frame))
    q = score.state(row)
    for j,log in enumerate(pair):
        kind = score.camera(row,j)[-1]
        compare(f'frame {frame}',log,dict(id=row['id'],tick=row['tick'],view=row['view'],panel=j,
                frame=frame,camera=kind,state=q,comparison=comparison(row,j)))
        compare(f'projection {frame}',log,score.anchors(row,j),tol=.01)
        tags,thirds = log['visible'],log['tagMask']
        if (len(tags)!=9 or len(thirds)!=27 or any(type(n)!=int or n<0 for n in tags+thirds) or
            any(sum(thirds[a:a+9])!=360*540 for a in (0,9,18)) or
            any(sum(thirds[k::9])!=tags[k] for k in range(9))):
            raise ValueError((frame,j,'Inconsistent native coverage'))
        if bool(tags[5])!=row['reveal']:
            raise ValueError((frame,j,'White dot revealed at wrong time'))
    return dict(frame=frame,id=row['id'],tick=row['tick'],view=row['view'],time=row['time'],
                mode=row['mode'],state=q,visible=[p['visible'] for p in pair])


def coverage(row,pair):
    """Abnormal readings require visual inspection. Never count guide text as visibility."""
    flags = []
    for j,log in enumerate(pair):
        kind = log['camera']
        _,shell,lamp,plate,gold,white,drops,scale,ink = log['visible']
        if j==0 and min(shell,plate)<400:
            flags.append([j,'Check shell or switch',shell,plate])
        if kind in ('speed','tank','side','tracks','surface','three') and gold<120:
            flags.append([j,'Gold pearl small',gold])
        if row['reveal'] and white<48:
            flags.append([j,'White centre small',white])
        if kind=='switch' and plate<1400:
            flags.append([j,'Thin switch missing',plate])
        if row['view'] in (1,10,11) and j==0 and lamp<240:
            flags.append([j,'Lamp obstructed',lamp])
        if row['view'] in (5,9,11) and .33<=row['time']<=.58 and drops<35:
            flags.append([j,'Splash too small',drops])
        if kind=='three':
            for lane in range(3):
                tags = log['tagMask'][9*lane:9*lane+9]
                if min(tags[1],tags[2],tags[3],tags[4])<100:
                    flags.append([j,'Missing range comparison',lane,tags])
                if .33<=row['time']<=.58 and tags[6]<25:
                    flags.append([j,'Missing simultaneous splash',lane])
    return flags


def brightness(rgb,xy,radius=5):
    x,y = map(round,xy)
    if not (radius<=x<1080-radius and radius<=y<540-radius):
        raise ValueError(('Lamp outside native view',x,y))
    crop = rgb.crop((x-radius,y-radius,x+radius+1,y+radius+1))
    return round(ImageStat.Stat(crop.convert('L')).mean[0],2)


def read_lamps(row,pair,rgb):
    """Use native 3D lamp positions before any guide is drawn."""
    if row['view'] not in (1,8,9,10,11):
        return []
    values = [[pair[0]['state']['score'],brightness(rgb,pair[0]['lampXY'])]]
    if row['view']==9:
        lower = rgb.crop((0,540,1080,1080))
        for x,branch in zip((-3.43,0,3.43),pair[1]['comparison'],strict=True):
            values.append([branch['score'],brightness(lower,score.project(row,1,x,2.91,-.1))])
    return values
