"""Render nine clock and prize experiments for review."""
from decisions import *
import score060
from PIL import Image, ImageDraw
import csv, math
editor=R/unity/'Assets/Editor'
root=Q/'060'
file='CatalogStreams060.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pilot_rows():
    return list(score060.testposes())

def inputs(kind,rows,src):
    assert kind in ('pilot','full') and src==file+'.txt'
    draft=P/'drafts/060-pilot.json'
    meta=P/'trials/060-input.json'
    assert sha(meta)=='f197f8a1d31478a9e0a105e863f918a7ad47116987471fa660ba8cdca11e13ec'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind=='pilot':
        assert pilot_rows()==rows and sha(planpath(60))==sha(draft)
    else:
        assert sha(planpath(60))==read(P/'trials/060-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    framing=a
    ref=read(P/'trials/060-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'streams060.py'
    media=read(D/'game/QA1nTTxS46w/evidence.json')
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(60))
    assert p['clip']==media['id']=='QA1nTTxS46w'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(60,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==60 and not (P/'delivery/060.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    rig=a['assets'].copy()
    assert all(sha(R/(asset+'.meta'))==a['meta'][asset] for asset in rig)
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    assert [Path(f).name for f in paths]==['Treasure_Chest.fbx','Apple.fbx']
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(60)),
             shader=shader,model=sha(math),scenes=sha(P/"trials/060-draw-survey.json"),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score060.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('clock060-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'clock060-worker.json')
    ticket.acquire()
    try:
        with reserve('clock060-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('clock060-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogStreams060.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG060_KEY=key,CATALOG060_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
    assert len(geometry)==2
    for stats in geometry:
        fields=stats.split(',')
        assert len(fields)==3 and int(fields[0])>4 and int(fields[1])>=4 and 0<float(fields[2])<=.5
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
        x,y=map(float,[r['x'],r['y']])
        assert 94<=x<=986 and 210<=y<=948,(i,x,y)
        for field in ('seed','cursor','slot','prize','split','swap','counters'):
            assert int(r[field])==s[field],(i,field,s[field],r[field])
        assert int(r['tint'])==0x51e3ff
        with Image.open(f) as im:
            rgb=im.getpixel((round(x),round(y)))[:3]
            assert rgb[2]>180 and rgb[2]-rgb[0]>85,(i,x,y,rgb)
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
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score060.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
