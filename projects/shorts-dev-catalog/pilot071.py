"""Capture the 071 warehouse and contact study."""
from decisions import *
import score071
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'071'
file='CatalogWarehouse071.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    keys=[(3,0),(4,30),(5,30),(8,60),(10,60),(15,60),(16,60),(17,60),
          (19,60),(22,60),(27,60),(28,60),(31,60),(37,30),(38,30),(39,60),
          (42,30),(45,60),(46,60),(47,60),(50,30),(53,60),(56,60),(59,60),
          (60,60),(66,60),(68,60),(70,60),(74,60),(77,0),(77,30),(78,30)]
    points=[(i,t)for i,t in keys]
    return [score071.pose(i,t) for i,t in points]


def pilot_rows():
    return list(score071.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/071-pilot.json'
    meta=P/'trials/071-input-v2.json'
    assert sha(meta)=='8dc006468f7d5bb0ad04b3418592041498706f74de4f5ffcad4e19c337ca7f56'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(71))==sha(draft)
    else:
        assert sha(planpath(71))==read(P/'trials/071-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/071-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'parcels071.py'
    media=read(P/'trials/071-game-study.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(71))
    assert p['clip']==media['id']=='PHFFu4cJWVc'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(71,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==71 and not (P/'delivery/071.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    study=read(P/'drafts/071-shot-study.json')
    assert study['frameAudit']['selected']==1674 and study['focusMethod']==sha(P/'focus071.py')
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/071-crates-study.json')
    assert rig==selection['assets'] and a['meta']==selection['meta']
    names=['BoxWooden_1_A.fbx','Forklift.fbx','Pallet_1_1.fbx','Box_1.fbx','Basketball.fbx']
    paths=[x for name in names for x in paths if Path(x).name==name]
    assert list(map(lambda p:Path(p).name,paths))==names
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(71)),
             shader=shader,model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score071.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('parcels071-'+key)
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
    ticket=g.SingleWorker(W/'parcels071-worker.json')
    ticket.acquire()
    try:
        with reserve('parcels071-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('parcels071-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogWarehouse071.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG071_KEY=key,CATALOG071_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




def projections(m):
    tilt=math.radians(m['pitch'])
    for name,stride in [('boxes',9),('balls',5)]:
        data=m[name]
        for j in range(0,len(data),stride):
            x,y,z=data[j:j+3]
            if name=='boxes':y+=data[j+4]/2
            row=(y-m['focus'])*math.cos(tilt)+z*math.sin(tilt)
            yield 540+x*m['scale'],462-row*m['scale']


def validate_points(samples,rows):
    count=0
    error=0.
    for i,(rec,m) in enumerate(zip(samples,rows,strict=True)):
        head=[int(rec[n])for n in ('frame','id','tick','view','count','flags','step')]
        assert head==[i,m['id'],m['tick'],m['view'],len(m['balls'])//5+len(m['boxes'])//9,m['flags'],m['step']]
        values=list(map(float,[rec['centres'],*rec[None]]))
        for j,((x,y),px,py) in enumerate(zip(projections(m),values[::2],values[1::2],strict=True)):
            err=math.hypot(x-px,y-py)
            assert err<.01,(head,j,err)
            assert 15<px<1065 and 102<py<834,(head,j,px,py)
            count+=1
            error=max(error,err)
    return dict(centres=count,maxError=error,frames=len(rows))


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
    assert len((folder/'geometry.txt').read_text('utf-8-sig').strip().split(','))==5
    stats=validate_points(samples,rows)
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
