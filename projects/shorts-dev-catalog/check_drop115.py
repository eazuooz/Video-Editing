"""Read-only automatic checks of D12 Unity pilot files. No capture or delivery."""
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image

import drop115 as drop
from score115 import project


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return sha256(data).hexdigest()


def decode(raw):
    with Image.open(BytesIO(raw), formats=['PNG']) as im:
        require(im.size==(1080,1080) and im.mode=='RGB' and im.n_frames==1,
                'Expected one 1080x1080 RGB PNG')
        im.verify()
    with Image.open(BytesIO(raw), formats=['PNG']) as im:
        return np.array(im)


def patch(arr, x, y, r):
    x,y,r = round(x),round(y),round(r)
    require(r<=x<=arr.shape[1]-r and r<=y<=arr.shape[0]-r,'Clipped test area')
    return arr[y-r:y+r,x-r:x+r]


def color(r,g,b, red,green,blue):
    # The original unlit spatial shader writes these faces without shading.
    return (abs(r-red)<=3) & (abs(g-green)<=3) & (abs(b-blue)<=3)


def markers(row, board, panel, x0, r,g,b):
    size = board['scale']
    gold = color(r,g,b,255,220,122)
    mint = color(r,g,b,152,255,202)
    ring, bars = [],[]
    if row['id']==12 and row['tick']<48:
        ring = [row['tick']//12]
    if row['id']==14 and row['tick']>=48 and not board['water']:
        ring = [i for i,c in enumerate(board['cells']) if c//9==8]
    if row['id']==15:
        bars = [i for i,c in enumerate(board['cells']) if c//9==9 and row['tick']>=12*i]

    cam = dict(px=0,focus=5,yaw=9 if panel==0 else 0,pitch=8 if panel==0 else 0,scale=size)
    for mask,ids,dy,z,minimum,half in ((gold,ring,0,-.53,.12,.54),(mint,bars,.57,-.54,.04,.39)):
        delta = project(cam,4,5+dy,z)
        for uid in ids:
            x = board['columns'][uid]-x0+delta[0]
            y = board['rows'][uid]+delta[1]-270
            region = patch(mask,x,y,size*half)
            require(np.count_nonzero(region)>=minimum*size**2,
                    f'Panel {panel}, particle {uid+1}, missing teaching mark')
            region[:] = False
        require(np.count_nonzero(mask)<.012*size**2,f'Panel {panel}, extra teaching mark')
    return dict(ring=ring, bars=bars)


def board_pixels(rgb,row,board,panel):
    # Split out the prop on the left and never count a neighbouring board.
    y0,x0,x1 = ((0,330,1080),(540,0,540),(540,540,1080))[panel]
    r,g,b = rgb[y0:y0+540,x0:x1].astype(np.int16).transpose(2,0,1)
    size = board['scale']
    sand = (r>=160) & (r-g>74) & (b<80)
    water = (b>162) & (g>116) & (b-r>130) & (r<90)
    expected,other = (water,sand) if board['water'] else (sand,water)
    require(np.count_nonzero(other)<.10*size**2, f'Panel {panel}, wrong material')
    diameter = size*.90*.8*375/1080
    require(diameter>=(20 if panel==0 else 11),'Insufficient nominal phone size')
    counts = []
    for x,y in zip(board['columns'], board['rows'], strict=True):
        x -= x0
        area = int(np.count_nonzero(patch(expected,x,y,.43*size)))
        centre = np.count_nonzero(patch(expected,x,y,.18*size))
        require(area>.35*size**2 and centre>.065*size**2,
                f'Panel {panel}, hidden or missing particle {len(counts)+1}')
        counts.append(area)
    for x,y in zip(board['columns'],board['rows'],strict=True):
        patch(expected,x-x0,y,.55*size)[:] = False
    require(np.count_nonzero(expected)<.08*size**2,
            f'Panel {panel}, extra particle or stale position')

    brass = color(r,g,b,234,180,101)
    gx,gy = board['gate']
    if panel==0 or not board['open']:
        dx,dy = board['drawer'] if panel==0 else board['gate']
        require(np.count_nonzero(patch(brass,dx-x0,dy,.44*size))>.18*size**2,
                f'Panel {panel}, missing brass drawer')
    if board['open']:
        require(np.count_nonzero(patch(brass,gx-x0,gy,.38*size))<.025*size**2,
                f'Panel {panel}, gate still blocked')
    if panel:
        # Verify all side, floor and gate-row tiles including the empty throat.
        tile = color(r,g,b,73,102,124)
        for x,y in drop.lab.BOARD:
            xx,yy = gx-x0+(x-4)*size,gy+(y-5)*size
            on = np.count_nonzero(patch(tile,xx,yy,.19*size))>.075*size**2
            require(on==((x,y) in drop.lab.WALLS and (x,y)!=drop.lab.GATE),
                    f'Panel {panel}, wrong wall at {(x,y)}')
    return dict(particlePixels=counts, phoneDiameter=round(diameter,2),
                **markers(row,board,panel,x0,r,g,b))


def visible(rgb,row):
    require(rgb.shape==(1080,1080,3) and rgb.dtype==np.uint8,'Expected native RGB pixels')
    r,g,b = rgb[60:480,48:265].astype(np.int16).transpose(2,0,1)
    prop = int(np.count_nonzero(((r>105)&(r-b>55))|((g>90)&(g-r>32))))
    require(prop>1200,'Missing shared hourglass')
    boards = [board_pixels(rgb,row,board,p) for p,board in enumerate(drop.expected(row))]
    return dict(propPixels=prop, boards=boards)


def _trace(line):
    # Do not let bools masquerade as zero coordinates or integer ticks.
    x = json.loads(line)
    require(type(x['frame']) is int and isinstance(x['boards'],list),'Malformed sample')
    for field in ('view','turn','id','tick'):
        require(type(x['pose'][field]) is int,'Invalid clock '+field)
    for field in ('door','phase'):
        require(type(x['pose'][field]) in (float,int),'Invalid clock '+field)
    for board in x['boards']:
        require(all(type(board[k]) is bool for k in ('detail','water','open')),'Invalid panel flags')
        require(type(board['floorCount']) is int and type(board['scale']) in (float,int),'Invalid panel')
        require(isinstance(board['cells'],list) and all(type(v) is int for v in board['cells']),
                'Invalid cell IDs')
        for name in ('x','y','columns','rows','gate','drawer'):
            require(isinstance(board[name],list) and all(type(v) in (float,int) for v in board[name]),
                    'Invalid coordinate array '+name)
    return x


def check(folder):
    """Check a whole trial. Invalid files/trace raise, pixel findings return ok=False.

    The guarded launch wrapper separately owns the launch identity, staged
    source and process checks. Inputs and PNGs here are hashed as read.
    """
    try:
        return _check(Path(folder))
    except (OSError,KeyError,TypeError,IndexError,OverflowError) as error:
        raise ValueError(f'Invalid D12 output: {error}') from error


def _check(folder):
    require(re.fullmatch('drop115-[a-f0-9]{16}',folder.name),'Wrong D12 trial directory')
    package = drop.prepare()
    rows = list(drop.pilot())
    count = len(rows)
    require(count==package['count'],'D12 count differs')
    for suffix,key in (('.txt','settings'),('.jsonl','score')):
        require(folder.with_suffix(suffix).read_bytes()==package[key].encode(),
                'Trial input changed: '+key)
    done = (folder/'done.txt').read_bytes()
    require(done.decode('utf-8-sig').strip()==f'6000.6.0f1 {count}','Incomplete D12 trial')
    prop = (folder/'prop.json').read_bytes()
    actual = json.loads(prop)
    original = json.loads((drop.P/'trials/115-pilot-review-v1.json').read_bytes())['evidence']['prop']
    for name in ('mesh','vertices','triangles','vertical'):
        require(actual[name]==original[name],'Wrong shared prop '+name)
    for name in ('width','height'):
        require(math.isclose(actual[name],original[name],abs_tol=.05),'Wrong shared prop '+name)
    names = [f'{i:05}.png' for i in range(count)]
    require(sorted(p.name for p in folder.glob('*.png'))==names,'Unexpected D12 frame inventory')
    trace = (folder/'trace.jsonl').read_bytes()
    lines = trace.decode('utf-8-sig').splitlines()
    require(len(lines)==count,'Unexpected trace length')
    flags,checks,frames = [],[],{}
    for i,(row,line,name) in enumerate(zip(rows,lines,names,strict=True)):
        try:
            sample = _trace(line)
            drop.match(row,i,sample)
        except (TypeError,KeyError,IndexError,ValueError,OverflowError) as error:
            raise ValueError(f'D12 trace {i}: {error}') from error
        raw = (folder/name).read_bytes()
        frames[name] = sha(raw)
        try:
            rgb = decode(raw)
        except (OSError,ValueError,SyntaxError) as error:
            raise ValueError('Invalid D12 image '+name) from error
        try:
            pixels = visible(rgb,row)
        except ValueError as error:
            flags.append([i,str(error)])
            pixels = None
        checks.append(dict(frame=i,pose=row,floor=[b['floorCount'] for b in sample['boards'][1:]],
                           pixels=pixels,captions={lang:drop.captions(row,lang) for lang in ('ko','en')}))
    return dict(n=115,shot='D12',capture=folder.as_posix(),count=count,trace=sha(trace),prop=sha(prop),
                done=sha(done),frames=frames,checks=checks,flags=flags,ok=not flags,traceCompared=True,
                inputs={k:sha(package[k].encode()) for k in ('source','settings','score')},
                plan=drop.DRAFT_SHA, phoneWidth=375, phoneSizeEstimated=True,
                sampledOnly=True, visualReview=False, continuousPlayback=False,
                humanApproved=False, gameplayReviewed=False, finalCapture=False, videoComplete=False)
