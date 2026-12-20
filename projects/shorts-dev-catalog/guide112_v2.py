"""Read-only 112 insert revision. Only --save opens the source PNGs.

The captured geometry, camera marks and initial review remain unchanged.
The two phone sheets sample the same 28 poses as the original bilingual review.
"""
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw
import checks112
import guide112 as original
import score112 as score
from series import P, Q, W, read, reserve, sha

STEM='mine112-84b62ccaa7326926'
CHECK_SHA='cbc6cacc6a488b8ca5904e2eeed6c086b333fda3cfe677f829c8a77b6db8013b'
TRACE_SHA='3c0f4d030ff86425cca1af108409cfa97160842c7b53fae68eddc8895d215e48'
CHECK=Q/'112'/(STEM+'-check.json')
SOURCE=W/STEM
LANGS=('ko','en')
KEYS=original.KEYS
KEYFRAMES=(0,3,8,12,13,18,31,35,38,42,46,51,56,61,62,70,76,81,83,86,103,108,115,118,120,125,127,128)
FONT=original.FONT
font=original.font


@lru_cache(None)
def glyph(c):
    a=font(36).getmask(c)
    b=font(36).getmask(chr(0xffff))
    if c!=' ' and (not a.getbbox() or (a.size==b.size and bytes(a)==bytes(b))):
        raise ValueError(f'Unsupported glyph U+{ord(c):04X}')


@lru_cache(maxsize=512)
def validate(s):
    if not s or any(c.isspace() and c!=' ' for c in s):
        raise ValueError('Use one line')
    for c in set(s):
        glyph(c)
    l,t,r,b=font(36).getbbox(s,anchor='mm')
    if font(36).getlength(s)>860 or l<-432 or r>432 or t<-28 or b>31:
        raise ValueError(('Outside guide band',s))


def captions(row,lang='ko'):
    top,bottom=original.captions(row,lang)
    # U+2212 is missing in this version of Malgun Bold. ASCII '-' is present.
    bottom=bottom.replace('\u2212','-')
    validate(top)
    validate(bottom)
    return top,bottom


def panel(rgb,row,trace,lang='ko'):
    if rgb.mode not in ('RGBA','RGB'):
        raise ValueError('Expected RGB camera pair')
    _,bottom=captions(row,lang)
    result=original.panel(rgb,row,trace,lang)
    if bottom!=original.captions(row,lang)[1]:
        # Cover the whole title strip on our in-memory copy. Neither adjacent
        # camera nor any of the trace-anchored markers is resampled again.
        result.paste(original.INK,(0,492,984,552))
        original.label(ImageDraw.Draw(result),(492,520),bottom,36)
    return result


def checked_pilot():
    if sha(CHECK)!=CHECK_SHA:
        raise ValueError('Unexpected 112 review')
    report=read(CHECK)
    cfg=report['inputs']
    rows=list(score.pilot())
    if (report['flags'] or report['capture']!=SOURCE.as_posix() or cfg['count']!=129 or
            len(rows)!=129 or report['guideFrames']!=list(KEYFRAMES) or
            tuple((rows[i]['id'],rows[i]['tick']) for i in KEYFRAMES)!=KEYS or
            set(report['frames'])!={f'{i:05}.png' for i in range(len(rows))}):
        raise ValueError('Unexpected camera count, selection or location')
    for name,digest in dict(cfg['support'],**{'pilot112.py':cfg['driver'],'mine112.py':cfg['model']}).items():
        if sha(P/name)!=digest:
            raise ValueError('Changed capture source '+name)
    raw=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
    if sha256(raw).hexdigest()!=cfg['score'] or sha(FONT)!=cfg['font']:
        raise ValueError('Different clock or font')
    data=(SOURCE/'trace.jsonl').read_bytes()
    if not sha256(data).hexdigest()==report['trace']==TRACE_SHA:
        raise ValueError('Unexpected original trace')
    trace=[json.loads(s) for s in data.decode('utf-8-sig').splitlines()]
    if len(trace)!=2*len(rows) or len(report['checks'])!=len(rows):
        raise ValueError('Incomplete trace or pose checks')
    samples=[]
    for i,(r,check) in enumerate(zip(rows,report['checks'],strict=True)):
        pair=trace[2*i:2*i+2]
        probe=checks112.match(r,i,pair,rows[i-1] if i else None)
        if any(check[k]!=v for k,v in probe.items()):
            raise ValueError(('Pose and review differ',i))
        for lang in LANGS:
            if check['captions'][lang]!=list(original.captions(r,lang)):
                raise ValueError(('Changed original title',i,lang))
            captions(r,lang)
        samples.append(dict(frame=i,pose=r,trace=pair,sha256=report['frames'][f'{i:05}.png']))
    return samples


def manifest_path():
    return Q/'112'/('guide-'+CHECK_SHA[:8]+sha(Path(__file__))[:12])/'overview.json'


def thumbnail(insert):
    if insert.size!=(984,984):
        raise ValueError('Unexpected guide dimensions')
    canvas=Image.new('RGB',(1080,1080),'black')
    canvas.paste(insert,(48,48))
    return canvas.resize((375,375),Image.Resampling.LANCZOS)


def _sheets(records,draw):
    # Verify all 129 originals, decoding only samples when a sheet is needed.
    pages={lang:Image.new('RGB',(1500,2835),'#040b15') for lang in LANGS} if draw else {}
    for record in records:
        i=record['frame']
        path=SOURCE/f'{i:05}.png'
        if not draw or i not in KEYFRAMES:
            if sha(path)!=record['sha256']:
                raise ValueError('Changed capture '+path.name)
            continue
        raw=path.read_bytes()
        if sha256(raw).hexdigest()!=record['sha256']:
            raise ValueError('Changed sample '+path.name)
        with Image.open(BytesIO(raw)) as src:
            if src.format!='PNG' or src.size!=(1080,1080):
                raise ValueError('Bad camera pair')
            rgb=src.convert('RGB')
        j=KEYFRAMES.index(i)
        x,y=j%4*375,j//4*405
        row=record['pose']
        for lang,page in pages.items():
            tile=panel(rgb,row,record['trace'],lang)
            page.paste(thumbnail(tile),(x,y))
            tag=f"{i:03}    D{row['view']}    {row['id']} + {row['tick']}    {lang.upper()}"
            ImageDraw.Draw(page).text((x+18,y+377),tag,font=font(16),fill=original.IVORY)
    return pages


def manifest(sheets,records):
    frames=[]
    for i in KEYFRAMES:
        rec=records[i]
        r=rec['pose']
        frames.append(dict(frame=i,view=r['view'],id=r['id'],tick=r['tick'],sha256=rec['sha256'],
                           captions={lang:list(captions(r,lang)) for lang in LANGS}))
    return dict(indices=list(KEYFRAMES),check=CHECK_SHA,trace=TRACE_SHA,driver=sha(Path(__file__)),
                font=sha(FONT),sheets=sheets,width=375,canvas=1080,insert=984,frames=frames,
                sampledOnly=True,humanApproved=False,visualReview=False,finalCapture=False)


def verify_overview():
    path=manifest_path()
    files={lang:sha(path.parent/f'overview-{lang}.png') for lang in LANGS}
    if read(path)!=manifest(files,checked_pilot()):
        raise ValueError('Recheck 112 phone sheets')
    return path


def save_overview():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    dest=manifest_path()
    with reserve('capture-review'):
        records=checked_pilot()
        pages=_sheets(records,not dest.exists())
        if pages:
            dest.parent.mkdir(exist_ok=True)
            files={}
            for lang,page in pages.items():
                path=dest.parent/f'overview-{lang}.png'
                buf=BytesIO()
                page.save(buf,format='PNG')
                data=buf.getvalue()
                if not path.exists():
                    with path.open('xb') as f:
                        f.write(data)
                files[lang]=sha256(data).hexdigest()
                if sha(path)!=files[lang]:
                    raise ValueError('Preserve existing phone sheet '+path.name)
            with dest.open('x',encoding='utf8',newline='\n') as f:
                json.dump(manifest(files,records),f,indent=2,ensure_ascii=False)
                f.write('\n')
        verify_overview()
    print(dest,sha(dest),read(dest)['sheets'])
    return dest


if __name__=='__main__':
    if sys.argv[1:]==['--save']:
        save_overview()
    elif sys.argv[1:] in ([],['--check']):
        print(len(checked_pilot()),'pilot poses,',len(KEYFRAMES),'samples per language')
        print(manifest_path())
    else:
        raise SystemExit('Choose --check or --save')
