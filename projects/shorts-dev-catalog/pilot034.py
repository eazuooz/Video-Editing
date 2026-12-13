"""Run and independently measure a controlled acoustics lab capture."""
from decisions import *
import score034
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'034'
file='CatalogSound034.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pilot_rows():
    return score034.samples()

def inputs(kind,rows,src):
    assert kind in ('pilot','full') and src==file+'.txt'
    draft=P/'drafts/034-sound.json'
    assert sha(draft)=='dfec7fb333fe4a14dbe81c7897290e7fce59ac82a6b89d06509090f21f328d79'
    assert score034.verify()['frames']==len(pilot_rows())
    if kind=='pilot':
        assert pilot_rows()==rows and sha(planpath(34))==sha(draft)
    else:
        assert sha(planpath(34))==read(P/'trials/034-voice-gate.json')['plan']
    meta=P/'trials/034-input.json'
    math=P/'trials/034-listening-slots.json'
    assert sha(meta)=='2e512d4bdc28da6053ff08fb26324c6a093e9f0aaed5eb0d21a30957ae8a92d9'
    a=read(meta)
    assert sha(P/'trials/034-acoustics.json')==a['experiment']==read(math)['basis']
    ref=P/'trials/034-reference-listening.json'
    assert sha(ref)==a['sourceTrial'] and sha(root/'reference-survey.json')==read(ref)['survey']
    assert read(ref)['fullAudioReviewedByAssistant']
    survey=P/'trials/034-game-survey.json'
    assert sha(survey)=='52ef97d7b4ce2c715b6cef0f8b556b4b1d379fc8aef6db29e22bcb9173db5881'
    media=read(survey)['source']
    win=root/'windows-6d0d357415a80866.json'
    assert sha(win)=='bc4cc0c9d6ed272e0b0fe59d93760781381bb55db4aadb3b6a6b158074bc758f'
    assert sha(win.with_suffix('.jpg'))==read(win)['photo'] and len(read(win)['items'])==4
    p=read(planpath(34))
    assert p['clip']==media['id']=='vSjirHAvNPQ'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(34,p,inventory(),kind=='full')==a['checks']
    assert read(O/'status.json')['remaining'][0]==34 and not (P/'delivery/034.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    assert [Path(f).name for f in paths]==['Cone_1.fbx','Car_1_A.fbx','Wall_A_1_1.fbx','BrickWall_1_1.fbx']
    assert sha(editor/'Grass032.shader')==sha(P/'Grass032.shader.txt')=='e4f3b97f6d6bc0e5f11912d670741f734cab420318721c82609fe3901ded5fdf'

    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(34)),
             shader=sha(P/"Grass032.shader.txt"),model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score034.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('sound034-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'sound034-worker.json')
    ticket.acquire()
    try:
        with reserve('sound034-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('sound034-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogSound034.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG034_KEY=key,CATALOG034_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
    assert len(geometry)==4 and all(int(line.split()[0])>0 for line in geometry)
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
        actual=(int(r['tone']),int(r['enclosed']))
        assert actual==score034.expected(s),(i,s,actual,score034.expected(s))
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
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score034.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
