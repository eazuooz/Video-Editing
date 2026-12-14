"""Render the nine motion experiments for review."""
from decisions import *
import score055
from PIL import Image, ImageDraw
import csv, math
editor=R/unity/'Assets/Editor'
root=Q/'055'
file='CatalogChest055.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pilot_rows():
    return list(score055.testposes())

def inputs(kind,rows,src):
    assert kind in ('pilot','full') and src==file+'.txt'
    draft=P/'drafts/055-pilot.json'
    meta=P/'trials/055-input.json'
    assert sha(meta)=='4e05eb9d2d7239f771933283b8e3a3016573102da8ff13456dfb36e74a59ab45'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind=='pilot':
        assert pilot_rows()==rows and sha(planpath(55))==sha(draft)
    else:
        assert sha(planpath(55))==read(P/'trials/055-voice-gate.json')['plan']
    framing=a
    ref=read(P/'trials/055-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'easing055.py'
    media=read(D/'game/Y3sQkyUiG-Q/evidence.json')
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(55))
    assert p['clip']==media['id']=='Y3sQkyUiG-Q'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(55,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==55 and not (P/'delivery/055.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    rig=a['assets'].copy()
    assert all(sha(R/(asset+'.meta'))==a['meta'][asset] for asset in rig)
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    assert [Path(f).name for f in paths]==['Treasure_Chest.fbx']
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(editor/'DevSpatial.shader')
    setup=('\n'.join(paths)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(55)),
             shader=shader,model=sha(math),scenes=sha(P/"trials/055-menu-scenes.json"),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score055.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('chest055-'+key)
    log=folder.with_suffix('.log')
    attempt=root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        assert read(attempt)==cfg and sha(folder.with_suffix('.txt'))==cfg['settings']
        assert sha(folder.with_suffix('.jsonl'))==cfg['score']
        return folder,cfg
    assert not any(p.exists()for p in (folder,log,attempt)), 'Existing start. Read the attempt and log before continuing.'
    target=editor/file
    g=guard()
    ticket=g.SingleWorker(W/'chest055-worker.json')
    ticket.acquire()
    try:
        with reserve('chest055-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('chest055-*-attempt.json'))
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
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogChest055.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG055_KEY=key,CATALOG055_STAGE=kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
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
        assert abs(float(r["elapsed"])-s["elapsed"])<.00001
        assert 0<=s["elapsed"]<=1 and all(0<=v<=1 for v in s["open"])
        points=[(float(r['x'+str(j)]),float(r['y'+str(j)]))for j in range(4)]
        assert all(22<px<1058 and 130<py<954 for px,py in points)
        if s['id']==8:
            for j,(px,py) in enumerate(points):
                x=540+(-248 if j%2==0 else 248)+12+185*s["elapsed"]
                y=540-(190 if j<2 else -190)+119-188*s["open"][j]
                assert abs(px-x)<.01 and abs(py-y)<.01
        else:
            x=183+740*s['elapsed']
            assert abs(points[2][0]-x)<.01 and abs(points[3][0]-x)<.01
            assert abs(points[2][1]-(840-245*s['open'][-1]))<.01
            if s['view'] in (6,7):
                j=s['view']-6
                px,py=points[j]
                assert abs(px-([135,557][j]+[810,408][j]*s["elapsed"]))<.01
                assert abs(py-([504,495][j]-[288,245][j]*(1-s["open"][0])))<.01
            if s['view']!=6:
                for j,position in enumerate(s['open']):
                    hinge=(-270 if s['view']==7 else -44 if len(s['open'])==1 else -264+461*j)
                    height=144 if s['view']==7 else 150
                    radius=(340 if s['view']==7 else 345)*.51
                    turn=math.pi*.5*position
                    yaw,pitch=map(math.radians,(132,-12))
                    dx=math.sin(yaw)*math.cos(turn)
                    dy=math.cos(pitch)*math.sin(turn)-math.sin(pitch)*math.cos(yaw)*math.cos(turn)
                    assert abs(points[j][0]-(540+hinge+radius*dx))<.01
                    assert abs(points[j][1]-(540-height-radius*dy))<.01
        with Image.open(f) as png:
            for j in (range(4)if s['id']==8 else [0,1,2]if s['view']==7 or len(s["open"])>1 else [0,2]):
                x,y=map(round,points[j])
                color=png.getpixel((x,y))[:3]
                assert max(color)>185 and max(color)-min(color)>43,(i,j,x,y,color)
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
                       geometry=sha(folder/'geometry.txt'),sheet=sha(sheet),scoreSource=sha(P/'score055.py'),humanApproved=False))
    assert read(out)['frames']==hashes and read(out)['sheet']==sha(sheet)
    print(out.name,sha(out),len(hashes))

if __name__=='__main__':trial()
