"""Run one signed-off configuration of the direction experiments."""
from decisions import *
import dot031, score031, diagnostics031
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'031'
file='CatalogDot031.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inputs(kind,rows,src):
    assert kind in ('pilot','full')
    framing=P/'trials/031-framing.json'
    motion=P/'trials/031-motion.json'
    assert sha(motion)=='acde6f05ae9ca05438a9056146953ec5410e8e8d1ffbaba20f09692728606f8c'
    m=read(motion)
    for tag,f in [('design',framing),('score',P/'score031.py'),('code',P/'diagnostics031.py'),('model',P/'dot031.py')]:
        assert sha(f)==m['dependencies'][tag]
    assert sha(W/m['file'])==m['sha256']
    if kind=='pilot':assert pilot_rows()==rows
    info=read(framing)
    assert score031.verify()==info['tests']
    assert dot031.test()==json.loads(json.dumps(read(P/'trials/031-math.json')['tests']))
    game=P/'trials/031-game-survey.json'
    assert sha(game)==info['source']
    clip=read(game)['source']
    assert sha(D/'game'/clip['id']/clip['name'])==clip['sha256']
    assert all(sha(root/r['path'])==r['sha256'] and sha(P/r['driver'])==r['driverSha'] for r in info['passes'])
    assert sha(P/'trials/031-input.json')=='ce4bf0e1be39a44e2a92ef7d40545bbcd0cd324d9f4de1c83d519b4481fb7f51'
    a=read(P/'trials/031-input.json')
    assert sha(root/'reference-survey.json')==read(P/'trials/031-reference-listening.json')['survey']
    p=read(planpath(31));assert check(31,p,inventory(),kind=='full')==a['checks']
    assert sha(P/'drafts/031-framing.json')==info['draft']
    if kind=='pilot':assert sha(planpath(31))==info['draft']
    assert read(O/'status.json')['remaining'][0]==31 and not (P/'delivery/031.json').exists()
    assert not (root/'pass-1.json').exists()
    assert (P/src).resolve().parent==P.resolve()
    paths=[];assets={}
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    paths=[next(x for x in paths if x.endswith(k+'.fbx'))for k in ('Character_1_1_1','Walk_A','Idle_A')]
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(31)),
             shader=sha(P/"Dot031.shader.txt"),model=sha(motion),engine=inventory()['Unity'],
             settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('dot031-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'dot031-worker.json')
    ticket.acquire()
    try:
        with reserve('dot031-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('dot031-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            material=editor/'Dot031.shader'
            if material.exists() and sha(material)!=cfg['shader']:
                prev=sha(material)
                assert any(read(p)['shader']==prev for p in root.glob('dot031-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(material.read_bytes())
                assert sha(archive)==prev==sha(material)
                material.write_bytes((P/'Dot031.shader.txt').read_bytes())
            if not material.exists():
                with material.open('xb')as fp:fp.write((P/'Dot031.shader.txt').read_bytes())
            assert sha(material)==cfg['shader']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogDot031.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG031_KEY=key,CATALOG031_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg



def inspect_capture(folder,cfg,rows):
    assert sha(folder.with_suffix('.jsonl'))==cfg['score']
    ver,size=(folder/'done.txt').read_text('utf-8-sig').split()
    assert ver==cfg['engine']['version'] and int(size)==len(rows)==len(list(folder.glob('*.png')))
    record=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    hashes={}
    for i,(s,r) in enumerate(zip(rows,record,strict=True)):
        f=folder/f'{i:05}.png'
        with Image.open(f) as im:
            assert im.size==(1080,1080) and im.format=='PNG'
            im.verify()
        hashes[f.name]=sha(f)
        assert (int(r['frame']),int(r['id']),int(r['view']))==(i,s['id'],s['view'])
        for field in ('t','x','z','step','face','angle','wall','weight'):
            assert abs(float(r[field])-s[field])<.0001
        predicted=diagnostics031.observe(s)
        def match(key,value):
            assert abs(float(r[key])-value)<.0001,(s['id'],s['t'],key,r[key],value)
        if s['view'] in (2,3):
            match('foot',0)
            assert 0<=float(r['gait'])<=1
            assert r['signal']==predicted.get('signal',predicted.get('room'))
        if s['view']!=3:match('dot',predicted['cosine'])
        if s['view']<3:
            match('tipX',predicted['tip'][0])
            match('tipZ',predicted['tip'][1])
        if s['view']==4:
            match('direct',predicted['direct'])
            if predicted['cosine']>.32:
                a,b=predicted['tangentSpan']
                match('span',b-a)
    return hashes

def pilot_rows():
    task=read(P/'trials/031-motion.json')
    rows=[r['pose'] for r in read(W/task['file'])['rows']]
    assert rows==score031.samples()
    return rows+[score031.pose(23,t) for t in (0,.25,.75,1)]+[score031.pose(i,t) for i,t in [(18,.01),(19,.625),(20,.544),(20,.546),(26,.51),(27,.51)]]

def trial():
    rows=pilot_rows()
    folder,cfg=capture('pilot',rows)
    hashes=inspect_capture(folder,cfg,rows)
    out=root/(folder.name+'.json');sheet=out.with_suffix('.jpg')
    if not out.exists():
        page=Image.new('RGB',(6*196,218*((len(rows)+5)//6)),'#132137')
        pen=ImageDraw.Draw(page)
        for i,(f,s) in enumerate(zip(hashes,rows,strict=True)):
            x=i%6*196;y=i//6*218
            with Image.open(folder/f)as z:page.paste(z.resize((194,194),Image.Resampling.LANCZOS),(x,y))
            pen.text((x+4,y+195),f"{i:02}    cue {s['id']}     t={s['t']}")
        page.save(sheet,quality=97)
        store(out,dict(inputs=cfg,frames=hashes,capture=folder.as_posix(),trace=sha(folder/'trace.csv'),
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score031.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
