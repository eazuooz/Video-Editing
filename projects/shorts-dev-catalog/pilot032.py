"""Run and independently measure a signed grass lab capture."""
from decisions import *
import grass032, score032
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'032'
file='CatalogGrass032.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pilot_rows():
    return score032.samples()

def inputs(kind,rows,src):
    assert kind in ('pilot','full') and src==file+'.txt'
    draft=P/'drafts/032-framing.json'
    assert sha(draft)=='97156c624044314de85d0cde50d8b9731b1df72fe1967a6b9d4d23b0aa1d8823'
    assert score032.verify()['frames']==len(pilot_rows())
    if kind=='pilot':
        assert pilot_rows()==rows and sha(planpath(32))==sha(draft)
    else:
        assert sha(P/'trials/032-voice-gate.json') and sha(planpath(32))==read(P/'trials/032-voice-gate.json')['plan']
    meta=P/'trials/032-input.json'
    assert sha(meta)=='192f1cb22868b2aa9fb2794b00d5486d24a762735a6a32d66c17a4555d75692c'
    a=read(meta)
    math=P/'trials/032-grass.json'
    assert sha(math)==a['experiment'] and sha(P/'grass032.py')==read(math)['driver']
    assert json.loads(json.dumps(grass032.test()))==read(math)['checks']
    ref=P/'trials/032-reference-listening.json'
    assert sha(ref)==a['sourceTrial'] and sha(root/'reference-survey.json')==read(ref)['survey']
    assert read(ref)['fullAudioReviewedByAssistant']
    survey=P/'trials/032-game-survey.json'
    assert sha(survey)=='a2a1f2e50aa45a5eb1d696d7fbefe4a3f9ece0c6885601f0305ccd733813285e'
    media=read(survey)['source']
    win=root/'windows-524690c2320556f6.json'
    assert sha(win)=='af9299c975c9f969c8237a9055562ebdf9a24a91775d3db70361784e2a8da9ba'
    assert sha(win.with_suffix('.jpg'))==read(win)['photo'] and len(read(win)['items'])==3
    p=read(planpath(32))
    assert p['clip']==media['id']=='FZysTBC5850'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(32,p,inventory(),kind=='full')==a['checks']
    assert read(O/'status.json')['remaining'][0]==32 and not (P/'delivery/032.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    for asset,fingerprint in a['assets'].items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    assert len(paths)==1 and paths[0].endswith('Grass_A_1.fbx')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(32)),
             shader=sha(P/"Grass032.shader.txt"),model=sha(math),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score032.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('grass032-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'grass032-worker.json')
    ticket.acquire()
    try:
        with reserve('grass032-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('grass032-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            material=editor/'Grass032.shader'
            if material.exists() and sha(material)!=cfg['shader']:
                prev=sha(material)
                assert any(read(p)['shader']==prev for p in root.glob('grass032-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(material.read_bytes())
                assert sha(archive)==prev==sha(material)
                material.write_bytes((P/'Grass032.shader.txt').read_bytes())
            if not material.exists():
                with material.open('xb')as fp:fp.write((P/'Grass032.shader.txt').read_bytes())
            assert sha(material)==cfg['shader']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogGrass032.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG032_KEY=key,CATALOG032_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
    assert 'Instancing True material True' in geometry
    log=folder.with_suffix('.log').read_text('utf8',errors='replace')
    assert not re.search(r'(?i)shader error|error CS[0-9]{4}|instancing (?:is )?not supported|invalidoperationexception|drawmeshinstanced:|material needs to enable instancing',log)
    record=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    hashes={}
    for i,(s,r) in enumerate(zip(rows,record,strict=True)):
        f=folder/f'{i:05}.png'
        with Image.open(f) as im:
            assert im.size==(1080,1080) and im.format=='PNG'
            im.verify()
        hashes[f.name]=sha(f)
        assert (int(r['frame']),int(r['id']),int(r['view']))==(i,s['id'],s['view'])
        for field in ('t','angle','shift','cards'):
            assert abs(float(r[field])-s[field])<.0001
        def match(key,value):
            assert abs(float(r[key])-value)<.0001,(s['id'],s['t'],key,r[key],value)
        view=s['view']
        if view==1:match('retained',s['count'])
        if view==2:match('height',1-.901*s['zoom'])
        if view==3:
            match('root',s['shift']*(1-s['pin']))
            match('tip',s['shift'])
        if view==5:
            match('positions',s['count'])
            match('requests',1 if s['group'] else s['count'])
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
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score032.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
