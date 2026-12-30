"""Bilingual reading guides for #116, after the native sheet review.

panel(rgb, row, trace, lang, frame=trace['frame'], cue=cue, reached=spoken,
      tick=local_tick) returns an RGB 984-square v3 tile. Pass the report
entry from checks/reuse, not its lookup index. The caller checks the report
and source PNG hashes. A retained representative can cover another tick
only when the draw inputs match. Use that tick's labels and arrows.

ANCHORS holds (whole words, focus tick). RUNS are half-open. None is an
explanation at a measured pose, not another sweep of the time axis.
Supply reached from actual speech; never infer speech timing from ticks.
"""
from itertools import product
from math import hypot

from PIL import Image, ImageDraw

from check_capture116 import equivalent
from checks116 import require
import field116_v2 as model
import guide116_v2 as guide
from guide116 import GOLD, INK, MINT, PAPER, PINK, caption, ring
import prep116
import score116 as score

ANCHORS, RUNS, SHOTS = {}, {}, {}
VALUE_ANCHORS = {35: '이백쉰여섯'}
for shot, cues in prep116.CUES.items():
    start = 0
    for i, (phrase, focus, end, _) in enumerate(cues, model.CUES[shot][0]):
        SHOTS[i], ANCHORS[i] = shot, (phrase, focus)
        RUNS[i] = None if end is None else (start, end+1)
        if end is not None:
            start = end+1


def requested(row, cue, tick=None):
    """Recover the desired clock from a full model packet, including reused pairs."""
    require(type(cue) is int and cue in SHOTS, 'Expected a #116 demo cue')
    source = model.packet(row['shot'], row['tick'])
    require(row == source, 'Changed native pose')
    t = row['tick'] if tick is None else tick
    actual = model.packet(SHOTS[cue], t)
    equivalent(actual, source)
    run = RUNS[cue]
    require(t == ANCHORS[cue][1] if run is None else run[0] <= t < run[1],
            'Tick outside the cue or diagram')
    return actual


def _text(row, lang, cue, reached, value_reached):
    require(lang in ('ko', 'en') and type(reached) is bool, 'Expected ko/en and spoken onset')
    if value_reached is not None:
        require(type(value_reached) is bool and (reached or not value_reached), 'Invalid value onset')
    t = row['tick']
    show = reached and t >= ANCHORS[cue][1]
    number = show and value_reached is not False

    def tr(ko, en):
        return ko if lang == 'ko' else en

    if cue <= 5:
        heading = tr('고리 아래를 보세요', 'Watch beneath the rings')
        if cue < 4 or cue == 4 and not show:
            return heading, tr('어느 뿌리 밑이 밝아지나요?', 'Which root is getting brighter?')
        if cue == 5:
            return heading, tr('고리는 그대로, 휘는 자리만 이동', 'Fixed roots, moving bend')
        return heading, tr('밝을수록 더 깊게 휘어요', 'A brighter spot bends the blade more')
    if cue <= 11:
        if t <= 60:
            return (tr('통째로 밀면?', 'Slide the whole blade'),
                    tr('뿌리까지 40 cm 이동', 'Even the root moved 40 cm') if t == 60 and show
                    else tr('바닥 핀과 뿌리를 비교하세요', 'Compare the root with the pin'))
        if t < 120 or cue == 9 and not show:
            return (tr('잎끝은 같은 자리에', 'The tip stays in place'),
                    tr('다섯 점 사이에 네 마디', 'Five dots mark four sections') if cue == 8 and show
                    else tr('뿌리를 바닥 핀으로 되돌려요', 'Bring the root back to its pin'))
        return (tr('뿌리는 제자리에', 'Root pinned in place'),
                tr('뿌리 0  ·  중간 10  ·  끝 40 cm', 'Root 0  ·  Middle 10  ·  Tip 40 cm'))
    if cue <= 16:
        heading, middle = guide.captions(row, lang)
        if cue <= 13:
            middle = (tr('물결이 옆으로 가나요?', 'Does the wave travel sideways?') if cue == 13
                      else tr('모두 함께 움직여요', 'All blades move together'))
        return heading, middle
    if cue <= 24:
        if cue in (17, 18):
            return (tr('두 고리 사이', 'Between the rings'),
                    tr('뿌리에서 뿌리까지 2 m', '2 m from root to root') if cue == 18 and number
                    else tr('두 뿌리를 찾아보세요', 'Find the two roots'))
        if cue in (23, 24):
            return tr('같은 거리 2 m', 'Same gap of 2 m'), tr('가장 깊이 휜 순간의 차이', 'Time between peaks')
        heading, middle = guide.captions(row, lang)
        if cue == 21 and not number:
            return tr('같은 거리 2 m', 'Same gap of 2 m'), tr('앞서 1초  ·  속력을 바꾸면?', 'Last gap 1 s. Change the speed?')
        if cue == 19 and not number:
            heading = tr('같은 두 고리', 'The same two rings')
        if not number and cue in (20, 22):
            middle = tr('오른쪽은 언제 가장 깊이 휠까요?', 'When does the right blade peak?')
        return heading, middle
    if cue <= 29:
        heading = tr('한 화면을 그릴 때', 'Drawing one frame')
        if cue == 26:
            return heading, (tr('9열 × 8줄 = 72포기', '9 × 8 = 72 blades') if number
                             else tr('아래 칸을 세어 보세요', 'Count the dots below'))
        if cue == 27:
            return heading, (tr('한쪽에 5개씩, 한 잎에 점 10개', '5 per side, 10 points per blade') if number
                             else tr('잎 하나를 확대하면?', 'Zoom in on one blade'))
        if cue == 29 and number:
            return tr('CPU가 다시 보낸 위치', 'Positions resent by CPU'), tr('72 × 10 = 720개', '72 × 10 = 720 positions')
        return heading, tr('CPU가 점 위치를 매번 보낸다면?', 'What if the CPU resends every point?')
    if cue <= 33:
        if cue == 30:
            return tr('같은 풀밭', 'The same field'), tr('처음 모양을 한 번만 보내요', 'Send the base shape once')
        if cue == 31 or cue == 32 and not show:
            return tr('그리는 순간에', 'While drawing'), tr('GPU가 점을 옮기면?', 'What if the GPU moves each point?')
        if cue == 33 and number:
            return tr('CPU가 다시 보낸 위치', 'Positions resent by CPU'), tr('앞서 720개  ·  지금 0개', 'Before 720  ·  Now 0')
        return tr('정점 셰이더', 'Vertex shader'), tr('GPU가 바람에 맞춰 점을 옮겨요', 'The GPU moves points with the wind')
    if cue <= 36:
        if cue == 34:
            return (tr('한 구역', 'One patch'), tr('8 × 8 = 64포기', '8 × 8 = 64 blades') if number
                    else tr('한 줄에 여덟 포기', 'Eight blades per row'))
        if cue == 35:
            return (tr('네 구역으로 늘리면?', 'Now try four patches'),
                    tr('64포기 × 4 = 256포기', '64 × 4 = 256 blades') if number
                    else tr('같은 넓이의 구역 네 곳', 'Four equal patches'))
        return tr('왜 나눌까요?', 'Why split the field?'), tr('가까운 A·B  ·  먼 C·D', 'Near A and B  ·  Far C and D')
    if cue <= 39:
        count = row['segments'][2]
        heading = tr(f'먼 C·D만  ·  잎마다 {count}마디', f'Far C and D  ·  {count} section' + ('s' if count != 1 else ''))
        if cue == 37:
            return heading, tr('256포기  ·  삼각형 2,048개', '256 blades  ·  2,048 triangles')
        if cue == 38 and not show:
            heading = tr('먼 곳의 두 구역', 'The two far patches')
        if cue == 39 and number:
            near, far = sum(row['perGroup'][:2]), sum(row['perGroup'][2:])
            total = f'{near:,} + {far:,} = {near+far:,}'
            return tr('삼각형  ·  가까운 곳 + 먼 곳', 'Triangles  ·  Near + far'), total
        return heading, tr('포기 수는 256개 그대로', 'Still 256 blades')
    if cue <= 43:
        heading, middle = guide.captions(row, lang)
        if cue == 41:
            heading = tr('D 경계가 일부 걸쳐요', 'Part of D is still in view')
        if cue == 42 and not show:
            middle = tr('D를 계속 그릴까요?', 'Keep drawing D?')
        return heading, middle
    if cue == 44:
        if not show:
            return tr('큰 무늬부터', 'Start with a broad wave'), tr('앞줄의 잎끝을 보세요', 'Watch the tips in front')
        return tr('잔무늬를 더해요', 'Layer in a fine ripple'), tr('아래는 뿌리마다 읽은 밝기', 'Each square shows root brightness')
    if cue == 45:
        return tr('작은 떨림', 'A finer flutter'), tr('고리와 잎끝을 비교해요', 'Compare the ring with the tip')
    if cue <= 47:
        return guide.captions(row, lang)
    # Keep the question across the one-tick turnaround. Only the measured
    # pointer disappears at tick 60, then reappears pointing left.
    if cue <= 49 or not show:
        return (tr('다시 두 고리로', 'Back to the two rings'),
                tr('띠를 되돌리면 어느 쪽부터 휠까요?', 'Reverse the band. Which peaks first?')
                if cue != 48 or show else tr('왼쪽에서 오른쪽으로', 'Left to right'))
    return (tr('오른쪽이 먼저', 'Right peaked first'),
            tr('이제 왼쪽도 가장 깊이 휘어요', 'Now the left blade peaks') if t == 120
            else tr('같은 속력으로 오른쪽에서 왼쪽으로', 'Same speed, now right to left'))


def captions(row, lang='ko', *, cue, reached, tick=None, value_reached=None):
    return _text(requested(row, cue, tick), lang, cue, reached, value_reached)


def edge_distance(row):
    """Signed metres to the left frustum plane at D's last swept-box corner."""
    camera = row['top']
    box = row['areaBoxes'][18:24]
    tangent = camera['tanX']
    corners = product(*zip(box[:3], box[3:], strict=True))
    distances = [x + tangent*z for x, _, z in (score.local_point(camera, p) for p in corners)]
    distance = max(distances) / hypot(1, tangent)
    require(bool(row['submit'][3]) == (distance >= -1e-8), 'D no longer exits on the left')
    return distance


def _edge(d, row, lang):
    """Magnify +/- 50 cm at the edge. Arrows beyond that range are off-scale."""
    delta = edge_distance(row)
    x = 540 + round(540 * max(-.5, min(.5, delta)))
    d.rounded_rectangle((145, 12, 935, 168), radius=18, fill=INK)
    names = ('밖', '시야 경계', '안') if lang == 'ko' else ('Out', 'View edge', 'In')
    for u, name in zip((267, 540, 813), names):
        caption(d, (u, 48), name, 39, PAPER, 245)
    d.line((270, 117, 810, 117), fill='#48657c', width=7)
    d.line((540, 83, 540, 149), fill=PAPER, width=5)
    color = PINK if row['submit'][3] else '#aabac5'
    # The right edge of the D block is the actual extremum. A thin overlap
    # at tick 24 is still visible against the white line in this inset.
    d.rectangle((x-80, 91, x, 143), fill=color)
    caption(d, (x-40, 116), 'D', 38, INK, 65)
    if abs(delta) > .5:
        sign = 1 if delta > 0 else -1
        u = x if sign == 1 else x-80
        guide.arrow(d, (u+6*sign, 117), (u+37*sign, 117), color)


def _measurements(d, row, marks, lang, cue, reached):
    """Draw in 1080-square coordinates before the unchanged v3 framing."""
    s, t = row['shot'], row['tick']
    if s in ('D1', 'D3'):
        if s == 'D3':
            for j, cam in enumerate((row['top'], row['bottom'])):
                ring(d, score.project(cam, [4., 0., 0.], j), 20)
        if s == 'D1' or row['phaseIndex'] == 2:
            index = max(range(3), key=row['probeBrightness'].__getitem__)
            for j, cam in enumerate((row['top'], row['bottom'])):
                ring(d, score.project(cam, [row['probeX'][index], 0., 0.], j), 30, PAPER)
    elif s == 'D2' and (cue == 8 and reached or cue >= 9):
        pts = marks[1]['marks'][0]['pixels']
        for i, (a, b) in enumerate(zip(pts, pts[1:]), 1):
            y = (a[1]+b[1])/2
            d.line((740, a[1]-5, 740, b[1]+5), fill=MINT, width=6)
            d.line((726, a[1], 754, a[1]), fill=PAPER, width=4)
            caption(d, (793, y), str(i), 42, MINT, 64)
        d.line((726, pts[-1][1], 754, pts[-1][1]), fill=PAPER, width=4)
        if cue == 11:
            d.line(pts, fill=MINT, width=5)
            for point in pts:
                ring(d, point, 12, PAPER)
    elif cue in (23, 24):
        # A separate comparison chart replaces only the lower reading pane.
        # Neither the elapsed clock nor the source action is run a second time.
        d.rectangle((0, 540, 1079, 1079), fill=INK)
        for y, speed, ticks, ink in ((690, 2, 60, GOLD), (918, 4, 30, MINT)):
            label = f'{speed} m/s'
            seconds = f'{ticks/model.HZ:g}' + ('초' if lang == 'ko' else ' s')
            caption(d, (142, y), label, 47, PAPER, 215)
            d.rectangle((277, y-22, 757, y+22), fill='#29445e')
            d.rectangle((277, y-22, 277+8*ticks, y+22), fill=ink)
            caption(d, (897, y), seconds, 50, ink, 204)
    elif s == 'D10':
        _edge(d, row, lang)
    elif s == 'D11' and cue == 45:
        # Emphasize a measured tip paired with the single highlighted root.
        ring(d, marks[0]['marks'][0]['pixels'][-1], 23, PAPER)
    elif s == 'D12':
        ring(d, score.project(row['top'], row['poleXYZ'][-3:]), 14, MINT)
        if cue == 46:
            caption(d, (280, 87), '깃대' if lang == 'ko' else 'Pole', 42, MINT, 180, True)
            caption(d, (774, 100), '끝' if lang == 'ko' else 'Tip', 42, GOLD, 160, True)


def panel(rgb, row, trace, lang='ko', *, frame, cue, reached, tick=None, value_reached=None):
    """Frame is the actual PNG number, not the index into report['reuse']."""
    require(rgb.mode == 'RGB' and rgb.size == (1080, 1080), 'Expected native RGB camera pair')
    require(type(frame) is int and frame >= 0 and isinstance(trace, dict)
            and type(trace.get('frame')) is int and frame == trace['frame'], 'Wrong native frame')
    actual = requested(row, cue, tick)
    equivalent(actual, model.packet(trace['shot'], trace['tick']))
    marks = trace['panels']
    guide.match(actual, marks)
    heading, middle = _text(actual, lang, cue, reached, value_reached)
    mid = rgb.copy()
    pen = ImageDraw.Draw(mid)
    if actual['field']:
        guide._field(mid, pen, rgb, actual, marks[0], lang)
    else:
        guide._lanes(pen, actual, marks, lang)
    if cue == 17 or cue == 18 and not (reached and value_reached is not False):
        # Wait for the spoken distance, keeping both roots in view.
        box = (0, 989, 1080, 1080)
        mid.paste(rgb.crop(box), box)
    elif cue == 26 or cue == 27 and not reached:
        box = (896, 602, 1049, 970)
        mid.paste(rgb.crop(box), box)
    _measurements(pen, actual, marks, lang, cue, reached)
    tile = Image.new('RGB', (984, 984), INK)
    for y in (0, 540):
        view = mid.crop((0, y, 1080, y+540))
        tile.paste(view.resize((864, 432), Image.Resampling.LANCZOS), (60, 60 if y == 0 else 552))
    d = ImageDraw.Draw(tile)
    caption(d, (157, 29), '자체 모형' if lang == 'ko' else 'Our model', 34, MINT, 210)
    caption(d, (605, 29), heading, 35, GOLD, 650)
    caption(d, (492, 522), middle, 36, PAPER, 864)
    return tile
