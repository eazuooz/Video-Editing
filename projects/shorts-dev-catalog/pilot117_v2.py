"""Check only the 134 already captured exposures. Do not launch the editor."""
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageStat

import checks117
import guide117 as guide
import pilot117 as original
import score117 as score
import shutter117
from series import P, W, read, reserve, sha

KEY = '37a8b0f381bdf40c'
COUNT = 134
FOLDER = W/('exposure117-'+KEY)
PREFIX = FOLDER.name+'-v2'
ATTEMPT = original.root/(FOLDER.name+'-attempt.json')
ATTEMPT_SHA = 'c8124319a36fc04ba2ebd52ce7051b7a12b1d9171a104ce9df3542b88feed03f'
LOGS = {
    'trace.jsonl':'f83767778f11a65e3a00940300113f70c8da880cec6540029b99d25e8c371c2c',
    'toy.txt':'1ba7a9a2e0b32cfcf7010b7fb89e386edb544dacc28b32d0fd8bf632c2e64543',
    'done.txt':'275b62097a3885a566b22c2874e644973cce14e114b24cee0de0a82dd41c2b32',
}


def prepare():
    assert sha(P/'pilot117.py')=='39bb477e13b4230ae0927fcaa7d552e82dbdeb1f726d516366a7cd3e937a23e4'
    key,cfg,_,_ = original.prepare()
    if key!=KEY or cfg['count']!=COUNT or sha(ATTEMPT)!=ATTEMPT_SHA or read(ATTEMPT)!=cfg:
        raise ValueError('Changed exposure attempt')
    assert all(sha(original.editor/name)==value for name,value in cfg['unity'].items())
    assert sha(FOLDER.with_suffix('.jsonl'))==cfg['score']
    assert sha(FOLDER.with_suffix('.txt'))==cfg['settings']
    assert all(sha(FOLDER/path)==digest for path,digest in LOGS.items())
    assert (FOLDER/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {COUNT}"
    assert {f.name for f in FOLDER.glob('*.png') if f.is_file()}=={f'{i:05}.png' for i in range(COUNT)}
    assert len((FOLDER/'toy.txt').read_text('utf-8-sig').splitlines())==2
    return cfg,original.lines(FOLDER/'trace.jsonl')


def inspect_trace(rows,trace):
    assert len(trace)==sum(len(r['lanes']) for r in rows)
    checks,flags,offsets = [],[],[]
    offset = 0
    for i,row in enumerate(rows):
        size = len(row['lanes'])
        readings = trace[offset:offset+size]
        probe,issues = checks117.assess(row,i,readings)
        flags.extend(issues)
        checks.append(probe)
        offsets.append(readings)
        offset += size
    return checks,flags,offsets


def verify():
    cfg,trace = prepare()
    rows = list(score.pilot())
    checks,flags,offsets = inspect_trace(rows,trace)
    folder,root = FOLDER,original.root
    hashes,sheets = {},{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}
    def save(name,sheet):
        dest = root/(PREFIX+'-'+name+'.png')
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
    report = dict(verifier=sha(Path(__file__)),attempt=ATTEMPT_SHA,inputs=cfg,capture=folder.as_posix(),frames=hashes,trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'toy.txt'),model=shutter117.report(),
                  starEdge=dict(uniform=blurred,following=sharp),checks=checks,flags=flags,
                  sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in score.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = root/(PREFIX+'-check.json')
    original.record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect linear exposures, star edge and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        _,trace = prepare()
        checks,flags,_ = inspect_trace(list(score.pilot()),trace)
        print('Trace only', KEY, len(trace), len(checks), len(flags), flags[:3])
    elif sys.argv[1:]==['verify']:
        with reserve('exposure117-verify'):
            verify()
    else:
        raise SystemExit('Choose check or verify')
