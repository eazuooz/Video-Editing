"""Verify the completed 114 capture in place. Only the V2 review files may be written."""
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageStat

import checks114
import guide114 as guide
import pilot114 as original
import score114 as score
from series import W, read, reserve, sha


KEY = '725054557941cc80'
COUNT = 142
CAPTURE = W/('tank114-'+KEY)
PREFIX = CAPTURE.name+'-v2'
ATTEMPT = original.root/(CAPTURE.name+'-attempt.json')
ATTEMPT_SHA = '0c1a584d4d0fbf9bb69d1a120de7bd0d4a027cf74da3f4a1de36e30847ef1d62'
LOGS = {
    'done.txt':'b549dd2680a315a99a170fec8239448168215b159d0a247c590009e3c4fd8210',
    'paths.jsonl':'8751c72502d3a2ccde54491cd1b14cd09454f516dc229985bd36092c72d873e5',
    'trace.jsonl':'b24f7d3f18c94b9eab645f7f1c636c572cd54b0f7ce45eb70d6fc85ca8aba7ef',
    'shell.txt':'fce7b0bfc6752109a110e19d19111ae03eaca8615c33e8af9cbd6a6b456ae049',
}


def prepare():
    """Rebuild the exact V1 input key. Do not start the editor or decode any capture."""
    key,cfg,_,_ = original.prepare()
    if key!=KEY or cfg['count']!=COUNT or sha(ATTEMPT)!=ATTEMPT_SHA or read(ATTEMPT)!=cfg:
        raise ValueError('Changed 114 pilot or capture receipt')
    assert all(sha(original.editor/name)==value for name,value in cfg['unity'].items())
    assert sha(CAPTURE.with_suffix('.jsonl'))==cfg['score']
    assert sha(CAPTURE.with_suffix('.txt'))==cfg['settings']
    for name,digest in LOGS.items():
        if sha(CAPTURE/name)!=digest:
            raise ValueError('Changed capture log '+name)
    assert (CAPTURE/'done.txt').read_text('utf8').strip()==f"{cfg['engine']['version']} {COUNT}"
    if {p.name for p in CAPTURE.glob('*.png') if p.is_file()}!={f'{i:05}.png' for i in range(COUNT)}:
        raise ValueError('Incomplete or unexpected 114 frames')
    paths = original.lines(CAPTURE/'paths.jsonl')
    checks114.compare_paths(paths)
    return cfg,paths,original.lines(CAPTURE/'trace.jsonl')


def inspect_trace(rows,trace):
    if len(trace)!=2*len(rows):
        raise ValueError('Need both panels for each 114 shot')
    checks,flags = [],[]
    for i,row in enumerate(rows):
        pair = trace[2*i:2*i+2]
        checks.append(checks114.match(row,i,pair))
        flags.extend([i,*item] for item in checks114.coverage(row,pair))
    return checks,flags


def lamp_separation(lamps,flags):
    if not all(lamps[k] for k in (0,1)):
        raise ValueError('Need both lit and unlit 114 probes')
    delta = round(min(lamps[1])-max(lamps[0]),2)
    if delta<65:
        flags.append(['Insufficient lit/unlit lamp separation',delta])
    return delta


def verify():
    cfg,paths,trace = prepare()
    verifier = sha(Path(__file__))
    rows = list(score.pilot())
    assert len(rows)==COUNT
    checks,flags = inspect_trace(rows,trace)
    hashes,sheets = {},{}
    ids = {(row['id'],row['tick']):i for i,row in enumerate(rows)}

    def image(i):
        path = CAPTURE/f'{i:05}.png'
        data = path.read_bytes()
        digest = original.digest(data)
        if hashes.setdefault(path.name,digest)!=digest:
            raise ValueError('Changed frame '+path.name)
        with Image.open(BytesIO(data)) as im:
            if im.size!=(1080,1080) or im.format!='PNG':
                raise ValueError('Unexpected frame '+path.name)
            return im.convert('RGB')

    def save(name,items):
        dest = original.root/(PREFIX+'-'+name+'.png')
        buf = BytesIO()
        guide.contact_sheet(items).save(buf,format='PNG')
        original.write_once(dest,buf.getvalue())
        sheets[dest.name] = sha(dest)

    lamps = {0:[],1:[]}
    thumbs = []
    for i,row in enumerate(rows):
        pair = trace[2*i:2*i+2]
        rgb = image(i)
        brightness = checks114.read_lamps(row,pair,rgb)
        for lit,luma in brightness:
            lamps[lit].append(luma)
        contrast = []
        for j in (0,1):
            view = rgb.crop((0,j*540,1080,j*540+540))
            contrast.append(round(ImageStat.Stat(view.convert('L')).stddev[0],3))
            if contrast[-1]<7:
                flags.append([i,j,'Low contrast',contrast[-1]])
        checks[i].update(contrast=contrast,lamps=brightness,
                         captions={lang:guide.titles(row,lang) for lang in ('ko','en')})
        thumbs.append(guide.panel(rgb,row,pair))
        if len(thumbs)==12 or i+1==len(rows):
            save(f'sheet-{i//12:02}',thumbs)
            thumbs = []
    delta = lamp_separation(lamps,flags)
    for lang in ('ko','en'):
        thumbs = []
        for key in score.KEYS:
            i = ids[key]
            thumbs.append(guide.panel(image(i),rows[i],trace[2*i:2*i+2],lang))
        save('guide-'+lang,thumbs)
    assert prepare()==(cfg,paths,trace) and sha(Path(__file__))==verifier
    assert len(hashes)==COUNT and all(sha(CAPTURE/name)==value for name,value in hashes.items())
    assert all(sha(original.root/name)==value for name,value in sheets.items())
    report = dict(inputs=cfg,capture=CAPTURE.as_posix(),attempt=ATTEMPT_SHA,verifier=verifier,
                  frames=hashes,trace=LOGS['trace.jsonl'],geometry=LOGS['shell.txt'],
                  physics=LOGS['paths.jsonl'],paths=paths,minLampDelta=delta,checks=checks,
                  flags=flags,sheets=sheets,phoneWidth=375,guideFrames=[ids[k] for k in score.KEYS],
                  visualReview=False,humanApproved=False,finalCapture=False,gameplayReviewed=False)
    dest = original.root/(PREFIX+'-check.json')
    original.record(dest,report)
    print(dest,sha(dest),'flags',len(flags),flags[:4])
    if flags:
        raise ValueError('Inspect the lamp values, raw pixel counts and phone sheets')
    return dest,report


if __name__=='__main__':
    if sys.argv[1:]==['check']:
        cfg,paths,trace = prepare()
        checks,flags = inspect_trace(list(score.pilot()),trace)
        print('Trace only',KEY,len(checks),'frames',len(trace),'panels',len(paths),'paths',
              len(flags),'coverage flags')
        if flags:
            raise ValueError(flags[:4])
    elif sys.argv[1:]==['verify']:
        with reserve('tank114-verify-v2'):
            verify()
    else:
        raise SystemExit('Use check or verify on the existing tank114 capture')
