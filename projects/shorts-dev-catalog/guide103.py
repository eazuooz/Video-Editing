"""Episode 103 reading marks for the two square-stacked Unity cameras.

annotate(rgb, line, tick) preserves the 1080 px source coordinates.
panel(rgb, line, tick) returns the existing 984 px editing insert.
contact_sheet(indices) returns a PIL image and never writes its source images.
"""
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from math import floor, sqrt
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from score103 import data, pilot, pose, smooth
from section103 import CY, MID, PX, X0
from scatter103 import HALF_WIDTH, HEIGHT, SKY, VIEW_STEPS, WIDTH

INK = '#08182a'
WHITE = '#f6faff'
GOLD = '#ffcf52'
MINT = '#55f3cf'
ROSE = '#ff886e'
FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
STEM = 'sky103-6b2fb089bd1e3823'
CHECK_SHA = '7056a666dd2b7dcbef1da7fc5f677b2fda518cd166a55dc0ada1af77d2431dd7'
KEYFRAMES = (13, 28, 49, 64, 85, 109, 115, 128, 145, 158, 178, 191)


def sky_for(row):
    if row != pose(row['id'], row['tick']):
        raise ValueError('Guide and Unity pose differ')
    return data(row['height'], row['count'])


def km(value):
    return f'{value:.1f}'.removesuffix('.0') + ' km'


def labels(row):
    """One camera caption and one cross-section or control caption per pose."""
    sky = sky_for(row)
    i, view = row['id'], row['view']
    if view == 1:
        bottom = ('카메라와 두 시선' if i <= 5 else
                  '청록색 곡선은 지표면' if i == 6 else
                  '파란 층은 공기' if i == 7 else
                  '공기층 상단  ' + km(SKY.thickness))
        return '같은 카메라  ·  고도 ' + km(row['height']), bottom
    if view == 2:
        return '흰 원  ·  위로 15°', ('흰 점선은 공기층 밖' if i <= 11 else
                                '공기 속을 지난 거리  ' + km(sky['gasKmA']))
    if view == 3:
        if i == 15:
            return '카메라 위치는 그대로', '흰 원과 같은 출발점'
        return '노란 마름모  ·  아래로 24°', ('노란 실선은 공기층 안' if i < 19 else
                                       '공기 속을 지난 거리  ' + km(sky['gasKmB']))
    if view == 4:
        if i < 27:
            bottom = ('공기층을 통과하는 시선' if i < 23 else
                      '노란 화살표는 햇빛' if i == 23 else
                      '파란 화살표는 카메라로 오는 빛')
            return '파란빛은 어디서 올까?', bottom
        return '한 화소에 모이는 빛', f"오른쪽 색에 더한 지점  {sky['shown']} / {VIEW_STEPS}"
    if view == 5:
        bottom = ('분홍색 선이 땅에서 멈춰요' if i <= 34 else
                  '땅을 스칠 때까지 시선을 올려요' if row['phase'] < .76 else
                  '청록색 선이 땅을 스쳐요')
        return ('마름모 아래는?' if i <= 34 else '지평선 바로 위의 파란 띠'), bottom
    if view == 6:
        return '높이에 따라 계산  ·  ' + km(row['height']), '하늘 색만 고정  ·  고도 2 km에서 본 색'
    if view == 7:
        return ('같은 방향  ·  고도 ' + km(row['height']),
                '흰 선이 공기 속을 지난 거리  ' + km(sky['gasKmA']))
    if view == 8:
        return ('고도 ' + km(row['height']) + '  ·  서로 다른 두 방향',
                '공기 속 거리    흰 원 ' + km(sky['gasKmA']) + '    마름모 ' + km(sky['gasKmB']))
    raise ValueError('Unknown view')


def ground_mark(row, sky):
    """Match SectionLab103.FindHorizon and project its moving contact into the top view."""
    phase = row['phase']
    if phase <= .36:
        return ('ground', *sky['pixelC'])
    if phase >= .76:
        return ('tangent', *sky['upperTangent'])
    x0 = sky['lineC'][4]
    x = x0 + (sky['tangent'][0]-x0)*smooth((phase-.36)/.4)
    y = CY - sqrt((PX*SKY.radius)**2 - (x-X0)**2)
    u,v = sky['camera']
    return ('ground', MID, HEIGHT/2 + MID/HALF_WIDTH*(y-v)/(x-u))


def markers(row):
    """Continuous pixel centres in the unscaled 1080 square, including the D6 control."""
    sky = sky_for(row)
    view = row['view']
    marks = []
    if view in (1, 2, 3, 6, 7, 8):
        marks.append(('circle', *sky['pixelA']))
    if view in (1, 4, 5, 8) or (view == 3 and row['id'] >= 16):
        if sky['hitB']:
            raise ValueError('The selected blue sample is occluded by terrain')
        marks.append(('diamond', *sky['pixelB']))
    if view == 5:
        marks.append(ground_mark(row, sky))
    if view == 6:
        x,y = sky['pixelA']
        marks.append(('circle', x, HEIGHT+y))
    return marks


def annotate(rgb, i, tick):
    if rgb.size != (WIDTH, HEIGHT*2) or rgb.mode not in ('RGB', 'RGBA'):
        raise ValueError('Expected a 1080-square Unity RGB or RGBA pair')
    row = pose(i, tick)
    canvas = rgb.convert('RGB')
    pen = ImageDraw.Draw(canvas)
    for shape, px, py in markers(row):
        x,y = floor(px), floor(py)
        # Keep a clear aperture around the measured pixel. The dark keyline
        # keeps white and yellow legible against the brightest sky.
        if shape == 'circle':
            for r, width, color in ((22, 11, INK), (19, 5, WHITE)):
                pen.ellipse((x-r,y-r,x+r,y+r), outline=color, width=width)
        elif shape == 'diamond':
            for r, width, color in ((24, 13, INK), (20, 6, GOLD)):
                pen.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)], outline=color, width=width)
        elif shape == 'ground':
            for r, width, color in ((12, 8, INK), (10, 4, ROSE)):
                pen.ellipse((x-r,y-r,x+r,y+r), outline=color, width=width)
        else:
            # Upper part of the real curved limb, interrupted at the centre
            # sample. No straight chord between equal-height edge points.
            arc = sky_for(row)['horizon']
            for low,high in ((x-200,x-8), (x+8,x+200)):
                segment = [(u,v) for u,v in zip(arc[::2],arc[1::2]) if low <= u <= high]
                if len(segment) >= 2:
                    pen.line(segment, fill=INK, width=8)
                    pen.line(segment, fill=MINT, width=4)
    return canvas


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT), size)


def caption(draw, x, y, text, color, size, max_width):
    face = font(size)
    l,t,r,b = draw.textbbox((0,0), text, font=face)
    if r-l > max_width or b-t > 50:
        raise ValueError(f'Guide label too large: {text}')
    draw.text((round(x-(l+r)/2), round(y-(t+b)/2)), text, fill=color, font=face)


def panel(rgb, i, tick):
    upper, lower = labels(pose(i, tick))
    marked = annotate(rgb, i, tick)
    tile = Image.new('RGB', (984,984), INK)
    for k in (0,1):
        half = marked.crop((0,HEIGHT*k,WIDTH,HEIGHT*(k+1)))
        tile.paste(half.resize((864,432), Image.Resampling.LANCZOS), (60,60+k*492))
    pen = ImageDraw.Draw(tile)
    caption(pen, 170, 29, '모형 행성', MINT, 33, 214)
    caption(pen, 609, 29, upper, GOLD, 35, 650)
    caption(pen, 492, 522, lower, WHITE, 36, 860)
    return tile


def checked_pilot():
    from series import P, Q, read, sha
    path = Q/'103'/(STEM+'-check.json')
    if sha(path) != CHECK_SHA:
        raise ValueError('Verify the new Unity capture before generating guides')
    report = read(path)
    config = report['config']
    if report['flags'] or config['plan'] != sha(P/'drafts/103-pilot.json'):
        raise ValueError('Recheck inputs or colour measurements')
    for name in ('score103.py', 'section103.py', 'scatter103.py', 'horizon103.py'):
        if sha(P/name) != config['scripts'][name]:
            raise ValueError('Changed geometry: ' + name)
    if [f['pose'] for f in report['checks']] != list(pilot()):
        raise ValueError('Unity frame and cue order differ')
    return report['checks']


def contact_sheet(indices=KEYFRAMES):
    """Three 375 px columns. Pass one to twelve zero-based pilot frame indices."""
    from series import W, sha
    indices = tuple(indices)
    if not 1 <= len(indices) <= 12 or any(type(i) is not int or not 0 <= i < 193 for i in indices):
        raise ValueError('Use one to twelve pilot frames between 0 and 192')
    records = checked_pilot()
    sheet = Image.new('RGB', (3*375, 376*((len(indices)+2)//3)), '#050b16')
    draw = ImageDraw.Draw(sheet)
    for offset, index in enumerate(indices):
        record = records[index]
        row = record['pose']
        path = W/STEM/f'{index:05}.png'
        if record['frame'] != index or sha(path) != record['sha256']:
            raise ValueError('Unexpected pilot image: ' + path.name)
        with Image.open(path) as src:
            insert = panel(src, row['id'], row['tick'])
        x,y = offset%3*375, offset//3*376
        sheet.paste(insert.resize((342,342), Image.Resampling.LANCZOS), (x+16,y))
        tag = f"{index:03}    D{row['view']}    {row['id']} + {row['tick']}"
        draw.text((x+22,y+345), tag, font=font(16), fill=WHITE)
    return sheet


def save_overview():
    from series import Q, read, reserve, sha, store
    records = checked_pilot()
    from series import W
    for index in KEYFRAMES:
        if sha(W/STEM/f'{index:05}.png') != records[index]['sha256']:
            raise ValueError('Pilot input changed')
    driver = sha(Path(__file__))
    folder = Q/'103'/('guide-'+CHECK_SHA[:8]+driver[:12])
    output = folder/'overview.png'
    receipt = folder/'overview.json'
    if not receipt.exists():
        with reserve('capture-review'):
            if not receipt.exists():
                buf = BytesIO()
                contact_sheet().save(buf, format='PNG')
                binary = buf.getvalue()
                folder.mkdir(exist_ok=True)
                if not output.exists():
                    with output.open('xb') as f:
                        f.write(binary)
                if sha(output) != sha256(binary).hexdigest():
                    raise ValueError('Existing guide sheet differs')
                store(receipt, dict(indices=list(KEYFRAMES), check=CHECK_SHA, driver=driver,
                                    sheet=sha(output), sampledOnly=True, humanApproved=False))
    if read(receipt) != dict(indices=list(KEYFRAMES), check=CHECK_SHA, driver=driver,
                             sheet=sha(output), sampledOnly=True, humanApproved=False):
        raise ValueError('Guide sheet verification failed')
    print(output, sha(output))


if __name__ == '__main__':
    import sys
    if sys.argv[1:] != ['--sheet']:
        raise SystemExit('Pass --sheet to review twelve pilot samples under the capture guard')
    save_overview()
