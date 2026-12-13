"""Run and independently measure a car crossing in musical time."""
from decisions import *
import score037
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'037'
file='CatalogBeat037.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pilot_rows():
    return list(score037.pilot_rows())

def inputs(kind,rows,src):
    assert kind in ('pilot','full') and src==file+'.txt'
    draft=P/'drafts/037-framing.json'
    meta=P/'trials/037-input.json'
    math=P/'trials/037-motion.json'
    assert sha(meta)=='c8b8948af86ba32b17c8442ac41f62df071766bc58ea688f5281c4d43ef96d58'
    assert sha(math)=='aadef2262cb3e2240189fafbbdd3876337801f8d229d759a41031a351e0a72c4'
    a=read(meta)
    assert sha(draft)==read(math)['draft']==a['plan']
    assert sha(P/'score037.py')==read(math)['driver']
    assert read(math)['clock']==score037.check_clock()
    assert sha(P/'trials/037-sound-comparison.json')==a['sound']
    music=read(P/'trials/037-sound-comparison.json')
    assert sha(root/music['music'])==music['musicSha'] and sha(P/'music037.py')==read(math)['music']
    for name,z in music['tracks'].items():
        assert sha((root/music['music']).with_name(name+'.wav'))==z['sha']
    if kind=='pilot':
        assert pilot_rows()==rows and sha(planpath(37))==sha(draft)
    else:
        assert sha(planpath(37))==read(P/'trials/037-voice-gate.json')['plan']
    ref=P/'trials/037-reference-listening.json'
    assert sha(ref)==a['sourceTrial'] and sha(root/'reference-survey.json')==read(ref)['survey']
    assert read(ref)['fullAudioReviewedByAssistant']
    survey=P/'trials/037-game-survey.json'
    framing=P/'trials/037-framing.json'
    assert sha(framing)==read(math)['framing'] and sha(survey)==read(framing)['source']
    media=read(survey)['source']
    win=root/read(framing)['window']
    assert sha(win)==read(framing)['events'] and sha(win.with_suffix('.jpg'))==read(framing)['sheet']
    p=read(planpath(37))
    assert p['clip']==media['id']=='g8ijyQu_6ao'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(37,p,inventory(),kind=='full')==a['checks']
    assert read(O/'status.json')['remaining'][0]==37 and not (P/'delivery/037.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    assert [Path(f).name for f in paths]==['Car_1_MC_A.fbx']
    shader=sha(editor/'DevSpatial.shader')
    assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(37)),
             shader=shader,model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score037.py'),settings=digest(setup),score=digest(body),count=len(rows))
    if kind=='pilot':assert cfg['score']==read(math)['score']
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('beat037-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'beat037-worker.json')
    ticket.acquire()
    try:
        with reserve('beat037-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('beat037-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogBeat037.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG037_KEY=key,CATALOG037_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
    geometry=(folder/'geometry.txt').read_text('utf8').splitlines()
    assert len(geometry)==3 and all(len(line)>12 for line in geometry)
    log=folder.with_suffix('.log').read_text('utf8',errors='replace')
    assert not re.search(r'(?i)shader error|error CS[0-9]{4}|InvalidOperationException|NullReferenceException|ArgumentException|IndexOutOfRangeException',log)
    record=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    hashes={}
    for i,(s,r) in enumerate(zip(rows,record,strict=True)):
        f=folder/f'{i:05}.png'
        with Image.open(f) as im:
            assert im.size==(1080,1080) and im.format=='PNG'
            im.verify()
        hashes[f.name]=sha(f)
        assert int(r['frame'])==i
        for field in ('view','tick','offset','passed','layers'):
            assert abs(float(r[field])-s[field])<.00001,(i,field,s,r)
        assert abs(float(r["nose"])-(s["offset"]-60)*8/60)<.00002
    return hashes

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
            pen.text((x+4,y+195),f"{i:02}    D{s['view']} {s['tick']}f")
        page.save(sheet,quality=97)
        store(out,dict(inputs=cfg,frames=hashes,capture=folder.as_posix(),trace=sha(folder/'trace.csv'),
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score037.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
