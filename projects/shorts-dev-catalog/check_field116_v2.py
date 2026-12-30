"""Read-only checks for the six changed reed experiments. No launch or registration."""
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image

import checks116 as base
from checks116 import require
import field116_v2 as model
import score116 as score

DRAFT = Path(__file__).resolve().parent/'drafts/116-revision-20261230.json'
PLAN = '34f03cb451cc040523f9da598018780076de35885b8d3ea603954e5593cb02a2'
WIND = '7eeb2bbe90711f6f88047f57f1a1ce9e98e2ff5b11ce1401f2ca4a768f740b8d'
# Exact path, mesh inventory and normalized dimensions from reed116-c4dfdcf7e79f73af.
PROP = 'bd6dd77e5f7f5faa7936c7d16f4f6992fce8db92c9ddf6cc230e0234877d7c98'
SHOTS = ('D1','D3','D5','D9','D11','D12')


def sha(raw):
    return sha256(raw).hexdigest()


def packets():
    rows = [r for r in model.pilot_packets() if r['shot'] in model.CHANGES]
    require(tuple(model.CHANGES)==SHOTS and len(rows)==37 and
            list(dict.fromkeys(r['shot'] for r in rows))==list(SHOTS) and
            len({(r['shot'],r['tick']) for r in rows})==37, 'Pilot scope changed')
    return rows


def array(actual, expected, tolerance, key):
    require(type(actual) is list and len(actual)==len(expected) and
            all(type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=tolerance
                for a,b in zip(actual,expected)), 'Check '+key)


def flag_points(row):
    return [v for i in range(0,78,3) for v in score.project(row['top'],row['flagXYZ'][i:i+3])]


def header(i,row,panel,record):
    # Check integer types before equality: JSON booleans compare equal to 0/1.
    for name in ('frame','id','view','tick','panel','vertices','uploads','groups','blades',
                 'triangles','phaseIndex','phaseTick','primarySurface','flagTriangles'):
        require(type(record[name]) is int,'Invalid '+name)
    for name in ('batches','counts','partialBoxes','behind','cueIds','peakTicks'):
        require(type(record[name]) is list and all(type(v) is int for v in record[name]),
                'Invalid '+name)
    for name in ('anchor','prop'):
        require(type(record[name]) is list and all(type(v) in (int,float) for v in record[name]),
                'Invalid '+name)
    count = base.verify_header(i,row,panel,record)
    for name in ('shot','cueIds','requiredFeatures','phaseIndex','phaseTick','primarySurface','peakTicks'):
        expected = row.get(name,[] if name=='peakTicks' else 0)
        require(record[name]==expected,'Changed '+name)
    array(record['nearestMetres'],row.get('nearestMetres',[]),.0001,'plot distance')
    array(record['windXZ'],row.get('windXZ',[]),.00001,'wind direction')
    flag = row['shot']=='D12' and panel==0
    require(record['flagTriangles']==(24 if flag else 0),'Flag mesh in wrong view')
    array(record['flagXY'],flag_points(row) if flag else [],.06,'flag projection')
    return count


def compare(row,panel,gpu):
    """Use the original inspector except where both X and Z now bend per root."""
    if panel or row['shot'] not in ('D11','D12'):
        return base.compare(row,panel,gpu)
    target = np.array([(*v,row['rootLight'][k]) for k in range(72)
                       for v in score.ribbon(model.centreline(row,k))['vertices']])
    require(gpu.shape==target.shape and np.isfinite(gpu).all(),'Invalid per-root probes')
    d = np.abs(gpu-target)
    position,light = float(d[:,:3].max()),float(d[:,3].max())
    require(position<=.00010 and light<=.00020,('Per-root shader mismatch',position,light))
    centres = gpu[:,:3].reshape(72,5,2,3).mean(axis=2).tolist()
    marks = [dict(x=row['roots'][3*k],positions=centres[k],
                  pixels=[score.project(row['top'],p) for p in centres[k]]) for k in row['probeRoot']]
    return dict(vertices=len(gpu),marks=marks,maxPosition=position,maxBrightness=light)


def measure(i,row,records,stream):
    require(len(records)==2,'Missing panel')
    results = []
    for panel,record in enumerate(records):
        n = header(i,row,panel,record)
        raw = stream.read(n*16)
        require(len(raw)==n*16,'Short corner stream')
        results.append(compare(row,panel,np.frombuffer(raw,'<f4').reshape(n,4)))
    return results


def decode(raw):
    with Image.open(BytesIO(raw),formats=['PNG']) as image:
        require(image.size==(1080,1080) and image.mode=='RGB' and image.n_frames==1,'Wrong PNG')
        image.verify()
    with Image.open(BytesIO(raw),formats=['PNG']) as image:
        return np.asarray(image)


def sample(rgb,xy):
    x,y = map(round,xy)
    require(1<=x<1079 and 1<=y<1079,'Guide outside image')
    return np.median(rgb[y-1:y+2,x-1:x+2],axis=(0,1))


def guides(rgb,row):
    """Inspect the revised marks at the native projected locations."""
    shot = row['shot']
    if shot=='D3':
        for j in range(3):
            xy = (540+(j-1)*.53*1080/row['bottom']['width'],810+.205*1080)
            target = (255,195,83) if j==row['phaseIndex'] else (88,120,131)
            require(np.max(abs(sample(rgb,xy)-target))<=3,'Phase marker mismatch')
    if shot in ('D1','D11','D12'):
        # Sample between pins. D1's upper sample is in front of all the blades.
        for panel in ((0,1) if shot=='D1' else (1,)):
            cam = row['bottom' if panel else 'top']
            for k in (0,4,8):
                x = k*.5+.082
                xy = score.project(cam,[x,-.013,0. if panel else -.5],panel)
                q = score.strength(row,x) if shot=='D1' else row['rootLight'][k]
                target = (np.array([.09,.139,.22])*(1-q)+np.array([.96,.98,.87])*q)*255
                require(np.max(abs(sample(rgb,xy)-target))<12,'Wind band displaced or missing')
    if shot=='D12':
        xy = np.asarray(flag_points(row)).reshape(26,2)
        low,high = np.floor(xy.min(axis=0)).astype(int),np.ceil(xy.max(axis=0)).astype(int)
        require(0<=low[0]<high[0]<=1080 and 0<=low[1]<high[1]<=540,'Clipped flag')
        r,g,b = rgb[low[1]:high[1],low[0]:high[0]].transpose(2,0,1)
        require(np.count_nonzero((r>160)&(g<120)&(b<90))>100,'Flag missing')


def _check(folder):
    require(re.fullmatch(r'field116-v2-[a-f0-9]{16}',folder.name),'Wrong trial folder')
    rows = packets()
    draft = DRAFT.read_bytes()
    require(sha(draft)==PLAN,'Changed lesson')
    plan = json.loads(draft)
    cues = {e['shot']:e['cues'] for e in plan['experiments']}
    require(all(row['cueIds']==cues[row['shot']] for row in rows),'Wrong cue binding')
    asset, = plan['assetSelection']['active']
    local = Path(asset).relative_to('unity/VideoEditing').as_posix()
    inputs = {k:folder.with_suffix(k).read_bytes() for k in ('.txt','.jsonl','.f32')}
    packet_bytes = b''.join((json.dumps(row,separators=(',',':'),allow_nan=False)+'\n').encode()
                            for row in rows)
    require(inputs['.jsonl']==packet_bytes and inputs['.txt']==(local+'\n').encode() and
            sha(inputs['.f32'])==WIND,'Revised pilot inputs differ')
    done = (folder/'done.txt').read_bytes()
    require(done.decode('utf-8-sig').strip()=='6000.6.0f1 37','Incomplete trial')
    prop = (folder/'prop.json').read_bytes()
    require(sha(prop)==PROP and json.loads(prop)['file']==local,'Changed reed asset')
    trace = (folder/'trace.jsonl').read_bytes()
    lines = trace.decode('utf-8-sig').splitlines()
    require(len(lines)==74,'Expected 74 ordered panel traces')
    raw = (folder/'corners.f32').read_bytes()
    require(len(raw)==38884*16,'Wrong corner byte count')
    stream = BytesIO(raw)
    names = [f'{i:05}.png' for i in range(len(rows))]
    require(sorted(p.name for p in folder.glob('*.png'))==names,'Wrong PNG inventory')
    flags,checks,frames = [],[],{}
    for i,(row,name) in enumerate(zip(rows,names,strict=True)):
        try:
            records = [json.loads(line) for line in lines[i*2:i*2+2]]
            panels = measure(i,row,records,stream)
        except (KeyError,TypeError,IndexError,OverflowError,ValueError) as error:
            raise ValueError(f'Frame {i} {row["shot"]}/{row["tick"]}: {error}') from error
        image = (folder/name).read_bytes()
        frames[name] = sha(image)
        rgb = decode(image)
        try:
            pixels = base.inspect_pixels(rgb,row,panels)
            guides(rgb,row)
        except ValueError as error:
            flags.append([i,str(error)])
            pixels = None
        checks.append(dict(frame=i,shot=row['shot'],tick=row['tick'],cueIds=row['cueIds'],
                           panels=panels,pixels=pixels))
    require(stream.tell()==len(raw),'Unconsumed GPU data')
    return dict(n=116,plan=PLAN,capture=folder.as_posix(),shots=list(SHOTS),count=len(rows),
                inputs={k:sha(v) for k,v in inputs.items()},frames=frames,done=sha(done),
                trace=sha(trace),traceCount=len(lines),prop=sha(prop),readback=sha(raw),
                vertices=stream.tell()//16,checks=checks,flags=flags,ok=not flags,traceCompared=True,
                sampledOnly=True,visualReview=False,humanApproved=False,continuousPlayback=False,
                gameplayReviewed=False,finalCapture=False,videoComplete=False,drawCallsMeasured=False)


def check(folder):
    """Bad structure or geometry raises ValueError. Pixel flags make ok false.

    The launcher separately checks process identity, staged sources and launch receipt.
    """
    try:
        return _check(Path(folder))
    except (OSError,KeyError,TypeError,IndexError,OverflowError,SyntaxError,
            Image.DecompressionBombError) as error:
        raise ValueError(f'Invalid field pilot: {error}') from error
