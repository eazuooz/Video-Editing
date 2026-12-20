"""Episode 121 pilot revision. Preserve V1 and its measurements, correct texture Y."""
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0,str(HERE.parent))

from decisions import unity
import guide121 as guide
import pilot121 as original
from pilot121 import check_trace, digest, editor, geometry, pixels, record, root, write_once
import score121 as score
from series import D, P, R, W, guard, read, reserve, sha


PREVIOUS='3f9d4d7dfe40b720'
FAILED=W/('marble121-'+PREVIOUS)
ATTEMPT='2be90988536d65bcfbdbbc4bc3fe48781bf50c3fc7b9ffd655833066b86cf0bb'
LOG='9b61901f5858651806fc66f1476a67055979a49d25a788f4fcbcf610c9867ff5'
PNG='57db022ff4ca9d882bfab6d9046bf54adff3fd15b9c9425b818d52d3cedfb851'
FILES={'geometry.csv':'c7c4c4d9a10b5330e8afa91533dba8449237a693209d112285480f1f584b2eb2',
       'trace.jsonl':'fb1209644ef4dcd95f921d625346f64b61616b3c0aff2425966a5d4ae86452e0',
       '00000.png':PNG,'00001.png':PNG}
PREFIX='marble121-v2-'
EXTRA=('Marble121_v2.cs','Marble121_v2.shader')
BRASS=(237,188,101)
RAILS=(95,879)


def stage_file(name):
    if name in EXTRA:
        return HERE/(name+'.txt')
    if name in original.staged:
        return P/(name+'.txt')
    raise ValueError('Unexpected marble source')


def check_axis(raw):
    """Look at both native brass rails away from the scene, before guides."""
    if raw.size!=(1080,1080) or raw.mode!='RGB':
        raise ValueError('Unexpected board image')
    for y in RAILS:
        if raw.getpixel((12,y))!=BRASS or raw.getpixel((12,1079-y))==BRASS:
            raise ValueError(('Wrong rail orientation at x=12',y))


def check_previous(cfg):
    attempt=root/(FAILED.name+'-attempt.json')
    assert sha(attempt)==ATTEMPT and read(attempt)==cfg
    assert sha(FAILED.with_suffix('.log'))==LOG
    assert sha(FAILED.with_suffix('.jsonl'))==cfg['score']
    assert sha(FAILED.with_suffix('.txt'))==cfg['settings']
    assert not (FAILED/'done.txt').exists() and len(list(FAILED.glob('*.png')))==2
    assert all(sha(FAILED/name)==expected for name,expected in FILES.items())
    # The saved native frames predate all guide labels. Compare asymmetric
    # coordinates to distinguish a flipped board from an occluded sphere.
    with Image.open(FAILED/'00000.png') as im:
        for y in RAILS:
            assert im.getpixel((12,1079-y))==BRASS and im.getpixel((12,y))!=BRASS
    rows=list(score.pilot())
    trace=(FAILED/'trace.jsonl').read_text('utf-8-sig').splitlines()
    assert len(trace)==2 and (rows[2]['id'],rows[2]['tick'])==(6,60)
    for serial,line in enumerate(trace):
        check_trace(serial,rows[serial],json.loads(line))


def prepare():
    prior,cfg,settings,data=original.prepare()
    assert prior==PREVIOUS
    check_previous(cfg)
    sources={**cfg['unity'],**{name:sha(stage_file(name)) for name in EXTRA}}
    cfg=dict(cfg,previous=prior,previousAttempt=ATTEMPT,previousLog=LOG,previousFiles=FILES.copy(),
             baseDriver=cfg['driver'],driver=sha(Path(__file__)),unity=sources,
             entry='Yamyam121.Marble121.RunV2')
    key=digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    assert key!=prior
    return key,cfg,settings,data


def capture():
    key,cfg,settings,data = prepare()
    folder = W/(PREFIX+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/'marble121-worker.json')
    ticket.acquire()
    try:
        with reserve('marble121-pilot-v2'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior marble capture '+folder.name)
            assert prepare()[1]==cfg
            cache = json.loads(subprocess.check_output(
                ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in cfg['unity']:
                path = editor/name
                if path.exists() and sha(path)!=cfg['unity'][name]:
                    raise FileExistsError('Different staged script '+str(path))
            for name in cfg['unity']:
                source = stage_file(name).read_bytes()
                assert digest(source)==cfg['unity'][name]
                write_once(editor/name,source)
            write_once(folder.with_suffix('.txt'),settings)
            write_once(folder.with_suffix('.jsonl'),data)
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod','Yamyam121.Marble121.RunV2','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print('Marble pilot V2',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env=dict(os.environ,MARBLE121_V2_KEY=key),cwd=R,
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


def explanation(s,r):
    # The pinned Malgun Bold lacks U+2212 and U+2248.
    a,b=guide.explanation(s,r)
    return a,b.replace('\u2212','-').replace('\u2248','약')


def annotate(raw,s,r):
    panel=guide.annotate(raw,s,r)
    _,second=explanation(s,r)
    if second!=guide.explanation(s,r)[1]:
        # Restore just the second line from the unlabelled image.
        box=(0,978,1080,1080)
        panel.paste(raw.crop(box),box)
        guide.label(ImageDraw.Draw(panel),540,1018,second,guide.MINT,46,1004)
    return panel


def verify():
    key,cfg,_,_=prepare()
    folder=W/(PREFIX+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    assert len(list(folder.glob('*.png')))==cfg['count']
    signatures={k:sha(folder/k) for k in ('geometry.csv','trace.jsonl')}
    assert signatures['geometry.csv']==FILES['geometry.csv']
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
            check_axis(raw)
            panel=annotate(raw,s,r)
            item.update(visible=pixels(s,r,raw,panel),labels=list(explanation(s,r)),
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
    report=dict(attempt=sha(root/(folder.name+'-attempt.json')),rails=list(RAILS),inputs=cfg,capture=folder.as_posix(),frames=hashes,native=signatures,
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
        print('CPU only',key,cfg['count'],cfg['engine']['version'],W/(PREFIX+key))
    elif sys.argv[1:] in (['pilot'],['verify']):
        if sys.argv[1:]==['pilot']:
            capture()
        with reserve('marble121-verify-v2'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
