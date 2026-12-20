"""106 corrected inserts. The original review and all 288 captures are immutable.

Use panel(rgb, row) for either the pilot or a full-length cue. Only --save
opens sampled PNGs and persists a separate review sheet under the D guard.
"""
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
import pilot106 as pilot
from series import P, Q, W, read, reserve, sha

STEM='recovery106-6bbd60c4cb4633f1'
CHECK_SHA='132755a011f6d69ee9c8e9ef6ca73a8dc5fc655463cc901d8fe8a9956f4c58c5'
CAPTURE_PLAN='6eda3474b09700599d9e109dd012f4783a183828a1a3e32c5dbbe1a0c1636370'
REVIEW=Q/'106'/(STEM+'-review.json')
FONT=Path('C:/Windows/Fonts/malgunbd.ttf')
KEYFRAMES=(0,7,19,31,43,45,47,54,58,59,60,61,67,76,90,101,
           112,115,129,130,136,139,163,164,170,174,190,227,235,274,281,287)
INK,MINT,GOLD,WHITE='#101d32','#7de9cf','#ffe280','#f5f8ff'
SPLIT='    '


def number(x):
    s=f'{x:.1f}'.removesuffix('.0')
    return '0' if s=='-0' else s


def pair(row,j,prefix=''):
    return '·'.join(number(row[prefix+a][j]) for a in (('L','R') if prefix else ('left','right')))


def labels(row):
    """Values follow the physical pose. Each pair is left jack then right jack."""
    i,v=row['id'],row['view']
    if row['mode']:
        if v==11:
            action={1:'몸통 돌리기',2:'다리 펴기',3:'걷기'}[row['motion'][0]]
            return action,f"바닥에 닿은 발  {sum(row['contact'])}개"
        if v==12:
            a,b=(number(x) for x in row['travel'])
            return '이동 거리  ·  초록색은 접지',f'걷기  {a} cm'+SPLIT+f'뛰기  {b} cm'
        legend='첫 자세를 두 줄에 표시' if i==52 and row['tick']==0 else '윗줄은 지금, 아랫줄은 한 틱 전'
        return '본보기 예시  ·  다른 동작','접지 비교 예시  ·  '+legend
    if v in (1,14):
        top='세 대의 출발 자세는 같아요' if i in (3,59) else f"목표 달성  {sum(row['success'])} / 3대"
        if v==14:
            return top,SPLIT.join(('수평만','높이만','둘 다'))
        return top,'지지대의 높이를 비교해 보세요'
    if v in (9,10):
        # Small squares beside the scales identify the lookup inputs. The
        # orange load above is a separate focus indicator, not a measurement.
        if i==36 and row['drop']<10:
            top='두 기계 모두 왼쪽을 10 cm 낮추기'
        else:
            top=f"기억 {pair(row,0,'lookup')}  /  관측 {pair(row,1,'lookup')} cm"
        bottom=SPLIT.join(f'{name}  {pair(row,j)} cm' for j,name in enumerate(('재생','재측정')))
        return top,bottom
    if i==43:
        return '발이 바닥에 고정된 검사대','이번에는 지지점까지 바꿔 볼게요'
    top={2:'양쪽 지지대의 길이',3:'늘리기  ·  그대로  ·  줄이기',
         4:'수평이 되면 +12점',5:'다음 동작의 예상 점수',
         6:'목표는 수평',7:'목표는 가운데 높이 40 cm',8:'수평과 높이 40 cm를 함께'}[v]
    left,right=number(row['left'][0]),number(row['right'][0])
    bottom=f'왼쪽 {left} cm  ·  오른쪽 {right} cm'
    if 12<=i<=14:
        bottom='왼쪽 3가지  ×  오른쪽 3가지  =  9가지'
    elif 16<=i<=19:
        bottom=f"양쪽을 한 번에 조정하면 {number(row['cost'])}점 차감"
    elif i==20:
        top=f"예시  ·  {number(row['qTarget'])}점의 45% 반영"
        # Malgun Bold lacks U+2212. Its ASCII hyphen has a real glyph.
        bottom=f"{number(row['reward'])} - {number(row['cost'])} = {number(row['qTarget'])}점  ·  표에 {row['qNew']:.2f}점"
    elif 21<=i<=23:
        top='앞 동작의 예상 점수는 따로 갱신'
        bottom=f"다음 동작 {row['qNext']:.2f}점  ·  앞 동작 {row['qNew']:.2f}점"
    elif v==7 and i!=29:
        bottom=f"가운데 {number(row['height'][0])} cm  ·  기울기 {number(row['tilt'][0])}°"
    return top,bottom


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


@lru_cache(None)
def glyph(c,size):
    face=font(size)
    missing=face.getmask(chr(0xffff))
    m=face.getmask(c)
    if c!=' ' and (not m.getbbox() or (m.size==missing.size and bytes(m)==bytes(missing))):
        raise ValueError(f'Unsupported guide glyph U+{ord(c):04X}')


@lru_cache(maxsize=512)
def metrics(s,size):
    if not s or any(c.isspace() and c!=' ' for c in s):
        raise ValueError('Use a single line of text')
    for c in set(s):
        glyph(c,size)
    return font(size).getbbox(s)


def layout(row):
    """Return single-line text and explicit centres; spaces never align machines."""
    a,b=labels(row)
    v=row['view']
    badge=('왼쪽·오른쪽' if v in (9,10) else 'AMP 개념도' if v==13 else
           '연구 개념도' if row['mode'] else '설명 모형')
    items=[(165,29,badge,MINT,34,208),(601,29,a,GOLD,37,642)]
    parts=b.split(SPLIT)
    if len(parts)==1:
        items.append((492,522,b,WHITE,38,858))
    else:
        if len(parts)!=row['count']:
            raise ValueError('Mismatched number of lanes')
        # The D12 lights stay over each lane centre while the bodies travel.
        centres=(-31,79) if v==12 else row['x']
        for x,s in zip(centres,parts,strict=True):
            u=pilot.project(pilot.camera(row,1),[x,0,0],1)[0]
            items.append((round(60+.8*u),522,s,WHITE,37,360 if v==12 else 395 if v!=14 else 245))
    for x,y,s,color,n,room in items:
        l,t,r,z=metrics(s,n)
        if r-l>room or z-t>49 or min(x,984-x)<(r-l)/2+5:
            raise ValueError(('Guide overflow',row['id'],s,r-l,z-t))
    return items


def panel(rgb,row):
    if rgb.size!=(1080,1080) or rgb.mode not in ('RGB','RGBA'):
        raise ValueError('Expected a native 1080 square camera pair')
    out=Image.new('RGB',(984,984),INK)
    for j in (0,1):
        half=rgb.crop((0,j*540,1080,(j+1)*540)).convert('RGB')
        out.paste(half.resize((864,432),Image.Resampling.LANCZOS),(60,60+492*j))
    pen=ImageDraw.Draw(out)
    for x,y,s,color,n,room in layout(row):
        l,t,r,z=metrics(s,n)
        pen.text((round(x-(l+r)/2),round(y-(t+z)/2)),s,font=font(n),fill=color)
    return out


def checked_pilot():
    if sha(REVIEW)!=CHECK_SHA:
        raise ValueError('Wrong 106 pilot review')
    report=read(REVIEW)
    cfg=report['config']
    rows=pilot.frames('pilot')
    if cfg['kind']!='pilot' or cfg['count']!=288 or len(rows)!=288 or report['flags']:
        raise ValueError('Unexpected capture or review flags')
    for name,path in [('motion',P/'score106.py'),('driver',P/'pilot106.py'),('experiment',pilot.receipt)]:
        if sha(path)!=cfg[name]:
            raise ValueError('Changed 106 input '+name)
    # Bind the original geometry and its cameras to the capture, independently
    # of any subsequent changes to the narration in the production plan.
    motion=''.join(json.dumps(pilot.scene(r),allow_nan=False,separators=(',',':'))+'\n' for r in rows)
    if cfg['plan']!=CAPTURE_PLAN or sha256(motion.encode()).hexdigest()!=cfg['score']:
        raise ValueError('Different pilot camera or experiment')
    if report['keyframes']!=[[r[k] for k in ('id','view','tick')] for r in rows]:
        raise ValueError('Mismatched 106 pose sequence')
    if set(report['images'])!={f'{j:05}.png' for j in range(288)}:
        raise ValueError('Incomplete review')
    for row in rows:
        layout(row)
    return [dict(frame=i,pose=r,sha256=report['images'][f'{i:05}.png']) for i,r in enumerate(rows)]


def manifest_path():
    return Q/'106'/('guide-'+CHECK_SHA[:8]+sha(Path(__file__))[:12])/'overview.json'


def thumbnail(insert):
    """Centred 984-wide insert at the final 375/1080 display scale."""
    if insert.size!=(984,984):
        raise ValueError('Unexpected insert dimensions')
    native=Image.new('RGB',(1080,1080),'black')
    native.paste(insert,(48,48))
    return native.resize((375,375),Image.Resampling.LANCZOS)


def contact_sheet():
    records=checked_pilot()
    sheet=Image.new('RGB',(4*375,8*405),'#040b15')
    pen=ImageDraw.Draw(sheet)
    for slot,i in enumerate(KEYFRAMES):
        sample=records[i]
        row=sample['pose']
        path=W/STEM/f'{i:05}.png'
        if sha(path)!=sample['sha256']:
            raise ValueError('Changed image '+path.name)
        with Image.open(path) as src:
            if src.format!='PNG':
                raise ValueError('Expected PNG')
            cell=thumbnail(panel(src,row))
        x,y=(slot%4)*375,(slot//4)*405
        sheet.paste(cell,(x,y))
        tag=f"{i:03}    D{row['view']}    {row['id']} + {row['tick']}"
        pen.text((x+18,y+377),tag,font=font(16),fill=WHITE)
    return sheet


def manifest(sheet,records):
    frames=[]
    for i in KEYFRAMES:
        item=records[i]
        r=item['pose']
        frames.append(dict(frame=i,id=r['id'],view=r['view'],tick=r['tick'],
                           sha256=item['sha256'],labels=list(labels(r))))
    return dict(indices=list(KEYFRAMES),check=CHECK_SHA,driver=sha(Path(__file__)),font=sha(FONT),
                sheet=sheet,width=375,canvas=1080,insert=984,frames=frames,
                sampledOnly=True,humanApproved=False,finalCapture=False)


def verify_overview():
    dest=manifest_path()
    if read(dest)!=manifest(sha(dest.with_suffix('.png')),checked_pilot()):
        raise ValueError('Guide manifest differs from the verified pilot')
    return dest


def save_overview():
    if not __debug__:
        raise RuntimeError('Catalog checks require Python assertions')
    dest=manifest_path()
    out=dest.with_suffix('.png')
    with reserve('capture-review'):
        records=checked_pilot()
        if not dest.exists():
            buf=BytesIO()
            contact_sheet().save(buf,format='PNG')
            raw=buf.getvalue()
            dest.parent.mkdir(exist_ok=True)
            if not out.exists():
                with out.open('xb') as f:
                    f.write(raw)
            digest=sha256(raw).hexdigest()
            if sha(out)!=digest:
                raise ValueError('Preserve existing guide image')
            with dest.open('x',encoding='utf8',newline='\n') as f:
                json.dump(manifest(digest,records),f,indent=2,ensure_ascii=False)
                f.write('\n')
        else:
            for i in KEYFRAMES:
                if sha(W/STEM/f'{i:05}.png')!=records[i]['sha256']:
                    raise ValueError('Changed original sample')
        verify_overview()
    print(out,sha(out))
    print(dest,sha(dest))
    return dest


if __name__=='__main__':
    if sys.argv[1:]==['--save']:
        save_overview()
    elif sys.argv[1:] in ([],['--check']):
        print(len(checked_pilot()),'pilot poses,',len(KEYFRAMES),'samples')
        print(manifest_path())
    else:
        raise SystemExit('Choose --check or --save')
