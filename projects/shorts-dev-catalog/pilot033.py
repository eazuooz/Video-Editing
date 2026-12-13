"""Run and independently measure a signed block lab capture."""
from decisions import *
import score033
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'033'
file='CatalogVoxel033.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pilot_rows():
    return score033.samples()

def inputs(kind,rows,src):
    assert kind in ('pilot','full') and src==file+'.txt'
    draft=P/'drafts/033-framing.json'
    assert sha(draft)==read(P/'trials/033-framing.json')['draft']=='bb0281416f8aa2fed23af0005a16838fcc97a6b9fada568bcfe283f7a25f74aa'
    assert score033.verify()['frames']==len(pilot_rows())
    if kind=='pilot':
        assert pilot_rows()==rows and sha(planpath(33))==sha(draft)
    else:
        assert sha(P/'trials/033-voice-gate.json') and sha(planpath(33))==read(P/'trials/033-voice-gate.json')['plan']
    meta=P/'trials/033-input.json'
    math=P/'trials/033-geometry.json'
    assert sha(meta)==read(math)['input']=='92a7ba2280fb97a20275b8302ab41c9488d79203765393e805ba29e8c3b4e9a6'
    a=read(meta)
    assert sha(P/'trials/033-voxel.json')==a['experiment']
    assert sha(P/'stage033.py')==read(math)['driver'] and sha(P/'mesh033.py')==read(math)['source']
    geo=W/read(math)['file']
    assert sha(geo)==read(math)['sha256']=='7089bbc8a4d760e9d6fb9e8618a3f2e50d2c2575f0b93dcd4df7fd180b7c50b1'
    ref=P/'trials/033-reference-listening.json'
    assert sha(ref)==a['sourceTrial'] and sha(root/'reference-survey.json')==read(ref)['survey']
    assert read(ref)['fullAudioReviewedByAssistant']
    survey=P/'trials/033-game-survey.json'
    assert sha(survey)=='ff3db0b766117a53c2da23391637750b0e9c0f8aa8847b216a28151b1272c77b'
    media=read(survey)['source']
    win=root/'windows-70dfadd5d81bf39d.json'
    assert sha(win)=='0f2b258937b9e57ed354ddcf64c448c5f3ef5812f51a5f7a80d2144fa50c6bb8'
    assert sha(win.with_suffix('.jpg'))==read(win)['photo'] and len(read(win)['items'])==4
    p=read(planpath(33))
    assert p['clip']==media['id']=='JeV5Vt0FBtQ'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(33,p,inventory(),kind=='full')==a['checks']
    assert read(O/'status.json')['remaining'][0]==33 and not (P/'delivery/033.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    assert len(paths)==1 and paths[0].endswith('BoxWooden_1_A.fbx')
    assert sha(editor/'Grass032.shader')==sha(P/'Grass032.shader.txt')=='e4f3b97f6d6bc0e5f11912d670741f734cab420318721c82609fe3901ded5fdf'
    paths.append(str(geo))
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(33)),
             shader=sha(P/"Grass032.shader.txt"),model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score033.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('voxel033-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'voxel033-worker.json')
    ticket.acquire()
    try:
        with reserve('voxel033-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('voxel033-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogVoxel033.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG033_KEY=key,CATALOG033_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
    assert 'contour 12 vertices' in geometry and 'seven=24' in geometry[2] and 'hollow=58' in geometry[2]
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
        assert (int(r['frame']),int(r['id']),int(r['view']))==(i,s['id'],s['view'])
        assert abs(float(r['t'])-s['t'])<.0001
        actual=(r['state'],int(r['faces']),int(r['emphasized']))
        assert actual==score033.expected(s),(i,s,actual,score033.expected(s))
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
            pen.text((x+4,y+195),f"{i:02}    cue {s['id']}     t={s['t']}")
        page.save(sheet,quality=97)
        store(out,dict(inputs=cfg,frames=hashes,capture=folder.as_posix(),trace=sha(folder/'trace.csv'),
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score033.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
