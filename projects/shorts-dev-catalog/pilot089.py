"""Capture the 089 greenhouse experiment."""
from decisions import *
import score089
from PIL import Image, ImageDraw
import csv,math
editor=R/unity/'Assets/Editor'
root=Q/'089'
file='CatalogMist089.cs'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def probe_rows():
    return [score089.pose(i,j) for i,last in score089.TICKS.items() for j in (last//2,last)]


def pilot_rows():
    return list(score089.testposes())

def inputs(kind,rows,src):
    assert kind in ('probe','pilot','full') and src==file+'.txt'
    draft=P/'drafts/089-pilot.json'
    meta=P/'trials/089-input-v2.json'
    assert sha(meta)=='a3f8e7f18ec9893530e36ae1df69e212a2ada119c12ed1cc0992427fbc0b7099'
    a=read(meta)
    assert sha(draft)==a['plan']
    assert all(sha(P/name)==pin for name,pin in a['inputPins'].items())
    if kind in ('pilot','probe'):
        assert (pilot_rows() if kind=='pilot' else probe_rows())==rows and sha(planpath(89))==sha(draft)
    else:
        assert sha(planpath(89))==read(P/'trials/089-voice-gate.json')['plan']
    assert sha(root/a['closeups'])==a['closeupSha']
    assert all(sha(R/(name+'.meta'))==pin for name,pin in a['meta'].items())
    framing=a
    ref=read(P/'trials/089-reference-listening.json')
    assert sha(root/'reference-survey.json')==ref['survey'] and ref['fullAudioReviewedByAssistant']
    math=P/'mist089.py'
    media=read(P/'trials/089-game-study-v3.json')['source']
    win=root/a['sourceStudy']
    assert sha(win)==a['studySha'] and read(win)['source']==media['sha256']
    p=read(planpath(89))
    assert p['clip']==media['id']=='yDpw9_oe1Eg'
    assert sha(D/'game'/media['id']/media['name'])==media['sha256']
    assert check(89,p,inventory(),kind=='full')==framing['checks']
    assert read(O/'status.json')['remaining'][0]==89 and not (P/'delivery/089.json').exists()
    assert not (root/'pass-1.json').exists()
    assets={};paths=[]
    study=read(P/'drafts/089-shot-study.json')
    assert study['frameAudit']['selected']==948 and study['focusMethod']==sha(P/'focus089.py')
    rig=a['assets'].copy()
    for asset,fingerprint in rig.items():
        assert sha(R/asset)==fingerprint
        paths.append(asset.split('unity/VideoEditing/')[1])
        for name in (asset,asset+'.meta'):assets[name]=sha(R/name)
    selection=read(P/'trials/089-props.json')
    assert list(rig)==selection['paths'] and set(rig)==set(a['meta'])
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    shader=sha(P/'Mist089.shader.txt')
    from farm089 import plants
    parts=[*paths,*[json.dumps(model,separators=(',',':'),allow_nan=False)for model in plants()]]
    setup=('\n'.join(parts)+'\n').encode()
    code=(P/src).read_bytes()
    body=''.join(json.dumps(line,separators=(',',':'),allow_nan=False)+'\n' for line in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(Path(__file__)),assets=assets,plan=sha(planpath(89)),
             shader=shader,model=sha(math),route=sha(P/'farm089.py'),engine=inventory()['Unity'],
             game=sha(win),motion=sha(P/'score089.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body

def capture(kind, rows, src=file+'.txt'):
    cfg,code,settings,score=inputs(kind,rows,src)
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    folder=W/('mist089-'+key)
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
    ticket=g.SingleWorker(W/'mist089-worker.json')
    ticket.acquire()
    try:
        with reserve('mist089-'+kind):
            assert not (R/unity/'Temp/UnityLockfile').exists()
            assert inputs(kind,rows,src)[0]==cfg
            assert not any(p.exists()for p in (folder,log,attempt))
            if target.exists() and sha(target)!=cfg['source']:
                prev=sha(target)
                assert any(read(p)['source']==prev for p in root.glob('mist089-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(target.read_bytes())
                assert sha(archive)==prev==sha(target)
                target.write_bytes(code)
            if not target.exists():
                with target.open('xb') as f:f.write(code)
            assert sha(target)==cfg['source']
            assert inputs(kind,rows,src)[0]==cfg
            material=editor/'Mist089.shader'
            if material.exists() and sha(material)!=cfg['shader']:
                prev=sha(material)
                assert any(read(p)['shader']==prev for p in root.glob('mist089-*-attempt.json'))
                archive=W/(prev+'.txt')
                if not archive.exists():
                    with archive.open('xb') as f:f.write(material.read_bytes())
                assert sha(archive)==prev==sha(material)
                material.write_bytes((P/'Mist089.shader.txt').read_bytes())
            if not material.exists():
                with material.open('xb')as fp:fp.write((P/'Mist089.shader.txt').read_bytes())
            assert sha(material)==cfg['shader']
            store(attempt,cfg)
            for ext,content in [('.txt',settings),('.jsonl',score)]:
                with folder.with_suffix(ext).open('xb') as f:f.write(content)
            cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            print(folder,flush=True)
            cmd=[cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogMist089.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
            proc=subprocess.Popen(cmd,env=dict(os.environ,CATALOG089_KEY=key,CATALOG089_STAGE='pilot' if kind=='probe' else kind),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:ticket.update(child=g.identity(proc.pid))
            finally:rc=proc.wait()
            assert rc==0,(rc,log)
        assert sha(target)==cfg['source'] and (folder/'done.txt').exists()
    finally:ticket.close()
    return folder,cfg




import math
def validate_points(samples,rows):
    import numpy as np
    assert len(samples)==2*len(rows)
    margins=[]
    errors=[]
    for j,r in enumerate(samples):
        ix,panel=divmod(j,2)
        s=rows[ix]
        assert int(r['frame'])==ix and int(r['panel'])==panel
        assert all(int(r[k])==s[k] for k in ['view','id','tick','step','cost'])
        assert int(r['filled'])==len(s['other' if panel else 'field'])
        assert abs(float(r['light'])-s['light'])<.0001
        cam=s['below' if panel else 'above']
        for name,point in zip('pqr',score089.markers(s,panel),strict=True):
            x,y=score089.project(cam,point,panel)
            dx,dy=float(r[name+'X'])-x,float(r[name+'Y'])-y
            margins.append(min(x,1080-x,y-540*panel,540+540*panel-y))
            errors.append(max(abs(dx),abs(dy)))
    assert max(errors)<.01 and min(margins)>8
    return dict(worst=max(errors),minMargin=min(margins),checks=len(errors))


def optical(folder,rows):
    import numpy as np
    tones={}
    for j,s in enumerate(rows):
        if s['tick']!=score089.TICKS[s['id']]:
            continue
        with Image.open(folder/f'{j:05}.png') as pic:
            assert pic.size==(1080,1080)
            rgb=np.asarray(pic,dtype=float)
            assert all(block.std()>9 for block in [rgb[:540],rgb[540:]]),s['id']
            if s['id'] in (27,29,31,32):
                tones[str(s['id'])]=rgb[275:300,525:555].mean(axis=(0,1)).round(2).tolist()
    if len(tones)==4:
        print('Lamp RGB',tones,flush=True)
        assert tones['27'][0]>tones['29'][0]>tones['31'][0] and tones['32']==tones['31']
        for key,lit in [('29',.60653),('31',.36788)]:
            ratio=(tones[key][0]-.025*255)/(tones['27'][0]-.025*255)
            assert abs(ratio-lit)<.012
    return tones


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
    geo=(folder/'geometry.txt').read_text('utf-8-sig').strip().splitlines()
    assert geo==['0 1035 1865','1 1212 1864','2 218 410']
    assert sha(editor/'Mist089.shader')==cfg['shader']
    stats=validate_points(samples,rows)
    stats['transmittedRGB']=optical(folder,rows)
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
