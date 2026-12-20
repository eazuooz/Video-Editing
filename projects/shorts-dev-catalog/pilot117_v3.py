"""117 V3. Reuse the original exposure integrator with viewport-local geometry Y fixed."""
import json
import os
from io import BytesIO
from math import isfinite
from pathlib import Path
import subprocess
import sys

from PIL import Image,ImageStat

from decisions import unity
import guide117 as guide
import pilot117 as original
import pilot117_v2 as previous
from pilot117 import digest,editor,record,root,write_once
import score117 as score
from series import D,P,R,W,guard,read,reserve,sha
import shutter117

PREFIX='exposure117-v3-'
PREVIOUS='37a8b0f381bdf40c'
V2='3f8818fa0f054f81579732bfad280771bd48cbfdff3f0814ec1fc1a9777a478e'
ORIGINALS={
    '00000.png':'79f6cedb0440b96deefd83ed10e2659d13dc86eb8b2dcec040774eed16e291a8',
    '00073.png':'fbeb9a4239116fadb351292d69b4f424d8b56eaa4a9972610926c493a2a884bf',
}
staged=('Exposure117_v3.shader','Exposure117_v3.cs')


def prepare():
    assert sha(P/'pilot117_v2.py')==V2
    old,trace=previous.prepare()
    prior,cfg,settings,data=original.prepare()
    assert prior==PREVIOUS and old==cfg and len(trace)==244
    assert all(sha(previous.FOLDER/n)==value for n,value in ORIGINALS.items())
    sources=dict(cfg['unity'])
    sources.update({name:sha(P/(name+'.txt')) for name in staged})
    cfg=dict(cfg,previous=prior,previousAttempt=previous.ATTEMPT_SHA,
             previousTrace=previous.LOGS['trace.jsonl'],previousFrames=ORIGINALS,
             baseDriver=cfg['driver'],previousVerifier=V2,
             driver=sha(Path(__file__)),unity=sources,entry='Yamyam117.Exposure117.RunV3')
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    assert key!=PREVIOUS
    return key,cfg,settings,data


def capture():
    key,cfg,settings,data = prepare()
    folder = W/(PREFIX+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'exposure117-worker.json')
    ticket.acquire()
    try:
        with reserve('exposure117-pilot-v3'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior exposure capture '+folder.name)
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
                   '-executeMethod',cfg['entry'],'-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Exposure V3 pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,EXPOSURE117_V3_KEY=key),cwd=R,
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


# (height, x, top-origin y, sRGB, coverage). Includes both sides of the
# viewport cut, the stationary toy, 8x detail, and the last covered / first
# clear sensor pixel on the moving star and the stationary background post.
PROBES=(
    (1080,270,110,0xffdc31,1),(1080,810,110,0xffdc31,1),
    (1080,540,207,0xffda6a,0),(1080,516,492,0x95533c,0),
    (1080,12,539,0x142d41,0),(1080,12,540,0x102236,0),
    (1080,270,810,0xffdc31,1),(1080,238,810,0xffdc31,1),(1080,237,810,0x102536,0),
    (1080,270,954,0xdaf5ec,0),(1080,810,954,0xdaf5ec,0),
    (540,540,310,0xffd743,1),(540,540,286,0xffd743,1),
    (540,558,310,0xffd743,1),(540,559,310,0x132847,0),(540,427,388,0xe4b27d,0),
    (540,604,99,0xffbb63,1),(540,611,99,0xffbb63,1),(540,612,99,0x123249,0),
    (540,604,173,0xaddbda,0))


def channels(color):
    return [(color>>k)&255 for k in (16,8,0)]


def linear(n):
    v=n/255
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4


def check_axis(samples):
    for p,(h,x,y,rgb,alpha) in zip(samples,PROBES,strict=True):
        if tuple(p[k] for k in ('h','x','y'))!=(h,x,y):
            raise ValueError(('Sensor coordinates',h,x,y))
        if not abs(p['linear']['a']-alpha)<=.001:
            raise ValueError(('Coverage',h,x,y))
        for c,k,n in zip('rgb',('red','green','blue'),channels(rgb)):
            if not abs(p['linear'][c]-linear(n))<=.012 or not abs(p[k]-n)<=6:
                raise ValueError(('Sensor color',h,x,y,k))
    return samples


def sensor_luma(rgb,x,y,scale,values,width):
    """Compare linear readback with actual displayed pixels in each lane."""
    delta=[]
    for j,value in enumerate(values):
        dx=(j-len(values)//2)*scale
        if -width//2<=dx<width//2:
            color=rgb.getpixel((x+dx,y))
            luma=sum(w*linear(n) for w,n in zip((.2126,.7152,.0722),color,strict=True))
            if not isfinite(value):
                raise ValueError('Invalid luma')
            delta.append(abs(luma-value))
    return max(delta)


def image_checks(rgb,row,readings,i):
    flags=[]
    peaks=[]
    if row['road']:
        triple=row['view']==16
        main=(0 if row['id']==66 else 1 if row['id']==67 else 2) if triple else 0
        w,h,k=(360,270,3) if triple else (540,540,5)
        for j,t in enumerate(readings):
            for a,(name,y) in enumerate((('spot',310),('post',99))):
                x=round(t['star' if a==0 else 'post'])
                left=(j if triple else a)*w
                top=540+(a*h if triple else 0)
                peaks.append(sensor_luma(rgb,left+w//2,top+h//2,k,t[name+'Luma'],w))
                if j==main:
                    # Top half is this exact lane. Rebuild its two nearest-
                    # neighbor crops independently in top-left coordinates.
                    u,v=w//k//2,h//k//2
                    reference=rgb.crop((x-u,y-v,x+u,y+v)).resize((w,h),Image.Resampling.NEAREST)
                    if reference.tobytes()!=rgb.crop((left,top,left+w,top+h)).tobytes():
                        flags.append([i,j,'Sensor crop mismatch',name])
        star=round(readings[main]['star'])
        for dx in (-113,113):
            r,g,b=rgb.getpixel((star+dx,388))
            if not (r>150 and g>100 and r>b+30):
                flags.append([i,'Wheel center',star+dx,r,g,b])
    else:
        for x,y,color in ((540,207,0xffda6a),(516,492,0x95533c)):
            if any(abs(a-b)>6 for a,b in zip(rgb.getpixel((x,y)),channels(color))):
                flags.append([i,'Toy or handle orientation',x,y])
        for j,t in enumerate(readings):
            peaks.append(sensor_luma(rgb,270+540*j,810,1,t['spotLuma'],540))
    if max(peaks)>.015:
        flags.append([i,'Linear/display mismatch',max(peaks)])
    return [round(v,6) for v in peaks],flags


def verify():
    key,cfg,_,_ = prepare()
    folder = W/(PREFIX+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    assert sha(folder/'toy.txt')==previous.LOGS['toy.txt']
    assert len(list(folder.glob('*.png')))==cfg['count']
    axis=check_axis(original.lines(folder/'axis.jsonl'))
    trace=original.lines(folder/'trace.jsonl')
    rows=list(score.pilot())
    checks,flags,offsets=previous.inspect_trace(rows,trace)
    hashes,sheets = {},{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    def save(name,sheet):
        dest = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        sheet.save(buf,format='PNG')
        original.write_once(dest,buf.getvalue())
        sheets[dest.name] = sha(dest)
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        readings = offsets[i]
        probe = checks[i]
        with Image.open(path) as image:
            assert image.size==(1080,1080) and image.format=='PNG'
            rgb = image.convert('RGB')
        delta,issues=image_checks(rgb,row,readings,i)
        flags.extend(issues)
        probe['displayMaxDelta']=delta
        if row['view']==15:
            if rgb.crop((0,540,540,1080)).tobytes()!=rgb.crop((540,540,1080,1080)).tobytes():
                flags.append([i,'1/120 s sensor crops differ'])
        contrast = []
        for j in (0,1):
            view = rgb.crop((0,j*540,1080,j*540+540))
            contrast.append(round(ImageStat.Stat(view.convert('L')).stddev[0],3))
            if contrast[-1]<6:
                flags.append([i,j,'Low contrast',contrast[-1]])
        probe.update(contrast=contrast,captions={lang:guide.titles(row,lang) for lang in ('ko','en')})
        if i%12==0:
            thumbnails = []
        thumbnails.append(guide.panel(rgb,row,readings))
        if i%12==11 or i+1==len(rows):
            save(f'sheet-{i//12:02}',guide.contact_sheet(thumbnails))
    for cue in (23,35,66):
        a,b,c = [hashes[f"{ids[cue,t]:05}.png"] for t in (0,1,2)]
        if a!=b or b==c:
            flags.append([cue,'Invalid 30-to-60 cadence'])
    blurred,sharp = [checks[ids[i,30]]['lanes'][0]['spotEdge'] for i in (40,46)]
    if sharp<=blurred*3:
        flags.append(['Star edge recovery too small',blurred,sharp])
    for lang in ('ko','en'):
        thumbs = []
        for pose in score.KEYS:
            i = ids[pose]
            with Image.open(folder/f'{i:05}.png') as image:
                thumbs.append(guide.panel(image.convert('RGB'),rows[i],offsets[i],lang))
        save('guide-'+lang,guide.contact_sheet(thumbs))
    report = dict(verifier=sha(Path(__file__)),attempt=sha(root/(folder.name+'-attempt.json')),axis=axis,axisHash=sha(folder/'axis.jsonl'),
                  inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'toy.txt'),model=shutter117.report(),
                  starEdge=dict(uniform=blurred,following=sharp),checks=checks,flags=flags,
                  sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in score.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    original.record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect linear exposures, star edge and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('exposure117-verify-v3'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
