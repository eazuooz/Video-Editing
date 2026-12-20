"""Two synchronized views for 114. Only panel() takes native game frames.

The small contact sheets give estimates for framing. Their coordinates never
drive the final pointer. Every displayed source needs its own native check.
"""
from functools import lru_cache
from hashlib import sha256
from math import dist

import numpy as np
from PIL import Image, ImageDraw

import guide114 as guide
from series import P, Q, read, sha

STUDY = P/'trials/114-field-review-v1.json'
LOG = Q/'114/field-8e5c02e50dd5fe47/frames.json'
WINDOWS = {'G1': (24,119), 'G2': (20,119)}
# Native source pixels. Both panels use the same 2:1 aspect as the experiment.
WIDE = (0,60,1920,960)
DETAIL = {'G1': (706,500,288,144), 'G2': (864,464,192,96)}
CROSS = (960,540)


def records():
    if sha(STUDY)!='db034fa2607fe58b69de2e24a6f23a13f7a1b7c085bac4c92487469bb723c591':
        raise ValueError('Check 114 review')
    study=read(STUDY)
    if sha(LOG)!=study['framesSha'] or sha(P/'drafts/114-pilot.json')!=study['draft']:
        raise ValueError('Check observed exposures and draft')
    data=read(LOG)
    prior=read(P/'plans/099.json')
    if (data['source']!=study['source'] or data['clip']!=study['clip'] or
            data['clock']['timeBase']!=[1,90000] or data['dimensions']!=[1920,1080] or
            not data['sourceRehashed'] or not data['decoded'] or data['sourceAudio'] or
            prior['clip']!=data['clip']):
        raise ValueError('Check recording and clock')
    excluded={t for shot in prior['gameShots'].values() for cut in shot['cuts'] for t in cut['pts']}
    result={}
    for key,(a,b) in WINDOWS.items():
        shot=data['shots'][key]
        pts=shot['pts']
        if (not 0<=a<b<len(pts) or len(shot['fullFrameHashes'])!=len(pts)
                or any(y-x!=3003 for x,y in zip(pts,pts[1:])) or excluded.intersection(pts)
                or shot['cues']!=study['shots'][key]['cues']):
            raise ValueError(('Recheck native timing and exclusions',key))
        result[key]=shot
    return result


def position(key, x, y):
    x0,y0,w,h=DETAIL[key]
    return round(60+(x-x0)*864/w),round(552+(y-y0)*432/h)


def safe(key, point):
    u,v=position(key,*point)
    cx,cy=position(key,*CROSS)
    if not (205<=u<=850 and 606<=v<=928):
        raise ValueError(('Point too near edge',key,point))
    if dist((u,v),(cx,cy))<90 or (cx<=u and abs(v-cy)<68):
        raise ValueError(('Too close to crosshair',key,point))
    return u,v


def _layout(image,key,point,lang):
    u,v=safe(key,point)
    if lang not in ('ko','en'):
        raise ValueError('Use ko or en')
    out=Image.new('RGB',(984,984),guide.INK)
    draw=ImageDraw.Draw(out)
    words=('마인크래프트','낚싯줄 끝 확대') if lang=='ko' else ('Minecraft','Fishing float close-up')
    for i,(x,y,w,h) in enumerate([WIDE,DETAIL[key]]):
        top=60+i*492
        guide.label(draw,492,top-32,words[i],guide.PAPER if not i else guide.GOLD,chip=False)
        out.paste(image.crop((x,y,x+w,y+h)).resize((864,432),Image.Resampling.LANCZOS),(60,top))
    # Keep the colored part of the float, line bend and white cross unpainted.
    for colour,width in ((guide.INK,26),(guide.GOLD,14)):
        draw.line([(u-129,v),(u-50,v)],fill=colour,width=width)
        draw.line([(u-76,v-28),(u-46,v),(u-76,v+28)],fill=colour,width=width,joint='curve')
    return out


@lru_cache(maxsize=1)
def _shots():
    return records()


def panel(image,key,index,pts,point,lang='ko'):
    """Supply a manually confirmed point for this native PTS."""
    if not (isinstance(image,Image.Image) and image.mode=='RGB' and image.size==(1920,1080)):
        raise ValueError('Native FHD required')
    a,b=WINDOWS[key]
    shot=_shots()[key]
    if (type(index)!=int or not a<=index<b or key!=shot['shot'] or type(pts)!=int
            or pts!=shot['pts'][index] or sha256(image.tobytes()).hexdigest()!=shot['fullFrameHashes'][index]):
        raise ValueError('Wrong or unverified frame')
    if point['pts']!=pts or point['verified'] is not True:
        raise ValueError('No confirmed float at this PTS')
    xy=point['xy']
    if len(xy)!=2 or any(type(c)!=int for c in xy):
        raise ValueError('Use native pixel coordinates')
    return _layout(image,key,xy,lang)


def wide_estimate(sheet,key,slot):
    # Only for framing on 512 x 288 sheet cells, prior to native inspection.
    if sheet.size!=(1536,1224) or not 0<=slot<12:
        raise ValueError('Check wide contact sheet')
    x=slot%3*512
    y=slot//3*306
    cell=sheet.crop((x,y,x+512,y+288)).convert('RGB')
    l,t,r,b=(185,149,253,170) if key=='G1' else (238,123,266,139)
    rgb=np.asarray(cell.crop((l,t,r,b)),dtype=np.int16)
    red=2*rgb[:,:,0]-rgb[:,:,1]-rgb[:,:,2]
    dy,dx=map(int,np.unravel_index(red.argmax(),red.shape))
    xy=[round((c+.5)*1920/512) for c in (dx+l,dy+t)]
    return cell,xy,int(red.max())
