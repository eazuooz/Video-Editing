"""Teaching marks for selected paired van panels. All inputs are existing poses."""
import math

from PIL import ImageDraw

import guide100 as base
from axle100 import Van
from score100 import pose


VIEWS = {3, 10, 11, 17, 18, 19, 23, 24, 39}
# Lower camera in VanLab100.Suspension, after the 864 x 432 panel resize.
SCALE = 864 / 6.2
FRONT = 1
YELLOW = '#ffce56'


def bank_speed(row):
    # The two front mounts share the lift and pitch terms. Their vertical
    # velocity difference is track width times the signed roll rate.
    left, right = row['up'][:2]
    return math.degrees((right-left)/(2*Van.half_width))


def roll_reading(row):
    angle = base.measure(math.degrees(row['bank']), '°')
    speed = abs(bank_speed(row))
    rate = base.measure(speed, '°/초', 2 if speed < 1 else 1)
    return f'기울기  {angle}   ·   변화 속도  {rate}'


def travel_labels(row):
    # Round the turn counter once. The same displayed hundredths drive the
    # no-slip distance. Actual travel is measured independently in D19.
    turns = round(row['spin']/math.tau*100)
    top = '둘레 2 m  ×  '+base.measure(turns/100, '바퀴', 2)
    predicted = 2*turns
    length = base.measure(predicted/100, ' m', 2)
    if row['view'] != 19:
        return top, '미끄러지지 않으면  '+length
    actual = round(row['travel']*100)
    line = '예상 '+length+'  ·  실제 '+base.measure(actual/100, ' m', 2)
    if row['id'] == 34:
        line += '  ·  차이 '+base.measure((predicted-actual)/100, ' m', 2)
    return top, line


def grip_labels(row):
    angle = math.degrees(row['angle'])
    peak = angle == 8
    # Never round either side of the peak into the peak. At 7.983... degrees
    # the model is already above 99.9%, but has not reached its maximum.
    places = 2 if not peak and round(angle, 1) == 8 else 1
    heading = '두 방향의 차이  '+base.measure(angle, '°', places)
    percent = 100*row['lateral']
    if peak:
        reading = '100%'
    elif percent > 99.9:
        reading = '99.9% 초과'
    else:
        reading = base.measure(percent, '%', 1 if round(percent) == 100 else 0)
    return heading, '이 모형에서 옆으로 미는 힘  '+reading


def ray_progress(row):
    # Same clamped travel as VanLab100.LerpPoint.
    return 0. if row['id'] == 5 else min(1., 1.45*row['tick']/60)


def labels(row):
    i, v = row['id'], row['view']
    if v == 3:
        if i == 5:
            return '휠 콜라이더의 원리', '노란 점 아래의 앞바퀴를 보세요'
        line = '노란 선이 바퀴 중심을 지나가요' if ray_progress(row)<1 else '노란 점이 바닥에 닿았어요'
        return '앞바퀴 중심을 지나 아래로', line
    if v == 10:
        if i == 18:
            return base.labels(row)
        # The last sample almost crosses zero with considerable roll speed.
        top = '수평을 지나는 순간' if row['tick'] == 60 else '턱을 지나도 출렁여요'
        return top, roll_reading(row)
    if v == 11:
        top = '댐퍼를 더한 차'
        if i == 20:
            return top, '스프링 옆 세로 막대가 댐퍼예요'
        if i == 22:
            return top, roll_reading(row)
        speed, force = row['up'][FRONT], row['damper'][FRONT]
        if row['tick'] == 0:
            return top, '오른쪽 앞 스프링 옆을 보세요'
        # The long second part includes another response to the rear axle.
        # Avoid a rapidly changing caption when forces shrink to a few pixels.
        if row['tick'] > 22:
            return top, '댐퍼의 힘은 움직임과 반대예요'
        top = '빨간색은 댐퍼의 힘'
        if speed > 0 and force < 0:
            return top, '오른쪽 앞이 올라갈 때  ·  댐퍼 힘은 아래로'
        if speed < 0 and force > 0:
            return top, '오른쪽 앞이 내려갈 때  ·  댐퍼 힘은 위로'
        return top, '오른쪽 앞 스프링 옆을 보세요'
    if v in (17, 18, 19):
        return travel_labels(row)
    if v in (23, 24):
        return grip_labels(row)
    if v == 39:
        if i == 67:
            return '바닥까지 거리를 잰 네 곳', '아래는 지붕 위 두 점이에요'
        angle = base.measure(math.degrees(row['bank']), '°')
        return '오른쪽 앞바퀴가 턱을 밟으면', f'기울기  {angle}   ·   두 점 사이 거리는 그대로'
    return base.labels(row)


def front_pixel(x, height):
    return round(492+x*SCALE), round(768+(1.1-height)*SCALE)


def contact(row):
    # The lower diagram magnifies vertical displacement fourfold. Its tyre
    # hides the last half metre of the drawn line, including the end marker.
    x = 1.30
    upper = 1.9+4*(row['lift']+.78*row['bank']+1.30*row['pitch'])
    floor = 4*row['road'][FRONT]
    h = upper + (floor-upper)*ray_progress(row)
    return front_pixel(x, floor+.5), front_pixel(x, h)


def draw_contact(draw, row):
    (x, start), (_, end) = contact(row)
    if end < start:
        return
    for y in range(start, end, 17):
        draw.line((x, y, x, min(y+10, end)), fill=YELLOW, width=6)
    r = 14 if ray_progress(row) == 1 else 10
    draw.ellipse((x-r, end-r, x+r, end+r), fill=YELLOW, outline=base.ink, width=3)


def draw_dampers(draw):
    # Identify the two initially motionless damper rods. The actual force
    # arrows are rendered by Unity and keep their measured length and sign.
    for side in (-1, 1):
        x, y = front_pixel(side*1.3-.43, 1.12+.49)
        _, end = front_pixel(side*1.3-.43, 1.12-.49)
        draw.line((x, y, x, end), fill=base.blue, width=6)
        for cap in (y, end):
            draw.line((x-9, cap, x+9, cap), fill=base.blue, width=5)


def draw_probes(draw, row):
    # Separate top-view legend in the empty left margin of the rear camera.
    # FL, FR, BL, BR use exactly the four sampled road heights.
    draw.rounded_rectangle((77, 106, 250, 446), radius=18, fill=base.ink)
    base.put(draw, (164, 138), '앞', base.text, 32, 90)
    base.put(draw, (164, 411), '뒤', base.text, 32, 90)
    draw.rectangle((116, 195, 212, 355), outline='#587493', width=5)
    for index, height in enumerate(row['road']):
        x, y = 116+96*(index % 2), 195+160*(index//2)
        colour = YELLOW if index == FRONT else base.blue
        draw.ellipse((x-14, y-14, x+14, y+14), fill=colour, outline=base.ink, width=3)
        if height > 0:
            draw.ellipse((x-22, y-22, x+22, y+22), outline=YELLOW, width=5)
            draw.line((x-24, y+29, x+24, y+29), fill=YELLOW, width=6)


def panel(rgb, i, tick):
    canvas = base.panel(rgb, i, tick)
    row = pose(i, tick)
    if row['view'] not in VIEWS:
        return canvas
    draw = ImageDraw.Draw(canvas)
    old_top, old_bottom = base.labels(row)
    top, bottom = labels(row)
    if top != old_top:
        draw.rectangle((281, 0, 983, 59), fill=base.ink)
        base.put(draw, (620, 29), top, base.gold, 35, 676)
    if bottom != old_bottom:
        draw.rectangle((0, 492, 983, 551), fill=base.ink)
        base.put(draw, (492, 522), bottom, base.text, 35, 864)
    if i == 6:
        draw_contact(draw, row)
    if i == 20:
        draw_dampers(draw)
    if row['view'] == 39:
        draw_probes(draw, row)
    return canvas
