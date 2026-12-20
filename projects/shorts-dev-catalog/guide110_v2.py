"""375px inspection of untouched attic frames, with captions outside the picture."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat


FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
KEYS = (1, 3, 5, 14, 16, 25, 29, 31, 34, 44, 49, 53, 55, 56, 57, 59, 60, 63,
        68, 70, 71, 74, 77, 85, 88, 90, 92, 94, 95, 98, 101, 105)


@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(FONT), n)


def caption(s):
    v = s['view']
    if v in (7, 8):
        return ('왼쪽은 창 마스크  ·  오른쪽은 먼지',
                f"위는 방 전체  ·  아래는 확대  ·  {s['yaw']:.1f}°")
    if s['id'] in (49, 50, 51, 52, 53, 54, 55):
        note = '두 줄 사이로 빠진 그림자' if s['rows'] == 8 else '다시 드러나는 판자 그림자'
        if s['id'] in (52, 53) and s['rows'] == 64:
            note = '중앙의 파란 고리는 그늘 속 표본'
        return (f"세로 {s['rows']}행  ·  {45*s['rows']*12:,}칸", note)
    return {1: ('먼지 없는 다락', '오른쪽 통 옆면의 밝은 부분'),
            2: ('먼지에서 흩어진 빛', '창과 나무통 사이를 비교'),
            3: ('가운데 화소에서 위쪽 시점으로', '시선을 따라 열두 구간'),
            4: ('창을 통과하는 햇빛', '노란 점 여섯 개와 벽에 막힌 선'),
            5: ('각 구간에서 카메라에 닿는 빛', '아래 막대에 더해지는 양'),
            6: ('판자를 댄 뒤의 빛줄기', '위아래와 가운데 띠 비교'),
            9: ('시야를 나눈 입체 격자', '한 열의 계산을 이웃 화소가 공유'),
            10: ('판자가 있는 다락', '세로 간격을 바꾸기 전의 모습'),
            12: ('판자를 빼는 실험', '두 줄기의 빛이 이어지는지 확인')}[v]


def band(pic):
    centre, top, bottom = [pic.getpixel((int(pic.width*.5), int(pic.height*t)))[0]
                           for t in (.5, .4, .6)]
    return min(top, bottom)-centre


def marks(s):
    """Expected gold or cyan marks in source pixels, measured from bottom left."""
    i = s['id']
    if i == 4:
        yield 'barrel face', 'gold', 540+1080*.37/3.12, 540-1080*.44/3.12, 42, 15
    if i == 18:
        for j in range(3, 9):
            z = (j+.5)*.5
            yield 'sun '+str(j), 'gold', 100+143*z, 570-143*z/2160, 15, 6
    if i == 27:
        for j in range(3, 9):
            for sign in (-1, 1):
                yield f'row {sign} {j}', 'gold', 144+72*j, 139+58*sign, 14, 5
    if i in (33, 34, 37, 40):
        for x, colour in ((270, 'cyan'), (810, 'gold')):
            yield 'enlargement '+colour, colour, x, 270, 39, 7
    if i in (49, 50, 52) and s['rows'] == 8:
        for j in range(3, 9):
            z = (j+.5)*.5
            for sign in (-1, 1):
                yield f'grid {sign} {j}', 'gold', 81+151*z, 156+sign*z*430/16, 12, 4
    if i in (52, 53) and s['rows'] == 64:
        for j in range(3, 9):
            z = (j+.5)*.5
            for sign in (-1, 1):
                yield f'shade {sign} {j}', 'cyan', 81+151*z, 156+sign*z*430/128, 7, 2


def ink(pic, colour, x, y, radius):
    k = pic.width/1080
    u, v = round(x*k), round((1080-y)*k)
    r = round(radius*k)
    count = 0
    for a in range(max(0, u-r), min(pic.width, u+r+1)):
        for b in range(max(0, v-r), min(pic.height, v+r+1)):
            red, green, blue = pic.getpixel((a, b))[:3]
            if colour == 'gold':
                count += red > 168 and green > 124 and red > blue+75 and green > blue+33
            else:
                count += blue > 160 and green > 120 and blue > red+72
    return count


def inspect(s, raw, phone):
    if raw.size != (1080, 1080) or phone.size != (375, 375):
        raise ValueError('Unexpected source or phone dimensions')
    if ImageStat.Stat(phone.convert('L')).stddev[0] < 5:
        raise ValueError('Insufficient phone contrast')
    measured = {}
    for name, colour, x, y, radius, minimum in marks(s):
        count = ink(phone, colour, x, y, radius)
        if count < minimum:
            raise ValueError(('Unreadable phone mark', name, count))
        measured[name] = count
    if s['id'] == 4:
        _, colour, x, y, radius, _ = next(marks(s))
        other = ink(phone, colour, x, 1080-y, radius)
        if other >= measured['barrel face']:
            raise ValueError('Opposite vertical position is as bright as the marked barrel')
        measured['reflected'] = other
    result = dict(phoneMarks=measured)
    if s['id'] in (28, 51, 54, 57):
        pair = [band(raw), band(phone)]
        if (min(pair) < 22 if s['id'] in (28, 54) else max(pair) > 16):
            raise ValueError(('Unexpected shadow contrast', pair))
        result['redBandContrast'] = pair
    return result


def sheet(items):
    """Each 375px square stays unaltered. Notes and serials are outside the shot."""
    page = Image.new('RGB', (3*375, 459*((len(items)+2)//3)), '#0b1727')
    draw = ImageDraw.Draw(page)
    for j, (serial, s, phone) in enumerate(items):
        x, y = j % 3*375, j//3*459
        page.paste(phone, (x, y+29))
        tag = f"{serial:03}    D{s['view']}    {s['id']} + {s['tick']}"
        draw.text((x+12, y+2), tag, font=font(17), fill='#9ccedc')
        for line, text in enumerate(caption(s)):
            draw.text((x+12, y+405+24*line), text, font=font(17),
                      fill='#ffe199' if line == 0 else '#e3f0ff')
    return page
