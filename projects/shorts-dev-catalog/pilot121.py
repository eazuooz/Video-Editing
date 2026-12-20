"""Guarded 121 tabletop pilot. The check command only reads the CPU inputs."""
import csv
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageStat

from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, reserve, sha, refs, source
import score121 as score
import guide121 as guide


root=Q/'121'
editor=R/unity/'Assets/Editor'
plan=P/'drafts/121-pilot.json'
staged=('Counter121.cs','Rack121.cs','Marble121.cs','Marble121.shader')
PLAN='948535f3f89f33950c3fdd1f1521031f306290de676626f65b9292b10f2031f2'
LEAD='ea25e18c1a2df77783074d7ace137dd5cfd2e3fac6bb4ebbc3548c0dbcc2cf5c'
PALETTE=('3f7916fb7345fdc53bbd06536337f313196e42c32de155272bd672ade1b0d8dd',
         '0575a2b2acf7676fe336ffc1676f631cddcc0fd11e6cf89d11b50bbbda471917')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    if not __debug__:
        raise RuntimeError('Enable assertions for the catalog input checks')
    assert sha(plan)==PLAN
    spec=read(plan)
    lead=P/spec['candidateFile']
    study=read(lead)
    assert sha(lead)==LEAD==spec['study'] and spec['status']=='draft'
    assert spec['n']==study['n']==121 and study['code']=='B75' and study['localReviewOnly']
    assert study['id']==spec['clip']=='QA1nTTxS46w'
    assert sha(P/'queue.json')==study['queueCheck']['queue']
    assert 121 in read(O/'status.json')['remaining'] and 121 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/121.json',O/'121/captioned.mp4',P.parent/'shorts-dev-claude/records/121.json',
        D.parents[1]/'shorts-dev-claude/v1/output/121/captioned.mp4'))
    pinned=study['hashes']
    assert sha(P/'tickets121.py')==pinned['model'] and sha(P/'test_tickets121.py')==pinned['tests']
    assert study['testDesign']==score.summary()
    reference=study['referenceStudy']
    survey=root/'reference-survey.json'
    assert sha(survey)==reference['survey'] and read(survey)['B75']==reference['sources']
    for key,file in [('source',refs/source('B75')['local']),('sheet',root/'ref-B75-64.jpg'),
                     ('audio',Q/'reference/chunks/B75-scene.wav'),('transcript',Q/'reference/asr/B75.json')]:
        assert sha(file)==reference['sources'][key], file
    # Candidate identity only. The pilot neither reads nor decodes gameplay.
    evidence=D/'game'/study['id']/'evidence.json'
    assert sha(evidence)==pinned['media'] and read(evidence)['sha256']==pinned['file']
    env=inventory()
    demos=check(121,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==17 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    prop,=spec['assetSelection']['active']
    assert spec['assetSelection']['inputs']==[prop,prop+'.meta'] and all(prop in d['assets'] for d in demos)
    assert Path(prop).name=='EA03_Prop_Container_Barrel_01a.fbx'
    assets={p:sha(R/p) for p in spec['assetSelection']['inputs']}
    assert assets==pinned['assets']
    tex=Path(prop).parents[1]/'Textures/EA02_LPNP-Slavika_Colorsheet_v1.png'
    for ext,expected in zip(('', '.meta'),PALETTE):
        key=tex.as_posix()+ext
        assert sha(R/key)==expected, key
        assets[key]=expected
    paths=[Path(p).relative_to(unity) for p in (prop,tex)]
    assert all(f.parts[:3]==('Assets','ThirdParty','YamyamAssetLibrary') for f in paths)
    settings=''.join(f.as_posix()+'\n' for f in paths).encode()
    rows=list(score.pilot())
    assert set(score.KEYS)<={(s['id'],s['tick']) for s in rows}
    assert {s['id'] for s in rows}==set(score.VIEWS)
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    cfg=dict(plan=PLAN,study=LEAD,model=pinned['model'],assets=assets,driver=sha(Path(__file__)),
             font=sha(guide.FONT),timeline=sha(P/'score121.py'),guide=sha(P/'guide121.py'),
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='B75',gameplayIncluded=False)
    return digest(json.dumps(cfg,sort_keys=True).encode())[:16],cfg,settings,data


def write_once(path,data):
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    if path.read_bytes()!=data:
        raise ValueError('Preserve the previous file '+str(path))


def record(path,value):
    path.parent.mkdir(exist_ok=True,parents=True)
    write_once(path,(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())


def capture():
    key,cfg,settings,data = prepare()
    folder = W/('marble121-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'marble121-worker.json')
    ticket.acquire()
    try:
        with reserve('marble121-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior marble capture '+folder.name)
            assert prepare()[1]==cfg
            cache = json.loads(subprocess.check_output(
                ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in staged:
                path = editor/name
                if path.exists() and sha(path)!=cfg['unity'][name]:
                    raise FileExistsError('Different staged script '+str(path))
            for name in staged:
                source = (P/(name+'.txt')).read_bytes()
                assert digest(source)==cfg['unity'][name]
                write_once(editor/name,source)
            write_once(folder.with_suffix('.txt'),settings)
            write_once(folder.with_suffix('.jsonl'),data)
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod','Yamyam121.Marble121.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Marble pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,MARBLE121_KEY=key),cwd=R,
                                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                ticket.update(child=g.identity(proc.pid))
            finally:
                rc = proc.wait()
            if rc:
                raise RuntimeError((rc,log))
    finally:
        ticket.close()


def geometry(text):
    rows=list(csv.reader(text.splitlines()))
    if len(rows)!=2 or rows[0]!=['mesh','lods','vertices','triangles','width','depth']:
        raise ValueError('Missing barrel measurements')
    mesh,lods,verts,faces,width,depth=rows[1]
    if (mesh!='EA03_Prop_Container_Barrel_01a_LOD0' or int(lods)!=3
            or int(verts)<200 or int(faces)<150 or not .85<float(width)<.90
            or not .75<float(depth)<.80):
        raise ValueError('Check the barrel LOD and axes')
    return dict(zip(rows[0],rows[1]))


def close(actual,expected):
    if (len(actual)!=len(expected) or any(type(x) not in (int,float)
            or not math.isfinite(x) or abs(x-y)>.02 for x,y in zip(actual,expected))):
        raise ValueError(('Projection mismatch',actual,expected))


def check_trace(n,s,r):
    if r['serial']!=n or any(s[k]!=r[k] for k in ('id','view','tick')):
        raise ValueError('Pilot and readback clocks differ')
    area=r['areas']
    if (len(area)!=96 or sum(area)!=1080**2 or any(type(v) is not int or v<0 for v in area)
            or area[1]<950):
        raise ValueError('Missing visible barrel or invalid class coverage')
    if s['small']:
        compact=s['view']==17
        homes=[v for k in range(6 if compact else 9) for v in score.seat(s,k)]
        close(r['sockets'],homes+[0]*(18-len(homes)))
        if min(area[2:5])<2500 or r['seated']!=score.small_counts(s):
            raise ValueError('Wrong socket count or gate visibility')
        for k in range(8):
            state,xy=score.marble(s,k)
            close(r['positions'][2*k:2*k+2],xy)
            if r['states'][k]!=state:
                raise ValueError(('Wrong marble route',k))
            exposed=area[20+k]
            if state in (score.HIDDEN,score.INSIDE):
                if exposed:
                    raise ValueError(('Unexpected extra marble',k))
            elif not (3950 if compact else 5650)<=exposed<=(4900 if compact else 6800):
                raise ValueError(('Partial or missing marble',k,exposed))
            else:
                centre=r['centres'][2*k:2*k+2]
                if len(centre)!=2 or not math.dist(centre,xy)<.7:
                    raise ValueError(('Visible marble off its path',k,centre,xy))
    elif any(area[20:28]) or any(r['seated']):
        raise ValueError('Unexpected marbles in the large table')
    expected=score.tally(s['used'],s['corrected'])
    if r['dealt']!=expected or r['observed']!=expected:
        raise ValueError('Read all 10,000 visible heights and compare with the ordered count')
    if not s['large']:
        return
    bands=([9900,100,0,0,0] if s['id']==34 else [10000,0,0,0,0]) if s['view']==8 else [2000]*5
    if r['bands']!=bands:
        raise ValueError('Check highlighted row and colour groups')
    if r['destinations']!=[9999,-1 if s['corrected'] else 0,-1 if s['corrected'] else 2767]:
        raise ValueError('Check the inclusive return boundary')
    if s['view']==12:
        if r['edge']!=expected['boundary'][3:5]:
            raise ValueError('Inspect the two sides of the 2,767 / 2,768 seam')
    elif s['view']==16 and s['id'] in (60,61):
        close(r['routes'],[v for k in score.TICKETS for v in score.number_path(k,s['branch'])])
        if min(area[30:33])<2000:
            raise ValueError('Check all three boundary tokens')
    elif s['view'] in (9,11,13,14,16):
        strata=[max(0,min(2000,n-2000*k)) for n in expected['groups'] for k in range(4)]
        if r['strata']!=strata:
            raise ValueError('Side shelves do not match the top view')


def pixels(s,r,raw,panel):
    """Check the visible glass and the dark digit on the actual phone-size proof."""
    phone=panel.resize((375,375),Image.Resampling.LANCZOS)
    if ImageStat.Stat(phone.convert('L')).stddev[0]<12:
        raise ValueError('Insufficient overall contrast')
    seen=[]
    if s['small']:
        radius=38 if s['view']==17 else 45
        for k,state in enumerate(r['states']):
            if state in (score.HIDDEN,score.INSIDE):
                continue
            x,y=r['centres'][2*k:2*k+2]
            rgb=raw.getpixel((round(x-.74*radius),round(y)))
            colour=s['colours'][k]
            expected=[colour>>16,colour>>8&255,colour&255]
            if max(rgb)<80 or any(abs(c/max(rgb)-v/max(expected))>.13 for c,v in zip(rgb,expected)):
                raise ValueError(('Wrong glass colour',k,rgb))
            if s['id']>=10:
                u,w=round(x*375/1080),round(y*375/1080)
                span=round(.47*radius*375/1080)
                inset=phone.crop((u-span,w-span,u+span,w+span)).convert('L')
                lo,hi=inset.getextrema()
                if hi-lo<112 or lo>105 or hi<190:
                    raise ValueError(('Unreadable number at 375 px',k,lo,hi))
            seen.append([k,*rgb])
    if s['view']==12 and s['id']>=45:
        # Green channel of two adjacent faces within the same reward group.
        values=[raw.getpixel((48+6*(k%100),200+6*(k//100)))[1] for k in (2767,2768)]
        if values[0]-values[1]<35:
            raise ValueError('Fourth layer indistinct at the boundary')
    return seen


def verify():
    key,cfg,_,_=prepare()
    folder=W/('marble121-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    assert len(list(folder.glob('*.png')))==cfg['count']
    signatures={k:sha(folder/k) for k in ('geometry.csv','trace.jsonl')}
    prop=geometry((folder/'geometry.csv').read_text('utf-8-sig'))
    with (folder/'trace.jsonl').open(encoding='utf-8-sig') as f:
        trace=[json.loads(line) for line in f]
    rows=list(score.pilot())
    assert len(trace)==len(rows)==cfg['count']
    checks,hashes,flags,sheets=[],{},[],{}
    items,selected=[],[]
    def save(name,group):
        dest=root/(folder.name+'-'+name+'.png')
        buf=BytesIO()
        guide.sheet(group).save(buf,format='PNG')
        write_once(dest,buf.getvalue())
        sheets[dest.name]=sha(dest)
    for serial,(s,r) in enumerate(zip(rows,trace,strict=True)):
        path=folder/f'{serial:05}.png'
        hashes[path.name]=sha(path)
        with Image.open(path) as pic:
            assert pic.size==(1080,1080) and pic.format=='PNG'
            raw=pic.convert('RGB')
        item=dict(frame=serial,id=s['id'],view=s['view'],tick=s['tick'])
        panel=raw
        try:
            check_trace(serial,s,r)
            panel=guide.annotate(raw,s,r)
            item.update(visible=pixels(s,r,raw,panel),labels=list(guide.explanation(s,r)),
                        centres=r['centres'],states=r['states'],edge=r['edge'],
                        seats=r['seated'],measured=r['observed'])
        except ValueError as exc:
            flags.append([serial,str(exc)])
        checks.append(item)
        sample=(serial,s,panel)
        if (s['id'],s['tick']) in score.KEYS:
            selected.append(sample)
        items.append(sample)
        if len(items)==12 or serial+1==len(rows):
            save(f'sheet-{serial//12:02}',items)
            items=[]
    assert len(selected)==len(score.KEYS)
    for k in range(0,len(selected),12):
        save(f'guide-{k//12:02}',selected[k:k+12])
    assert prepare()[1]==cfg and all(sha(folder/k)==v for k,v in signatures.items())
    report=dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,native=signatures,
                sourceGeometry=prop,checks=checks,flags=flags,sheets=sheets,phoneWidth=375,
                guideFrames=[row[0] for row in selected],sampledOnly=True,visualReview=False,
                humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest=root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Check visible counts, return paths and 375px sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_=prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/('marble121-'+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('marble121-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
