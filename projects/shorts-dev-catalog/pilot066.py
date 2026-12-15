"""Capture the 066 bakery first-person shadow tests."""
from decisions import *
import score066
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'066'
file='CatalogBakery066.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    points=[(3,0),(3,60),(10,60),(11,60),(13,0),(14,60),(19,0),(22,60),
            (23,0),(24,60),(25,60),(27,30),(29,30),(37,0),(38,60),(42,0),(43,30),(44,60),
            (47,60),(51,0),(53,60),(56,0),(62,0),(64,60),(66,60),(67,60)]
    return [score066.pose(i,t) for i,t in points]


def pilot_rows():
    return list(score066.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/066-pilot.json'
    meta=P/'trials/066-input.json'
    assert sha(meta)=='436c0c10b8f50ecbf97db63e257d4402b9d8f6f47809afa87619d5c686028717'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(66))==sha(draft)
    else:
        assert sha(planpath(66))==read(P/'trials/066-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/066-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'bakery066.py'
    media=read(P/'trials/066-game-study.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(66))
    assert p['clip']==media['id']=='8Hj5lBrMTtM'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(66,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==66 and not (P/'delivery/066.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    fbx,=[x for x in paths if x.endswith('.fbx')]
    palette,=[x for x in paths if x.endswith('.png')]
    selection=read(P/'trials/065-rig-selection.json')
    assert len(set(selection['selected']))==10
    assert Path(fbx).name=='Tourist_male.fbx'
    paths=[fbx,palette,*selection['selected']]
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(66)),
             shader=shader,model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score066.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('bakery066-'+key)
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
    ticket=g.SingleWorker(W/'bakery066-worker.json')
    ticket.acquire()
    try:
        with reserve('bakery066-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('bakery066-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogBakery066.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG066_KEY=key,CATALOG066_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
        assert r['camera']==m['camera'] and abs(float(r['fov'])-m['fov'])<.0001
        assert all(math.isfinite(float(v))for k,v in r.items() if k!='camera')
        assert float(r['miss'])<.0001
        # The input projection is measured from the bottom left. PNG has its origin at the top left.
        from bakery066 import screen, wall_point
        body=[m['body'][0]+(.163 if m['view']==8 else 0), *m['body'][1:]]
        assert math.dist([float(r['bodyW'+k])for k in 'XYZ'],body)<.00001
        def pixel(pair):
            return [1080*pair[0],1080*(1-pair[1])]
        for point,where in [('eyeXY','bun'),('shadowXY','wall')]:
            if r['camera']!='eye':continue
            dist=math.dist([float(r[where+a])for a in 'XY'],pixel(screen(wall_point(body)) if point=='shadowXY' else m[point]))
            assert dist<.003,(i,dist)
        if r['camera']=='counter' and m['view']==3:
            assert math.dist([float(r['bun'+a])for a in 'XY'],pixel(m['customerXY']))<.003
    stats={k:[min(float(p[k])for p in samples),max(float(p[k]) for p in samples)]for k in ['miss','bunX','bunY','wallX','wallY']}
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
