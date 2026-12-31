"""Source-frame annotations for the specific teaching moments reviewed on 30 December."""
from math import pi, sin

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from dodge import font

MINT = '#7ee6c7'
GOLD = '#ffdc89'
INK = '#091311'
TEXT = '#f5f7ee'
BLUE = '#71edff'
SCALE = Image.Resampling.LANCZOS


def label(d, at, text, color=TEXT, size=36, anchor='mm'):
    d.text(at, text, fill=color, font=font(size), anchor=anchor)


def chip(d, x, y, text, color):
    box = d.textbbox((x, y), text, font=font(34), anchor='mm')
    d.rounded_rectangle((box[0]-20, box[1]-13, box[2]+20, box[3]+13), radius=9, fill=INK)
    label(d, (x, y), text, color, 34)


def pointer(d, nodes, color, width=6):
    d.line(nodes, width=width+6, fill=INK, joint='curve')
    d.line(nodes, width=width, fill=color, joint='curve')


def ring(d, at, radius, color):
    x, y = at
    for delta, width, col in [(3, 12, INK), (0, 6, color)]:
        r = radius + delta
        d.ellipse((x-r, y-r, x+r, y+r), outline=col, width=width)


def attack_choice(f, grab):
    # Same input frame, lens and floor height for both figures.
    src = grab(378 + 34/60)
    frame = Image.new('RGB', src.size, INK)
    d = ImageDraw.Draw(frame)
    keep_inputs = f < 22834
    if not keep_inputs:
        label(d, (960, 72), '공격 버튼을 누른 순간', GOLD, 52)
    d.rectangle((140, 211, 1780, 600), fill='black')
    d.rectangle((140, 601, 1780, 698), fill='#414953')
    d.line((140, 698, 1780, 698), fill=TEXT, width=5)
    for x, center, col, heading, detail in (
        (484, 530, MINT, '바로 공중으로', '발이 뜬 뒤  ·  공중 공격'),
        (1299, 1390, GOLD, '지상에서 준비', '발이 닿을 때  ·  지상 공격')
    ):
        if keep_inputs:
            # The first sentence is still describing the stick and button rows.
            left = 112 if x == 484 else 976
            frame.paste(src.crop((left, 249, left+711, 379)), (center-355, 95))
            label(d, (center, 45), heading, col, 40)
        else:
            label(d, (center, 169), heading, col, 41)
        # Common floor is at source y=680, 274 px below the crop top.
        view = src.crop((x-152, 406, x+152, 680)).resize((494, 445), SCALE)
        frame.paste(view, (center-247, 253))
        feet = 615 if x == 484 else 691
        d.line((center-126, feet, center+66, feet), fill=col, width=7)
        if x == 484:
            for y in (feet, 697):
                d.line((center+87, y, center+123, y), fill=col, width=5)
            d.line((center+105, feet, center+105, 697), fill=col, width=5)
        label(d, (center, 780), detail, col, 42)
    return frame


def shake(f, grab):
    # Draw the envelope during the extra 3.28 s. Keep the hit and release on the old clock.
    frame = grab(max(231.75, f/60)).copy()
    d = ImageDraw.Draw(frame)
    progress = min(1, (f-round(228.42*60))/160)
    for offset, color, decay in [(220, MINT, False), (1080, GOLD, True)]:
        d.line((offset, 303, offset+598, 303), fill='#6c7a77', width=3)
        points = []
        for j in range(300):
            u = j/299
            amp = 55*(1-u if decay else 1)
            if u > progress:
                break
            points.append((offset+2*j, round(303-amp*sin(u*8.5*pi))))
        if len(points) > 1:
            d.line(points, fill=color, width=7, joint='curve')
        if points:
            x, y = points[-1]
            d.ellipse((x-8, y-8, x+8, y+8), fill=color)
    return frame


def adjust_range(f, grab):
    # Repeat the actual long-range run, then change only reach before recovery.
    if f < 2610:
        # DS15 changes reach at frame 2071, so align that cut to frame 2485.
        src = (f-414)/60
        stage = 0 if f < 2485 else 1
    else:
        src = f/60
        stage = 2
    frame = grab(src).copy()
    d = ImageDraw.Draw(frame)
    d.rectangle((151, 133, 1769, 240), fill='#000000')
    label(d, (527, 193), '중간 사거리 · 보통 회복', MINT, 39)
    label(d, (1385, 193), ('긴 사거리 · 느린 회복', '중간 사거리 · 느린 회복',
                           '중간 사거리 · 보통 회복')[stage], GOLD, 39)
    # The right-hand numbers are the two variables being edited. Keep the pose legible.
    d.rectangle((1000, 696, 1736, 753), fill='#353d46')
    label(d, (1370, 729), ('긴 견제  /  회복 4.0초', '중간 사거리  /  회복 4.0초',
                          '중간 사거리  /  회복 1.8초')[stage], GOLD, 36)
    if stage == 0:
        d.line((1133, 609, 1562, 609), fill=GOLD, width=8)
    return frame


def track_map(frame):
    """Find the green team leader's white-edged dot inside the in-game map."""
    arr = np.asarray(frame.crop((308, 371, 564, 487)), dtype=np.int16)
    r, g, b = arr.transpose((2, 0, 1))
    mask = (r < 65) & (b < 68) & (g > 118) & (g < 222)
    labels, _ = ndimage.label(mask)
    for i, region in enumerate(ndimage.find_objects(labels), 1):
        y, x = region
        if not (4 <= x.stop-x.start <= 12 and 4 <= y.stop-y.start <= 12):
            continue
        pix = np.argwhere(labels[region] == i)
        if len(pix) < 13:
            continue
        sy, sx = np.mean(pix, axis=0)
        return (308 + x.start + round(sx), 371 + y.start + round(sy))
    return None


def map_position(f, grab):
    # Re-order the corridor take, removing the skill picker and the fight.
    source = f + 420 if f < 6504 else f
    frame = grab(source/60).copy()
    # A leaf briefly matches the green marker. The same map cell is visible on both sides.
    pos = (436, 427) if source in (6722, 6723) else track_map(frame)
    if pos is None:
        raise ValueError(('Map dot missing', f, source))
    # Place the enlargement over the old translucent map. Keep the leader visible.
    x, y = pos
    map_view = frame.crop((240, 260, 590, 510)).resize((630, 450), SCALE)
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle((171, 106, 827, 657), radius=13, fill=INK)
    frame.paste(map_view, (184, 194))
    replay = f >= 6504
    label(d, (499, 149), '다시 보기  ·  지나온 길' if replay else '지도 위 현재 위치', GOLD if replay else BLUE, 38)
    mx, my = round(184+(x-240)*1.8), round(194+(y-260)*1.8)
    if replay:
        # Corners measured from the same live trail, not a reconstruction of the level.
        cells = [(6504,358,446),(6534,378,446),(6576,378,427),(6698,436,427),
                 (6736,436,437),(6770,445,437),(6802,466,417),(6918,534,417)]
        trail = [(round(184+(px-240)*1.8), round(194+(py-260)*1.8))
                 for start,px,py in cells if start <= source]
        pointer(d, trail+[(mx,my)], GOLD, 5)
        frame.paste(map_view.crop((mx-184-21,my-194-21,mx-184+21,my-194+21)), (mx-21,my-21))
    ring(d, (mx, my), 31, BLUE)
    ring(d, (960, 393), 92, BLUE)
    pointer(d, [(mx+15, my+26), (mx+38, my+71), (781, my+71), (896, 459)], BLUE, 5)
    return frame


def spinning_blade(f, grab):
    # 168.47..170.75 at half speed, with a hold at frame 10142.
    off = f - 11513
    hold = 68 <= off < 130
    source = 10108 + (off - max(0, min(62, off-68)))//2
    frame = grab(source/60).copy()
    d = ImageDraw.Draw(frame)
    d.rectangle((171, 0, 1919, 98), fill=INK)
    label(d, (1872, 47), '슈퍼 스매시브라더스 얼티밋  ·  호무라 블레이징 엔드', TEXT, 37, 'rm')
    chip(d, 381, 47, ('멈춰 보기' if hold else '느리게 보기  0.5×'), GOLD)
    if hold:
        # Position estimates from the recorded sprite only. No engine hitbox inference.
        pivot, tip = (1278, 602), (1352, 504)
        pointer(d, [(960, 384), (1080, 384), (1266, 590)], BLUE)
        pointer(d, [(1490, 291), (1397, 291), (1355, 485)], GOLD)
        chip(d, 891, 384, '회전축', BLUE)
        chip(d, 1557, 291, '검 끝', GOLD)
        ring(d, pivot, 20, BLUE)
        ring(d, tip, 19, GOLD)
    return frame


# The final interval is half-open in 60 fps source frames.
PLAN = {
    'D03': [(22714, 22834, attack_choice), (23122, 23242, attack_choice)],
    'D04': [(13705, 14100, shake)],
    'D09': [(6084, 6504, map_position), (6504, 6943, map_position)],
    'D15': [(2070, 2760, adjust_range)],
    'D18': [(11513, 11849, spinning_blade)],
}

CHANGES = {
    'D03': [(378.57, '공격이 결정된 한 프레임을 같은 배율로 2초간 확대해 발과 공통 지면 사이의 틈을 표시했다.'),
            (385.37, '준비 시간이 있는 경우와 즉시 점프하는 경우를 설명할 때 두 자세를 다시 비교했다.')],
    'D04': [(228.42, '내레이션과 동시에 양쪽 비교 화면을 열고 흔들리는 폭의 변화를 그렸다. 타격 직후 멈췄다가 풀리는 시간은 유지했다.')],
    'D09': [(101.4, '기술 메뉴와 전투를 덜어내고 통로로 걷는 장면을 앞당겼다. 확대 지도 위 초록 점과 캐릭터 위치를 같은 색으로 이었다.'),
            (108.40, '통로를 다시 따라갈 때 지나온 길을 노란 선으로 남겼다.')],
    'D15': [(37.46, '오른쪽의 긴 사거리와 4초 회복을 대사 끝까지 유지했다.'),
            (41.42, '사거리를 먼저 맞추고 회복을 1.8초로 줄여 조건이 같아지는 순서를 보여 준다.')],
    'D18': [(191.88, '경기 시작 카운트를 걷어내고 검이 손을 떠나 회전하다 돌아오는 첫 장면을 절반 속도로 다시 보여 준다.'),
            (193.02, '회전 중 잠시 멈춰 화면에서 보이는 회전축과 검 끝을 표시했다.')],
}
