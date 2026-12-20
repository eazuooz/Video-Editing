"""V3 checks for the physical replay and its separately fitted outfit."""
import numpy as np

from checks119 import check, project, vec, anchor


# Conservative rig-space bounds in metres, by dominant weight group. The
# shirt includes the tails of the coat, extending past the hip pivot.
LIMITS=np.array([.22,.53,.225,.115,.135,.115,.135,.33,.16,.145,.33,.16,.145])
HEAD=np.array([.338,.320,.338])


def asset(prop,old):
    for key in old:
        check(prop[key]==old[key],('Reference geometry changed',key))
    size=vec(prop['headSize'])
    check(1.0<size[1]<1.35 and np.allclose(size*vec(prop['headScale']),HEAD,atol=.0001),
          'Head fitted to leg scale')
    check(abs(prop['fitLeg']-.8)<1e-5 and abs(prop['bindLeg']*prop['factor']-.8)<1e-5
          and 0<=prop['headWeightError']<=.001,'Bind scale or head island changed')


def proxy(camera,parts):
    limits=[]
    for piece in parts:
        p=vec(piece['p'])
        u=(p-anchor(piece))*2/piece['length'] if piece['length'] else np.zeros(3)
        radius=540*piece['radius']/camera['width']
        for sign in (-1,1):
            xy=np.array(project(camera,p+sign*u*piece['pole']))
            limits.extend([xy-radius,xy+radius])
    return np.r_[np.min(limits,axis=0),np.max(limits,axis=0)]


def rect(values):
    p=np.asarray(values,float)
    check(p.shape==(4,) and np.isfinite(p).all() and (p[:2]<p[2:]).all()
          and p.min()>=37.5 and p.max()<=502.5,('Clipped body or outfit',values))
    return p


def matched(top,lower):
    for key in ('trial','time','centre','right','up','width','centres','contacts','knee','shoulder'):
        check(top[key]==lower[key],('Unmatched camera or pose',key))
    check(not lower['skin'],'Expected lower collision shapes')


def fit(camera,parts):
    reading=camera['fit']
    rect(reading['bounds'])
    check(np.allclose(rect(reading['proxy']),proxy(camera,parts),atol=.1,rtol=0),'Wrong capsule envelope')
    if not camera['skin']:
        check(reading['bounds']==reading['proxy'],'Unskinned bounds')
        return
    size=vec(reading['localHeadMax'])-vec(reading['localHeadMin'])
    offset=vec(reading['localHeadMax'])+vec(reading['localHeadMin'])
    check(np.allclose(size,HEAD,atol=.0002) and np.max(abs(offset))<.0002,'Head bind frame')
    end=vec(parts[2]['p'])
    start=2*vec(parts[1]['p'])-anchor(parts[1])
    gap=np.linalg.norm(end-start)
    check(np.allclose(vec(reading['neckBase']),start,atol=.0001)
          and np.allclose(vec(reading['neckEnd']),end,atol=.0001)
          and abs(reading['neckGap']-gap)<.0001 and .10<gap<.22
          and 0<=reading['headDistance']<.065,'Head disconnected from collar')
    radii=np.asarray(reading['maxDistance'])
    check(radii.shape==(13,) and np.all((radii>.025)&(radii<LIMITS)),('Skin outside rig',radii))
    frame=rect(reading['head'])
    p=np.asarray(project(camera,end))
    scale=540/camera['width']
    check(np.all(frame[:2]>=np.asarray(reading['bounds'][:2])-.05) and
          np.all(frame[2:]<=np.asarray(reading['bounds'][2:])+.05) and
          np.max(abs((frame[:2]+frame[2:])*.5-p))<scale*.045 and
          np.all((frame[2:]-frame[:2])>scale*.245) and np.all((frame[2:]-frame[:2])<scale*.45),
          ('Head projection',frame,p))


def appearance(rgb,head,scale):
    """Read the actual shaded head, not the floor or the blue collision proxies."""
    r,g,b=np.moveaxis(rgb.astype(np.int16),-1,0)
    hair=(r>=42)&(r<90)&(r>g+9)&(r>b+3)&(b>g+4)
    face=(r>145)&(g*100>68*r)&(g*100<84*r)&(b*100>48*r)&(b*100<65*r)
    suit=((g>b+3)&(g>r+45))|((r>140)&(g*100<75*r)&(b*100<44*r))
    # Test position as well as area. A face showing only at a clipped edge
    # or an unlit hat above the expected proxy cannot pass this check.
    headmask=hair|face
    x,y,u,v=np.floor(head).astype(int)
    visible=int(headmask[y:v+1,x:u+1].sum())
    border=np.zeros((540,540),bool)
    border[:24]=border[-24:]=border[:,:24]=border[:,-24:]=True
    edge=int(((headmask|suit)&border).sum())
    min_pixels=round((.30*scale)**2*.065)
    return dict(head=visible,total=int(headmask.sum()),minimum=min_pixels,edge=edge,suit=int(suit.sum()))


def assess(i,cameras,archive,rgb):
    results,flags=[],[]
    for j,top in enumerate(cameras[:2]):
        parts=archive[top['trial']][top['time']]['pieces']
        if len(parts)!=13:
            continue
        bottom=cameras[j+2]
        matched(top,bottom)
        fit(top,parts)
        fit(bottom,parts)
        if not top['skin']:
            continue
        data=appearance(rgb[:540,540*j:540*(j+1)],top['fit']['head'],540/top['width'])
        data.update(column=j,bounds=top['fit']['bounds'],headBounds=top['fit']['head'],
                    collar=top['fit']['headDistance'],neck=top['fit']['neckGap'])
        if (data['head']<data['minimum'] or data['head']<.60*data['total']
                or data['edge'] or data['suit']<120):
            flags.append([i,j,'Review head, body or crop',data])
        results.append(data)
    return results,flags
