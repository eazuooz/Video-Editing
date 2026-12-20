"""Shared capture and evidence checks for square Unity scenes with 375 px review sheets."""
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageStat
from decisions import unity
from series import D,P,Q,R,W,guard,read,reserve,sha

editor=R/unity/'Assets/Editor'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_once(path,data):
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    if path.read_bytes()!=data:
        raise ValueError('Preserve the previous file '+str(path))


def record(path,value):
    path.parent.mkdir(exist_ok=True,parents=True)
    write_once(path,(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())


def capture(n,prefix,prepare):
    root=Q/str(n)
    key,cfg,settings,data = prepare()
    if not __debug__ or not prefix.isalnum() or not prefix.endswith(str(n)):
        raise ValueError('Invalid pilot prefix or disabled checks')
    if any(Path(name).name!=name or not name.endswith(('.shader','.cs')) for name in cfg['unity']):
        raise ValueError('Only stage named editor files')
    folder = W/(prefix+'-'+key)
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return
    g = guard()
    ticket = g.SingleWorker(W/(prefix+'-worker.json'))
    ticket.acquire()
    try:
        with reserve(prefix+'-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect prior capture '+folder.name)
            assert prepare()[1]==cfg
            cache = json.loads(subprocess.check_output(
                ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in cfg['unity']:
                path = editor/name
                if path.exists() and sha(path)!=cfg['unity'][name]:
                    raise FileExistsError('Different staged script '+str(path))
            for name in cfg['unity']:
                source = (P/(name+'.txt')).read_bytes()
                assert digest(source)==cfg['unity'][name]
                write_once(editor/name,source)
            write_once(folder.with_suffix('.txt'),settings)
            write_once(folder.with_suffix('.jsonl'),data)
            record(attempt,cfg)
            log = folder.with_suffix('.log')
            cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),
                   '-executeMethod',f'Yamyam{n}.Pilot{n}.Run','-giCustomCacheLocation',cache,
                   '-logFile',str(log)]
            print(prefix+' pilot',cfg['count'],folder,flush=True)
            proc = subprocess.Popen(cmd,env={**os.environ,prefix.upper()+'_KEY':key},cwd=R,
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


def lines(path):
    return [json.loads(t) for t in path.read_text('utf-8-sig').splitlines()]


def verify(n,prefix,prepare,score,guide,checks_module,report_model):
    root=Q/str(n)
    key,cfg,_,_ = prepare()
    folder = W/(prefix+'-'+key)
    assert read(root/(folder.name+'-attempt.json'))==cfg
    assert all(sha(editor/name)==value for name,value in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder.with_suffix('.txt'))==cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {cfg['count']}"
    trace = lines(folder/'trace.jsonl')
    rows = score.poses()
    assert len(trace)==len(rows)
    assert len(list(folder.glob('*.png')))==cfg['count']
    geometry = (folder/'geometry.txt').read_text('utf-8-sig').splitlines()
    paths = folder.with_suffix('.txt').read_text('utf-8-sig').splitlines()
    for entry,expected in zip(geometry,paths,strict=True):
        prop,name,points,triangles,bounds = entry.split(' | ')
        assert prop==expected and name and int(points)>=3 and int(triangles)>0 and bounds
    checks,hashes,flags,sheets = [],{},[],{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    def save(name,sheet):
        dest = root/(folder.name+'-'+name+'.png')
        buf = BytesIO()
        sheet.save(buf,format='PNG')
        write_once(dest,buf.getvalue())
        sheets[dest.name] = sha(dest)
    for i,row in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        probe,issues = checks_module.assess(row,i,trace[i],report_model)
        flags.extend(issues)
        with Image.open(path) as image:
            assert image.size==(1080,1080) and image.format=='PNG'
            rgb = image.convert('RGB')
        contrast = round(ImageStat.Stat(rgb.crop((28,150,1052,930)).convert('L')).stddev[0],3)
        if contrast<5:
            flags.append([i,'Low contrast',contrast])
        probe.update(contrast=contrast,captions={lang:guide.titles(row,lang) for lang in ('ko','en')})
        checks.append(probe)
        if i%12==0:
            thumbnails = []
        thumbnails.append(guide.panel(rgb,row))
        if i%12==11 or i+1==len(rows):
            save(f'sheet-{i//12:02}',guide.contact_sheet(thumbnails))
    comparisons = checks_module.comparisons(ids,trace,hashes,flags)
    for lang in ('ko','en'):
        thumbs = []
        for pose in score.KEYS:
            i = ids[pose]
            with Image.open(folder/f'{i:05}.png') as image:
                thumbs.append(guide.panel(image.convert('RGB'),rows[i],lang))
        save('guide-'+lang,guide.contact_sheet(thumbs))
    report = dict(inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'geometry.txt'),model=report_model,
                  checks=checks,comparisons=comparisons,flags=flags,
                  sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in score.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect coverage, timing and phone sheets')
    return dest,report


def main(n,prefix,prepare,score,guide,checks_module,model):
    if sys.argv[1:]==['check']:
        key,cfg,_,_ = prepare()
        print('CPU only',key,cfg['count'],cfg['engine']['version'])
        return
    if sys.argv[1:] not in (['pilot'],['verify']):
        raise SystemExit('Choose check, pilot or verify')
    if sys.argv[1:]==['pilot']:
        capture(n,prefix,prepare)
    with reserve(prefix+'-verify'):
        verify(n,prefix,prepare,score,guide,checks_module,model.report())
