"""Guarded 124 planar rail pilot. The check command only reads the CPU inputs."""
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
import score124 as score
import guide124 as guide


root=Q/'124'
editor=R/unity/'Assets/Editor'
plan=P/'drafts/124-pilot.json'
staged=('Sensor124.cs','Bench124.cs','Rail124.cs','Rail124.shader')
PLAN='a66def16721669940d87c68ca2a3f495d2c4a7098c9566cb7780bd4781dda2da'
LEAD='a9062bf52ad6ec9366bb1488c157aa50d68adf87d93f82b7531cfad8b301af72'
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
    assert spec['n']==study['n']==124 and study['code']=='B78' and study['localReviewOnly']
    assert study['id']==spec['clip']=='8_5rN5jNrFw'
    assert sha(P/'queue.json')==study['queueCheck']['queue']
    assert 124 in read(O/'status.json')['remaining'] and 124 not in excluded()
    assert not any(p.exists() for p in (
        P/'delivery/124.json',O/'124/captioned.mp4',P.parent/'shorts-dev-claude/records/124.json',
        D.parents[1]/'shorts-dev-claude/v1/output/124/captioned.mp4'))
    pinned=study['hashes']
    assert sha(P/'sweep124.py')==pinned['model'] and sha(P/'test_sweep124.py')==pinned['tests']
    assert study['testDesign']==score.model.report()
    reference=study['referenceStudy']
    survey=root/'reference-survey.json'
    assert sha(survey)==reference['survey'] and read(survey)['B78']==reference['sources']
    for key,file in [('source',refs/source('B78')['local']),('sheet',root/'ref-B78-64.jpg'),
                     ('audio',Q/'reference/chunks/B78-scene.wav'),('transcript',Q/'reference/asr/B78.json')]:
        assert sha(file)==reference['sources'][key], file
    # Candidate identity only. The pilot neither reads nor decodes gameplay.
    evidence=D/'game'/study['id']/'evidence.json'
    assert sha(evidence)==pinned['media'] and read(evidence)['sha256']==pinned['file']
    env=inventory()
    demos=check(124,spec,env)
    assert env['Unity']['version']=='6000.6.0f1' and env['Unity']['installed']
    assert len(demos)==17 and all(d['inputsFound'] and d['engine']=='Unity' for d in demos)
    assert {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}==score.VIEWS
    prop,=spec['assetSelection']['active']
    assert spec['assetSelection']['inputs']==[prop,prop+'.meta'] and all(prop in d['assets'] for d in demos)
    assert Path(prop).name=='EA03_Prop_Blacksmith_Anvil_01a.fbx'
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
             font=sha(guide.FONT),timeline=sha(P/'score124.py'),guide=sha(P/'guide124.py'),
             engine=env['Unity'],unity={k:sha(P/(k+'.txt')) for k in staged},
             settings=digest(settings),score=digest(data),count=len(rows),source='B78',gameplayIncluded=False)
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
    folder = W/('rail124-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'rail124-worker.json')
    ticket.acquire()
    try:
        with reserve('rail124-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior rail capture '+folder.name)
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
                   '-executeMethod','Yamyam124.Rail124.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Rail pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,RAIL124_KEY=key),cwd=R,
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
        raise ValueError('Missing anvil measurements')
    mesh,lods,verts,faces,width,depth=rows[1]
    if (mesh!='EA03_Prop_Blacksmith_Anvil_01a_LOD0' or int(lods)!=3
            or int(verts)<240 or int(faces)<150 or not .76<float(width)<.81
            or not 1.28<float(depth)<1.34):
        raise ValueError('Check the anvil LOD and axes')
    return dict(zip(rows[0],rows[1]))


def close(actual,expected,tolerance=.02):
    if (len(actual)!=len(expected) or any(type(x) not in (int,float)
            or not math.isfinite(x) or abs(x-y)>tolerance for x,y in zip(actual,expected))):
        raise ValueError(('Measurement mismatch',actual,expected))


def intersection(d):
    """Analytic area of the lens in square cm, independent of pixel sampling."""
    r,R=2.,3.
    if d>=r+R:
        return 0.
    if d<=R-r:
        return math.pi*r*r
    a=math.acos((d*d+r*r-R*R)/(2*d*r))
    b=math.acos((d*d+R*R-r*r)/(2*d*R))
    return r*r*(a-math.sin(a)*math.cos(a))+R*R*(b-math.sin(b)*math.cos(b))


def expected_track(s,j):
    t=s['timeMilli']/1000
    if s['view']==16:
        a,b=(0,t) if j==0 else (12,min(18,t))
        return [score.model.position(a)[0],score.model.position(b)[0],3,1]
    if s['view'] in (13,14,15) or s['id']>=59:
        return [-8,score.model.position(t,16)[0],0 if s['view']==13 else 3,1]
    return [0]*4


def columns(s):
    if s['view']!=15:
        return [0]*30
    return [int(bool(r[k])) for k in ('sampledTicks','thin','contact') for r in score.model.trials()]


def swept_areas(trace,target,k):
    """Expected capsule area and intersection with the pad, in square pixels."""
    a,b,r,on=trace
    if not on:
        return [0.,0.]
    if not r:
        # Only the visible stroke is three pixels wide. Its sensor radius is zero.
        return [3*(b-a)*k+math.pi*1.5**2,0.]
    # Horizontal sections of the two footprints overlap only for 1 <= y <= 3.
    area=0.
    for row in range(256):
        y=1+(row+.5)/128
        w=math.sqrt(r*r-y*y)
        q=math.sqrt(4-(y-3)**2)
        area+=max(0.,min(b+w,target+q)-max(a-w,target-q))/128
    return [(math.pi*r*r+2*r*(b-a))*k*k,area*k*k]


def check_trace(n,s,r):
    if r['serial']!=n or any(s[k]!=r[k] for k in ('id','view','tick','trial')):
        raise ValueError('Pilot and measurement clocks differ')
    area=r['area']
    if (len(area)!=48 or sum(area)!=1080**2 or any(type(v) is not int or v<0 for v in area)
            or area[1]<1500 or area[2]<500 or min(area[3:5])<55):
        raise ValueError('Missing anvil, track or optical face')
    want=score.expected(s)
    a=r['result']
    for key in ('contact','visible','thin','metrics'):
        close(a[key],want[key],.00002)
    for key in ('lamps','passCount','masks'):
        if a[key]!=want[key]:
            raise ValueError(('Wrong switch or contact',key,a[key],want[key]))
    if r['lamps']!=[10+2*k+int(on) for k,on in enumerate(want['lamps'])]:
        raise ValueError('Physical lamps did not follow their independent inputs')
    if r['columns']!=columns(s):
        raise ValueError('The ten-pass fixture differs from sweep124')
    x,_,tx,_,d,_=want['metrics']
    close(r['angles'],want['angles'])
    close(r['oblique'],[*score.oblique(x,0,0),*score.oblique(tx,3,-.06)])
    pair=s['view']==16
    if len(r['meters'])!=1+int(pair):
        raise ValueError('Missing the gated comparison')
    for j,meter in enumerate(r['meters']):
        k=score.lens(s,j)[2]
        predicted=[*score.project(s,j,x,0),3*k,*score.project(s,j,tx,3),2*k]
        close(meter['predicted'],predicted)
        close(meter['observed'],predicted,.42)
        trace=expected_track(s,j)
        close(meter['trace'],trace)
        when=want['visible'] if pair and j==0 else want['contact']
        if meter['pass']!=(0<=when[0]<=s['timeMilli']/1000):
            raise ValueError('Whole or clipped interval reported the wrong pass')
        counts=meter['counts']
        if len(counts)!=5 or any(type(q) is not int or q<0 for q in counts):
            raise ValueError('Malformed mask counts')
        close(counts[:3],[9*math.pi*k*k,4*math.pi*k*k,intersection(d)*k*k],max(48,3*k))
        path,lens=swept_areas(trace,tx,k)
        # A horizontal boundary through pixel centres can affect a whole row.
        close(counts[3:4],[path],3*k+1.1*k*(trace[1]-trace[0]))
        close(counts[4:],[lens],max(76,3*k))
        if (counts[3]>0)!=bool(trace[3]) or counts[4]>min(counts[1],counts[3]):
            raise ValueError('Rendered path visibility mismatch')
        if ((s['view']==13 and counts[4]) or (s['view']==16 and j==1 and counts[4])
                or (s['id'] in (48,60) and counts[4]<200)):
            raise ValueError('Check the swept footprint and the target intersection')


def pixels(s,r,raw,panel):
    """Actual phone-size lamps are checked independently from the Unity trace."""
    phone=panel.resize((375,375),Image.Resampling.LANCZOS)
    if ImageStat.Stat(phone.convert('L')).stddev[0]<12:
        raise ValueError('Insufficient contrast')
    levels=[]
    for k,on in enumerate(r['result']['lamps']):
        x,y=int(score.LAMP_X*375/1080),int(score.LAMP_Y[k]*375/1080)
        rgb=ImageStat.Stat(phone.crop((x-1,y-1,x+2,y+2))).mean
        channel=(0,1,0)[k]
        if (rgb[channel]>165)!=on or (on and max(rgb)-min(rgb)<50):
            raise ValueError(('Phone lamp contrast',k,on,rgb))
        levels.append([round(q) for q in rgb])
    if s['view']==15 and s['id']>50:
        for k,hit in enumerate(r['columns']):
            x,y=int((257+80*(k%10))*375/1080),int((784+51*(k//10))*375/1080)
            green=phone.getpixel((x,y))[1]
            if (green>140)!=bool(hit):
                raise ValueError(('Phone trial marker',k))
    return levels


def verify():
    key,cfg,_,_=prepare()
    folder=W/('rail124-'+key)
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
                        measurements=r['result'],meters=r['meters'],samples=r['columns'])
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
        raise ValueError('Check sensor signals, camera measurements and 375px sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_=prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/('rail124-'+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('rail124-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
