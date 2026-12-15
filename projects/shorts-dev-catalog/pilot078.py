"""Capture view and depth, compare with an independent ray/box model."""
from decisions import *
import score078
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'078'
file='CatalogSight078.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    rows=[]
    for i,last in score078.TICKS.items():
        rows.append(score078.pose(i,last))
        if i in score078.LONG or i in (4,5,8,12,13,17,26,30,31,41,46,56,58,60,69,72,75,85):
            rows.append(score078.pose(i,last//2))
    return rows


def pilot_rows():
    return list(score078.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/078-pilot.json'
    meta=P/'trials/078-input-v3.json'
    assert sha(meta)=='f00f684966d09fc4a4edda29efc79d5ba39b40a1e578f5ab100deecdb19e291a'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(78))==sha(draft)
    else:
        assert sha(planpath(78))==read(P/'trials/078-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/078-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'snack078.py'
    media=read(P/'trials/078-game-study-v3.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(78))
    assert p['clip']==media['id']=='h_LXz6e1X2s'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(78,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==78 and not (P/'delivery/078.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    study=read(P/'drafts/078-shot-study.json')
    assert study['frameAudit']['selected']==1729 and study['focusMethod']==sha(P/'focus078.py')
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/078-props.json')['props']
    assert set(rig)==set(p['assetSelection']['active'])==set(a['meta'])
    paths=[p0.split('unity/VideoEditing/')[1] for p0 in p['assetSelection']['active']]
    assert [Path(x).name for x in paths]==['EA_Animal_Rat_01a.fbx','Crate_1.fbx','Cheese_3.fbx']
    assert all(selection[Path(name).name]['sha256']==value for name,value in rig.items())
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    import snackmesh078
    setup=''.join(path+'\n'+json.dumps(snackmesh078.body(R/unity/path),separators=(',',':'),allow_nan=False)+'\n' for path in paths).encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(78)),
             shader=shader,linearDepth=sha(P/'Depth078.shader.txt'),model=sha(math),route=sha(P/'sight078.py'),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score078.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('sight078-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    assert not any(folder.with_suffix(x).exists() for x in ('.txt','.jsonl'))
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'sight078-worker.json')
    ticket.acquire()
    try:
        with reserve('sight078-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            for output,data,tag in [(target,code,'source'),(editor/'Depth078.shader',(P/'Depth078.shader.txt').read_bytes(),'linearDepth')]:
                if output.exists() and sha(output)!=cfg[tag]:
                    prev=sha(output)
                    assert any(read(p).get(tag)==prev for p in root.glob('sight078-*-attempt.json'))
                    archive=W/(prev+'.txt')
                    if not archive.exists():
                        with archive.open('xb') as f:f.write(output.read_bytes())
                    assert sha(archive)==prev==sha(output)
                    output.write_bytes(data)
                if not output.exists():
                    with output.open('xb')as f:f.write(data)
                assert sha(output)==cfg[tag]
            assert inputs(kind,rows,src)[0]==cfg
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogSight078.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG078_KEY=key,CATALOG078_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




import math
def witnesses(m):
    marks=m['marks']
    assert marks and len(marks)%3==0
    for j in range(0,len(marks),3):
        yield tuple(marks[j:j+3])

def projections(m):
    for p in witnesses(m):yield score078.project(m,p)

def validate_points(samples,rows):
    count=0
    error=0.
    for i,(rec,m) in enumerate(zip(samples,rows,strict=True)):
        head=[int(rec[n])for n in ('frame','id','tick','view','count','flags','step')]
        assert head==[i,m['id'],m['tick'],m['view'],len(list(witnesses(m))),m['flags'],m['step']]
        assert head[4]>0
        values=list(map(float,[rec['centres'],*rec[None]]))
        assert len(values)==head[4]*2
        for j,((x,y),px,py) in enumerate(zip(projections(m),values[::2],values[1::2],strict=True)):
            err=math.hypot(x-px,y-py)
            assert err<.01,(head,j,err)
            assert 15<px<1065 and 112<py<945,(head,j,px,py)
            count+=1
            error=max(error,err)
    return dict(centres=count,maxError=error,frames=len(rows))


def verify_depth(folder,rows):
    # The GPU reads back native linear camera Z. Validate both marks in every view,
    # and compare sampled rows to an independent analytic raster away from silhouettes.
    import numpy as np,struct
    from sight078 import scan,observe,FLOOR,segment
    from receiver078 import floor_sample
    expected={int(round(s['eye']*100)):s for s in rows if s['split']}
    assert {p.name for p in folder.glob('read-*.bin')}=={f'read-{h}.bin' for h in expected}
    count=skipped=0
    maxima=[]
    files={}
    across=[]
    for height,s in sorted(expected.items()):
        path=folder/f'read-{height}.bin'
        files[path.name]=sha(path)
        view=np.fromfile(path,dtype=[('y','<i4'),('z','<f4',961)])
        y=view['y']
        actual=view['z']
        expect=scan(s['eye'])
        assert set(y)=={r for r in range(961) if r%12==0 or abs(r-s['stats'][1])<=4 or abs(r-s['stats'][4])<=4 or r in (642,775,907)}
        assert np.all(np.isfinite(actual)) and np.all(actual>0)and actual.max()<12.001
        for k,test in [(1,observe(s['eye'])),(4,floor_sample(s['eye']))]:
            u,v=test.xy
            value=float(actual[list(y).index(v),u])
            assert abs(value-test.nearest)<.002,(height,k,v,value,test)
            clear=k==1 or segment(s["eye"],FLOOR)[2]==FLOOR[2]
            assert (test.cameraZ<=value+.002 and clear)==test.visible==bool(s["stats"][k+2]),(height,k,v,value,test)
            across.append(abs(value-test.nearest))
        # Triangle edge fill and the 12-unit clip plane can each move one sample on a boundary.
        pred=expect[y]
        interior=np.ones(pred.shape,dtype=bool)
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            adj=np.roll(expect[np.clip(y+dy,0,960)],dx,axis=1)
            interior &= np.abs(adj-pred)<.25
        diff=np.abs(actual-pred)
        worst=diff[interior].max()
        assert worst<.005,(height,float(worst),np.argwhere((diff>=.005)&interior)[:3].tolist())
        count+=int(interior.sum());skipped+=int((~interior).sum())
        maxima.append(float(worst))
    assert len(expected)>3 and count>10000 and len(across)==2*len(expected)
    return dict(files=files,heights=sorted(expected),rowsCompared=count,edgeSamplesExcluded=skipped,
                maxForwardError=max(maxima),targetChecks=len(across),targetError=max(across))

def validate(folder,cfg,rows):
    path=folder/'trace.csv'
    ver,total=(folder/'done.txt').read_text('utf-8-sig').split()
    assert ver==cfg['engine']['version'] and int(total)==len(rows)==len(list(folder.glob('*.png')))
    assert sha(folder.with_suffix('.jsonl'))==cfg['score']
    assert sha(folder.with_suffix('.txt'))==cfg['settings']
    assert sha(editor/file)==cfg['source']
    log=folder.with_suffix('.log').read_text('utf8',errors='replace')
    assert not re.search(r'(?i)shader error|error CS[0-9]{4}|InvalidOperationException|NullReferenceException|ArgumentException|IndexOutOfRangeException',log)
    samples=list(csv.DictReader(path.read_text('utf-8-sig').splitlines()))
    geo=(folder/'geometry.txt').read_text('utf-8-sig').strip().splitlines()
    assert sha(editor/'Depth078.shader')==cfg['linearDepth'] and len(geo)==3
    for row,(asset,vcount,fcount) in zip(geo,[('EA_Animal_Rat_01a.fbx',830,1652),('Crate_1.fbx',88,156),('Cheese_3.fbx',69,134)],strict=True):
        model,imported,vertices,triangles=row.split(',')
        assert model==asset and int(imported)>=fcount*.93 and [int(vertices),int(triangles)]==[vcount,fcount]
    gpu=verify_depth(folder,rows)
    stats=validate_points(samples,rows)
    print('Bounds',stats)
    result=dict(config=cfg,depth=gpu,folder=folder.name,geometry=sha(folder/'geometry.txt'),trace=sha(path),frames=[sha(folder/f'{i:05}.png')for i in range(len(rows))],stats=stats)
    output=root/(folder.name+'-record.json')
    if not output.exists():store(output,result)
    assert read(output)==result
    print('Native frames',len(rows),len(set(result['frames'])),sha(output),flush=True)
    return result

if __name__=='__main__':
    kind,=sys.argv[1:]
    assert kind in ('probe','pilot')
    rows=probe_rows() if kind=='probe' else pilot_rows()
    folder,cfg=capture(kind,rows)
    validate(folder,cfg,rows)
