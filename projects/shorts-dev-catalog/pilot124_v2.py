"""124. Preserve the first failed rail attempt and its checks. Only correct target Y.

check validates the fixed CPU inputs and the original failure without staging.
pilot captures via the original worker and reserve. verify reads only a complete run.
"""
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

from decisions import unity
import guide124 as guide
import pilot124 as base
from pilot124 import check_trace, digest, editor, geometry, pixels, record, root, write_once
import score124 as score
from series import D, P, R, W, guard, read, reserve, sha

PREVIOUS='855c4fcd12491466'
FAILED=W/('rail124-'+PREVIOUS)
LAUNCH='79242be56834dc577803847faf6870568bdd539b7c250c21aa153278d0f65cee'
ATTEMPT='fc63b0edc1d974bb442afb6ffb3ea9104e4e476e2750188bc00138649e4be045'
LOG='7014551092f60ddfbe4abf3bd7a1c8652793d35395328374ab57d7e3f9d13505'
FILES={'geometry.csv':'9d63da33e2f89ddb59936061517e31c0b82ed39d96e3d1b5d9d0204d08a15f6a',
       'trace.jsonl':'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}
PREFIX='rail124-v2-'
staged=('Rail124_v2.shader','Rail124_v2.cs')
COPPER=(211,150,83)
INK=(10,27,43)
OVERHEAD=1080*(730-403)


def check_previous(cfg):
    launch=root/'local-pilot-launch.json'
    attempt=root/(FAILED.name+'-attempt.json')
    assert sha(launch)==LAUNCH and read(launch)['job']==dict(n=124,kind='pilot',key=FAILED.name,count=263)
    assert sha(attempt)==ATTEMPT and read(attempt)==cfg
    assert sha(FAILED.with_suffix('.log'))==LOG
    assert sha(FAILED.with_suffix('.jsonl'))==cfg['score']
    assert sha(FAILED.with_suffix('.txt'))==cfg['settings']
    assert {p.name for p in FAILED.iterdir()}==set(FILES)
    assert all(sha(FAILED/name)==sig for name,sig in FILES.items())
    assert not (root/(FAILED.name+'-check.json')).exists()
    geometry((FAILED/'geometry.csv').read_text('utf-8-sig'))
    # First launch stopped before writing any PNG or trace. Do not infer
    # pixel values from its log. The V2 calibration measures them directly.
    assert all(sha(editor/file)==expected for file,expected in cfg['unity'].items())


def prepare():
    prior,cfg,settings,data=base.prepare()
    assert prior==PREVIOUS and cfg['count']==263 and not cfg['gameplayIncluded']
    check_previous(cfg)
    sources=dict(cfg['unity'])
    sources.update({name:sha(P/(name+'.txt')) for name in staged})
    cfg=dict(cfg,previous=prior,previousLaunch=LAUNCH,previousAttempt=ATTEMPT,previousLog=LOG,
             previousFiles=FILES.copy(),baseDriver=cfg['driver'],driver=sha(Path(__file__)),
             unity=sources,entry='Yamyam124.Rail124.RunV2')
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
    ticket = g.SingleWorker(W/'rail124-worker.json')
    ticket.acquire()
    try:
        with reserve('rail124-pilot-v2'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or list(root.glob(folder.name+'*')):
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
                   '-executeMethod',cfg['entry'],'-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Rail pilot V2',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,RAIL124_V2_KEY=key),cwd=R,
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


def orientation(text):
    values=[int(v) for v in text.strip().split(',')]
    if values!=[403,729,OVERHEAD,0,40,40,0,41,42,*COPPER,*INK]:
        raise ValueError('Check the rail orientation, disk centres and both panel boundaries')
    return dict(taggedRows=values[:2],pixels=values[2],edges=values[3:7],
                centres=values[7:9],top=values[9:12],bottom=values[12:])


def check_axis(raw,r):
    if (raw.size!=(1080,1080) or raw.mode!='RGB' or raw.getpixel((12,93))!=COPPER
            or raw.getpixel((12,986))!=INK):
        raise ValueError('Upper copper rule or lower clock in the wrong place')
    # Cross-check the complete plan mask against both independent meter counts.
    tags=r['area'][40:48]
    if sum(tags)!=OVERHEAD:
        raise ValueError('Incomplete overhead coverage')
    for index,mask in enumerate((1,2,3,4,6)):
        area=sum(count for bits,count in enumerate(tags) if bits&mask==mask)
        if area!=sum(m['counts'][index] for m in r['meters']):
            raise ValueError(('Overhead mask and meters disagree',index))


def explanation(s,r):
    # The pinned 124 typeface lacks U+2248 and U+2212.
    a,b=guide.explanation(s,r)
    return a,b.replace('\u2248','약').replace('\u2212','-')


def annotate(raw,s,r):
    panel=guide.annotate(raw,s,r)
    _,second=explanation(s,r)
    if second!=guide.explanation(s,r)[1]:
        box=(0,987,1080,1080)
        panel.paste(raw.crop(box),box)
        guide.label(ImageDraw.Draw(panel),540,1024,second,guide.MINT,46,1028)
    return panel


def verify():
    key,cfg,_,_=prepare()
    folder=W/(PREFIX+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    assert len(list(folder.glob('*.png')))==cfg['count']
    signatures={k:sha(folder/k) for k in ('geometry.csv','trace.jsonl','axis.csv')}
    assert signatures['geometry.csv']==FILES['geometry.csv']
    axis=orientation((folder/'axis.csv').read_text('utf-8-sig'))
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
            check_axis(raw,r)
            panel=annotate(raw,s,r)
            item.update(visible=pixels(s,r,raw,panel),labels=list(explanation(s,r)),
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
    report=dict(attempt=sha(root/(folder.name+'-attempt.json')),axis=axis,inputs=cfg,capture=folder.as_posix(),frames=hashes,native=signatures,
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
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/(PREFIX+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('rail124-verify-v2'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
