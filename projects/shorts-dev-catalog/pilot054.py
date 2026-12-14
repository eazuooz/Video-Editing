"""Render the eleven light experiments for review."""
from decisions import *
import score054
from PIL import Image, ImageDraw
import csv
editor=R/unity/'Assets/Editor'
root=Q/'054'
file='CatalogLight054.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pilot_rows():
    return list(score054.testposes())

def inputs(kind,rows,src):
    assert kind in ('pilot','full') and src==file+'.txt'
    draft=P/'drafts/054-pilot.json'
    meta=P/'trials/054-input.json'
    assert sha(meta)=='28c911898cc94c5dde82ed5942aaa809b601fc4e26fcebd7bdea43260809156d'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind=='pilot':
        assert pilot_rows()==rows and sha(planpath(54))==sha(draft)
    else:
        assert sha(planpath(54))==read(P/'trials/054-voice-gate.json')['plan']
    framing=a
    ref=read(P/'trials/054-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'blend054.py'
    media=read(D/'game/2VuB7n_XWBU/evidence.json')
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(54))
    assert p['clip']==media['id']=='2VuB7n_XWBU'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(54,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==54 and not (P/'delivery/054.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    rig=a['assets'].copy()
    assert all(sha(R/(asset+'.meta'))==a['meta'][asset] for asset in rig)
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    assert [Path(f).name for f in paths]==['Paper_Lamp_1 Asia.fbx']
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(54)),
             shader=shader,model=sha(math),layer=sha(P/"Light054.shader.txt"),scenes=sha(P/"trials/054-light-scenes.json"),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score054.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('light054-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'light054-worker.json')
    ticket.acquire()
    try:
        with reserve('light054-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('light054-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            material=editor/'Light054.shader'
            if material.exists() and sha(material)!=cfg['layer']:
                prev=sha(material)
                assert any(read(p)['layer']==prev for p in root.glob('light054-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(material.read_bytes())
                assert sha(archive)==prev==sha(material)
                material.write_bytes((P/'Light054.shader.txt').read_bytes())
            if not material.exists():
                with material.open('xb')as fp:fp.write((P/'Light054.shader.txt').read_bytes())
            assert sha(material)==cfg['layer']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogLight054.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG054_KEY=key,CATALOG054_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
    assert len(geometry)==1 and all(len(line)>12 for line in geometry)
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
        for field in ('view','tick','id'):
            assert int(r[field])==s[field],(field,s,r)
        with Image.open(f) as png:
            for j in range(4):
                x,y=(float(r[a+str(j)]) for a in 'xy')
                assert 0<x<1080 and 0<y<1080,(i,j,x,y)
            for j,rgb in enumerate(score054.expected(s)):
                x,y=(round(float(r[a+str(j)])) for a in 'xy')
                for dx,dy in ((0,0),(-2,-2),(2,2),(-2,2),(2,-2)):
                    sample=png.getpixel((x+dx,y+dy))[:3]
                    expected=tuple(round(c*255) for c in rgb)
                    assert max(abs(a-b) for a,b in zip(sample,expected))<=2,(i,j,s,sample,expected)
            if s['view']==6:
                for j,p in enumerate(s['panels'],2):
                    x,y=(round(float(r[a+str(j)])) for a in 'xy')
                    rim=png.getpixel((x,y))[:3]
                    assert max(abs(k-round(255*(.9-.81*p['rim']))) for k in rim)<=2,(i,j,rim)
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
            pen.text((x+4,y+195),f"{i:02}    D{s['view']} {s['id']} @ {s['tick']}")
        page.save(sheet,quality=97)
        store(out,dict(inputs=cfg,frames=hashes,capture=folder.as_posix(),trace=sha(folder/'trace.csv'),
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score054.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
