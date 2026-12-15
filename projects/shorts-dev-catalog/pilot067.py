"""Capture the 067 garden camera and height tests."""
from decisions import *
import score067
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'067'
file='CatalogGarden067.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    points=[(4,0),(5,60),(11,60),(15,60),(17,60),(22,60),(24,60),(29,60),
            (30,60),(34,60),(37,60),(40,30),(41,20),(43,60),(47,60),(48,7),
            (49,30),(52,60),(54,60),(55,60),(59,60),(60,60),(61,60),(62,60),
            (64,60),(66,30),(67,60)]
    return [score067.pose(i,t) for i,t in points]


def pilot_rows():
    return list(score067.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/067-pilot.json'
    meta=P/'trials/067-input.json'
    assert sha(meta)=='a5307ba1fab0e575d01154ca74c5fa28ad090c82086c37c2a8cd88547f34e9b0'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(67))==sha(draft)
    else:
        assert sha(planpath(67))==read(P/'trials/067-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/067-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'garden067.py'
    media=read(P/'trials/067-game-study.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(67))
    assert p['clip']==media['id']=='wvEufS_bIz0'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(67,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==67 and not (P/'delivery/067.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/067-garden-study.json')
    assert rig==selection['assets'] and a['meta']==selection['meta']
    names=['Grass_A_1.fbx','Water Lily Flower.fbx','Flat Rock_1.fbx']
    paths=[x for name in names for x in paths if Path(x).name==name]
    assert list(map(lambda p:Path(p).name,paths))==names
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(67)),
             shader=shader,model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score067.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('garden067-'+key)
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
    ticket=g.SingleWorker(W/'garden067-worker.json')
    ticket.acquire()
    try:
        with reserve('garden067-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('garden067-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogGarden067.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG067_KEY=key,CATALOG067_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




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
    for i,(r,m) in enumerate(zip(samples,rows,strict=True)):
        assert [int(r[k]) for k in ('frame','id','view','tick')]==[i,m['id'],m['view'],m['tick']]
        assert all(math.isfinite(float(v))for v in r.values())
        assert float(r['error'])<.00001
        from garden067 import Camera,fly,floor
        assert math.dist([float(r['x']),float(r['y'])],m['firefly'][:2])<.00001
        x=m['firefly'][0]
        for panel,scale,origin,cam in [('main',78,351,Camera(m['yaw'],m['pitch'])),('side',102,808,Camera(0,0))]:
            targets=dict(Bug=m['firefly'],Cursor=m['point'],Flower=(8,m['flower'],0),Floor=(x,m['ground'],0),Flat=(x,floor(m['terrain'],0)+.75,0))
            for name,xyz in targets.items():
                a,b=cam.plane(xyz)
                q=[float(r[panel+name+axis])for axis in 'XY']
                assert math.dist(q,[540+a*scale,origin-b*scale])<.004,(i,name,q)
                assert 0<q[0]<1080 and (90<q[1]<612 if panel=='main' else 622<q[1]<994)
    stats={k:[min(float(p[k])for p in samples),max(float(p[k]) for p in samples)]for k in ['error','mainBugX','mainBugY','sideBugX','sideBugY']}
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
