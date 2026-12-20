"""Independent checks of the two native views, model batches and GPU readback."""
import math
import numpy as np
import score116 as score


def require(condition,error):
    if not condition:
        raise ValueError(error)


def points(row):
    if row['field']:
        return [p for j in range(4) for p in score.roots(j)]
    if row['close']:
        return [(0.,0.,0)]
    n = 5 if row['view'] in (8,9,14) else 9
    return [(k*.5,j*.25,j) for j in range(8) for k in range(n)]


def layout(row,panel):
    """Each list names indices into the static root array. Diagrams have no blades."""
    if panel not in (0,1):
        raise ValueError('Bad panel')
    if row['field']:
        if panel:
            return 'area-map',[]
        return 'field',[(j,row['segments'][j],range(64*j,64*(j+1))) for j,v in enumerate(row['submit']) if v]
    if row['close']:
        return 'close',[(-1,4,[0])]
    if panel and row['view'] in (8,9,14):
        return 'pair',[(-1,4,[0,4])]
    if panel and row['view']!=7:
        return 'wind-map',[]
    return 'lane',[(-1,4,range(len(points(row))))]


def header(frame,row,panel):
    kind,parts = layout(row,panel)
    cam = row['bottom' if panel else 'top']
    counts = [2*n*len(indices) for _,n,indices in parts]
    blades = sum(len(indices) for _,n,indices in parts)
    vertices = sum(2*(n+1)*len(indices) for _,n,indices in parts)
    anchor = [v for x in row['probeX'] for v in score.project(cam,[x,0.,0.],panel)]
    prop = [] if panel or row['field'] else score.project(cam,[-.53,0.,.7])
    result = dict(frame=frame,id=row['id'],view=row['view'],tick=row['tick'],panel=panel,kind=kind,
                  vertices=vertices,uploads=vertices if row['modeStage']=='individual' else 0,
                  groups=len(parts),batches=[j for j,_,_ in parts],counts=counts,blades=blades,
                  triangles=sum(counts),partialBoxes=row.get('partial',[]),behind=row.get('behind',[]),
                  anchor=anchor,prop=prop)
    if row['field'] and not panel:
        require(all(result[k]==row[k] for k in ('groups','blades','triangles')), 'Budget mismatch')
    return result


def verify_header(frame,row,panel,record):
    expected = header(frame,row,panel)
    for key,value in expected.items():
        got = record[key]
        if key in ('anchor','prop'):
            ok = len(value)==len(got) and np.allclose(value,got,atol=.06,rtol=0)
        else:
            ok = value==got
        require(ok,(frame,panel,key,got,value))
    return expected['vertices']


def reference(row,panel):
    """Post-displacement corners in the exact point-list order of submesh 1."""
    roots = points(row)
    corners = []
    for _,n,selected in layout(row,panel)[1]:
        for k in selected:
            x,z,j = roots[k]
            center = score.stem(row,x,z,j,n,panel)
            q = score.strength(row,x,z,j,panel)
            for a,b,c in score.ribbon(center)['vertices']:
                corners.append((a,b,c,q))
    return np.asarray(corners,dtype=np.float64).reshape(-1,4)


def compare(row,panel,gpu):
    """Validate every shader output, including partially or fully covered vertices."""
    target = reference(row,panel)
    require(gpu.shape==target.shape and np.isfinite(gpu).all(), 'Missing or invalid GPU probes')
    if not len(gpu):
        return dict(vertices=0,marks=[],maxPosition=0.,maxBrightness=0.)
    delta = np.abs(gpu-target)
    position = float(delta[:,:3].max())
    light = float(delta[:,3].max())
    # A linearly filtered GPU texture can quantize the interpolation fraction.
    require(position<=.00010 and light<=.00020,(row['id'],row['tick'],panel,position,light))
    # Reconstruct each centreline from the actual left and right GPU corners.
    roots = points(row)
    observed = {}
    cur = 0
    for group,n,selected in layout(row,panel)[1]:
        for k in selected:
            blade = gpu[cur:cur+2*(n+1)].reshape(n+1,2,4)
            observed[k] = blade[:,:,:3].mean(axis=1).astype(float).tolist()
            cur += 2*(n+1)
    result = dict(vertices=cur,maxPosition=position,maxBrightness=light,marks=[])
    if row['field']:
        if row['submit'][1] and row['submit'][2]:
            target = observed[128]
            result['blocked'] = [int(any(score.blocked(score.EYE,p,observed[k]) for k in range(64,128)))
                                 for p in (target[0],target[-1])]
            require(result['blocked']==row['blocked'],'Changed obstruction of far reed')
            result['sight'] = [score.project(row['top'],p) for p in (target[0],target[-1])]
    else:
        for x in row['probeX']:
            k = roots.index((x,0.,0))
            blade = observed[k]
            cam = row['bottom' if panel else 'top']
            result['marks'].append(dict(x=x,positions=blade,
                pixels=[score.project(cam,p,panel) for p in blade]))
    return result


def measure(frame,row,pair,stream):
    require(len(pair)==2,'Expected two camera traces')
    report = []
    for panel,rec in enumerate(pair):
        n = verify_header(frame,row,panel,rec)
        data = stream.read(16*n)
        require(len(data)==16*n,(frame,panel,'Short GPU trace'))
        gpu = np.frombuffer(data,'<f4').reshape(n,4)
        report.append(compare(row,panel,gpu))
    return report


def inspect_pixels(rgb,row,measurements):
    require(rgb.shape==(1080,1080,3),'Wrong dimensions')
    report = []
    for j,tests in enumerate(measurements):
        half = rgb[540*j:540*(j+1)]
        r,g,b = half.astype(np.int16).transpose(2,0,1)
        contrast = float(half[::4,::4].mean(axis=2).std())
        require(contrast>3.,(j,'Flat camera',contrast))
        color = (g>122)&(g-r>17)&(g-b>24)
        green = int(color.sum())
        checked = 0
        if tests['vertices']:
            require(green>90,(j,'Missing stems',green))
        if j==0 and not row['field']:
            x,y = map(round,score.project(row['top'],[-.53,0.,.7]))
            region = np.s_[max(0,y-375):min(540,y+10),max(0,x-92):x+92]
            count = np.count_nonzero((b[region]-r[region]>33)&(b[region]>116)&(b[region]>g[region]+16))
            require(count>30,(j,'Shared reference not visible',count))
        for probe in tests['marks']:
            x,y = map(round,probe['pixels'][3])
            y -= 540*j
            require(8<=x<1072 and 8<=y<532 and color[y-8:y+9,x-8:x+9].sum()>=10,
                    (j,x,y,'Check stem orientation'))
            checked += 1
        if tests['vertices']==0 and row['view'] in (3,4,10):
            # Sample a clear spot just beside the first pin, not the pin itself.
            x,y = map(round,score.project(row['bottom'],[.082,-.013,0.],1))
            sample = np.median(rgb[y-1:y+2,x-1:x+2],axis=(0,1))
            q = score.strength(row,.082)
            expected = (np.array([.09,.139,.22])*(1-q)+np.array([.96,.98,.87])*q)*255
            require(np.max(np.abs(sample-expected))<12,(j,'Wind map shifted',sample.tolist(),q))
        report.append(dict(green=green,contrast=round(contrast,3),stemChecks=checked))
    return report
