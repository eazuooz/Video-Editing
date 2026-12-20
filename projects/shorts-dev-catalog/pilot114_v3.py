"""Verify the unmodified two-pane Unity pilot in the same space as the guides."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageStat
import checks114
import guide114
import pilot114_v2 as pilot
import score114
import tankview114 as view
from series import P, Q, sha, reserve

FRAMES = '82e8e1948de412468fdd8330b3e10c9e4b1836272206346e1353e0964e75160a'
CHECK = '46b26ef3c66ab6e629b8b245c2bb46190c2c1f6a5aa94457a7d952334ec28fe0'
GUIDE = '8b6a8ecd79ed23ed2d134dcb2c5479e421065d667a844765b21df464f4b64227'


def inputs():
    if not __debug__ or sha(P/'pilot114_v2.py')!=CHECK or sha(P/'tankview114.py')!=GUIDE:
        raise ValueError('Check tank source changes')
    cfg,paths,trace = pilot.prepare()
    ids = [f'{i:05}.png' for i in range(pilot.COUNT)]
    hashes = {name:sha(pilot.CAPTURE/name) for name in ids}
    if sha256(''.join(hashes.values()).encode()).hexdigest()!=FRAMES:
        raise ValueError('Changed Unity frames')
    return cfg,paths,trace,hashes


def inspect(i,raw,row,pair,hashes):
    if sha256(raw).hexdigest()!=hashes[f'{i:05}.png']:
        raise ValueError('Changed tank pose')
    result = checks114.match(row,i,pair)
    with Image.open(BytesIO(raw)) as original:
        if original.format!='PNG':
            raise ValueError('Expected PNG')
        rgb = view.screen(original,pair)
        # Verify the camera order and lossless row mapping before drawing.
        if view.upright(rgb).tobytes()!=original.tobytes():
            raise ValueError('Tank pixels lost')
        result['before'] = checks114.read_lamps(row,pair,original)
    result['lamps'] = checks114.read_lamps(row,pair,rgb)
    result['contrast'] = [round(ImageStat.Stat(rgb.crop((0,y,1080,y+540)).convert('L')).stddev[0],3)
                          for y in (0,540)]
    result['captions'] = {lang:view.titles(row,lang) for lang in ('ko','en')}
    if row['reveal']:
        x,y = map(round,pair[1]['centreXY'])
        if not 0<=x<1080 or not 0<=y<540 or min(rgb.getpixel((x,y+540)))<215:
            raise ValueError(('Check white dot in detail camera',i))
    return rgb,result


def verify():
    cfg,paths,trace,hashes = inputs()
    driver = sha(Path(__file__))
    folder = Q/'114'/('upright-'+driver[:16])
    folder.mkdir(exist_ok=True)
    sheets = {}
    def save(name,items):
        dst = folder/(name+'.png')
        buf = BytesIO()
        guide114.contact_sheet(items).save(buf,format='PNG')
        pilot.original.write_once(dst,buf.getvalue())
        sheets[dst.name] = sha(dst)

    rows = list(score114.pilot())
    _,flags = pilot.inspect_trace(rows,trace)
    checks,thumbs = [],[]
    keys = {lang:[] for lang in ('ko','en')}
    lamps = {0:[],1:[]}
    seen = []
    for i,row in enumerate(rows):
        pair = trace[2*i:2*i+2]
        raw = (pilot.CAPTURE/f'{i:05}.png').read_bytes()
        rgb,result = inspect(i,raw,row,pair,hashes)
        for lit,luma in result['lamps']:
            lamps[lit].append(luma)
        if min(result['contrast'])<7:
            flags.append([i,'Low contrast',result['contrast']])
        checks.append(result)
        ko = view.panel(rgb,row,pair)
        thumbs.append(ko)
        if (row['id'],row['tick']) in score114.KEYS:
            seen.append((row['id'],row['tick']))
            keys['ko'].append(ko)
            keys['en'].append(view.panel(rgb,row,pair,'en'))
        if len(thumbs)==12 or i==len(rows)-1:
            save(f'sheet-{i//12:02}',thumbs)
            thumbs = []
    assert tuple(seen)==score114.KEYS and len(checks)==pilot.COUNT
    for lang,items in keys.items():
        save('guide-'+lang,items)
    delta = pilot.lamp_separation(lamps,flags)
    assert inputs()==(cfg,paths,trace,hashes) and sha(Path(__file__))==driver
    assert all(sha(folder/name)==sig for name,sig in sheets.items())
    result = dict(driver=driver,view=GUIDE,checksSource=CHECK,attempt=pilot.ATTEMPT_SHA,
                  inputs=cfg,frames=hashes,paths=paths,trace=pilot.LOGS['trace.jsonl'],
                  order='Reverse rows 0..539 and 540..1079 separately before reading or marking',
                  probes=checks,flags=flags,minLampDelta=delta,sheets=sheets,
                  visualReview=False,humanApproved=False,gameplayReviewed=False,finalCapture=False)
    dest = folder/'check.json'
    pilot.original.record(dest,result)
    print(dest,sha(dest),delta,flags[:5])
    if flags:
        raise ValueError('Check visibility or lamp flags')
    return dest


if __name__=='__main__':
    if sys.argv[1:]==['--verify']:
        with reserve('tank114-screen-verify'):
            verify()
    elif not sys.argv[1:]:
        print('Native files',len(inputs()[-1]),'screen verification pending')
    else:
        raise SystemExit('Omit arguments or use --verify with a free worker')
