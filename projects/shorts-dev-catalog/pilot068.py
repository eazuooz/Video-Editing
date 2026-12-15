"""Capture the 068 festival roster, lights and rank tests."""
from decisions import *
import score068
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'068'
file='CatalogFestival068.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    points=[(3,0),(5,60),(6,30),(9,60),(12,60),(13,60),(15,30),(17,60),
            (21,60),(26,30),(28,60),(33,60),(40,30),(41,60),(43,60),
            (50,30),(51,40),(54,30),(54,60),(56,60),(59,60),(62,60),(63,60),
            (66,60),(68,60),(72,60),(74,60),(75,30),(76,60),(80,60),(82,60)]
    return [score068.pose(i,t) for i,t in points]


def pilot_rows():
    return list(score068.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/068-pilot.json'
    meta=P/'trials/068-input.json'
    assert sha(meta)=='c1fb960a4ba7d6ef007a4a539d1e326c717c73164a8130c25c93d58c345e88fa'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(68))==sha(draft)
    else:
        assert sha(planpath(68))==read(P/'trials/068-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/068-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'festival068.py'
    media=read(P/'trials/068-game-study.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(68))
    assert p['clip']==media['id']=='BeFlaQSrAIM'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(68,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==68 and not (P/'delivery/068.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/068-festival-study.json')
    assert rig==selection['assets'] and a['meta']==selection['meta']
    names=['BoxWooden_1_A.fbx','Paper_Lamp_1 Asia.fbx','Grass_A_1.fbx']
    paths=[x for name in names for x in paths if Path(x).name==name]
    assert list(map(lambda p:Path(p).name,paths))==names
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(68)),
             shader=shader,model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score068.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('festival068-'+key)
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
    ticket=g.SingleWorker(W/'festival068-worker.json')
    ticket.acquire()
    try:
        with reserve('festival068-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('festival068-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogFestival068.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG068_KEY=key,CATALOG068_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




def projections(m):
    """Expected 1080px geometry before applying 902px titles."""
    mode=m['mode']
    large=mode in ('many','work')
    matrix=mode in ('rank','fold')
    scale,pitch=(79,84) if large else (87,73) if matrix else (83,m['pitch'])
    pitch=math.radians(pitch)
    idx=m['id']
    for k in range(16):
        if large:
            row,col=divmod(k,4)
            r,c=row*16,col*16
            position=r*64+c
            x,z=(c-31.5)*.126,(31.5-r)*.126
            if mode=='work':
                lit=position<m['turns']
            elif m['view']==6:
                lit=position<m['active'] and m['coins'][position]=='1'
            else:
                lit=position<m['active'] and (score068.LARGE[position]<2048)!=m['flip']
            y=.112 if lit else .022
        elif matrix:
            row,col=m['tiles'][2*k:2*k+2]
            amount=0 if idx==50 else score068.smooth(m['progress']) if idx==51 else 1
            x=(k-7.5)*.64*(1-amount)+(col%4-1.5)*2.04*amount
            z=(1.5-row)*2.04*amount
            y=.77 if k==4 else .46
            if idx in (54,63) and k%4>k//4:y+=.6*math.sin(m['progress']*math.pi)
        else:
            x,y,z,_=m['coords'][4*k:4*k+4]
        yield (540+scale*x,540-scale*((y-1.05)*math.cos(pitch)+z*math.sin(pitch)))


def validate_points(samples,rows):
    peak=0.
    for i,(r,m) in enumerate(zip(samples,rows,strict=True)):
        assert [int(r[k]) for k in ('frame','id','view','tick')]==[i,m['id'],m['view'],m['tick']]
        assert all(math.isfinite(float(v))for v in r.values())
        assert int(r['lit'])==sum(m['lit'])
        assert all(int(r[key])==m[key] for key in ('active','count','turns'))
        for k,point in enumerate(projections(m)):
            q=[float(r[f'b{k}'+axis]) for axis in 'XY']
            err=math.dist(q,point)
            assert err<.004,(i,k,q,point)
            peak=max(peak,err)
            assert 0<q[0]<1080 and 70<q[1]<981
    return dict(maxError=peak,positions=len(samples)*16,
                yRange=[fn(float(r[f'b{k}Y']) for k in range(16) for r in samples) for fn in (min,max)])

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
    assert len((folder/'geometry.txt').read_text('utf-8-sig').strip().split(','))==3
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
