"""Capture the 080 fountain study."""
from decisions import *
import score080
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'080'
file='CatalogFountain080.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    return [score080.pose(i,j) for i,last in score080.TICKS.items() for j in (last//2,last)]


def pilot_rows():
    return list(score080.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/080-pilot.json'
    meta=P/'trials/080-input-v1.json'
    assert sha(meta)=='d20f866d8a6bc73cfa9f0fc15e8560515de49a68dbdc47972b3a576344ddbd86'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(80))==sha(draft)
    else:
        assert sha(planpath(80))==read(P/'trials/080-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/080-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'show080.py'
    media=read(P/'trials/080-game-study-v2.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(80))
    assert p['clip']==media['id']=='nrKDqyKMtUc'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(80,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==80 and not (P/'delivery/080.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    study=read(P/'drafts/080-shot-study.json')
    assert study['frameAudit']['selected']==1407 and study['focusMethod']==sha(P/'focus080.py')
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/080-props.json')
    assert list(rig)==selection['selected'] and set(rig)==set(a['meta'])
    assert [Path(x).name for x in paths]==['Fountain_1_1.fbx']
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    import snackmesh078
    setup=(paths[0]+'\n'+json.dumps(snackmesh078.body(R/next(iter(rig))),separators=(',',':'),allow_nan=False)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(80)),
             shader=shader,model=sha(math),route=sha(P/'snackmesh078.py'),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score080.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('fountain080-'+key)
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
    ticket=g.SingleWorker(W/'fountain080-worker.json')
    ticket.acquire()
    try:
        with reserve('fountain080-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('fountain080-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            assert inputs(kind,rows,src)[0]==cfg
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogFountain080.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG080_KEY=key,CATALOG080_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
    tilt=math.radians(m['pitch'])
    yaw=math.radians(m['yaw'])
    for x,y,z in witnesses(m):
        col=x*math.cos(yaw)-z*math.sin(yaw)
        row=(y-m['focus'])*math.cos(tilt)+(z*math.cos(yaw)+x*math.sin(yaw))*math.sin(tilt)
        yield 540+col*m['scale'],462-row*m['scale']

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
            assert 15<px<1065 and 102<py<834,(head,j,px,py)
            count+=1
            error=max(error,err)
    return dict(centres=count,maxError=error,frames=len(rows))


def validate_samples(folder):
    import show080 as show
    proof=folder/'check.csv'
    cells=list(csv.DictReader(proof.read_text('utf-8-sig').splitlines()))
    assert len(cells)==482
    worst=0.
    for j,r in enumerate(cells):
        table=show.COARSE if j<241 else show.FINE
        f=j%241
        k,u,h,l=show.lookup(table,f/60)
        assert (int(r['intervals']),int(r['frame']),int(r['left']))==(len(table)-1,f,k)
        for name,want in [('curve',show.height(f/60)),('held',h),('linear',l),('fraction',u)]:
            e=abs(float(r[name])-want)
            assert e<.00002,(j,name,e)
            worst=max(worst,e)
    return dict(path=sha(proof),maxDelta=worst,rows=len(cells))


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
    model,imported,vertices,triangles=(folder/'geometry.txt').read_text('utf-8-sig').strip().split(',')
    assert model=='Fountain_1_1.fbx' and int(imported)==2524 and [int(vertices),int(triangles)]==[1270,2524]
    stats=validate_points(samples,rows)
    stats['calibration']=validate_samples(folder)
    print('Bounds',stats)
    result=dict(config=cfg,folder=folder.name,geometry=sha(folder/'geometry.txt'),trace=sha(path),frames=[sha(folder/f'{i:05}.png')for i in range(len(rows))],stats=stats)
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
