"""Noita 115 final guide. Keep the reviewed 984px square and the native clock.

reached is supplied from a measured whole-word onset, never from tick math.
For cues 39 and 40, value_reached can bind the separate number later in each line.
The raw representative's frame, row and trace always travel together.
"""
from PIL import ImageDraw

import drop115
import guide_drop115
import guide115_v2 as guide
import poses115
import score115

# Cue -> (spokenKo, teaching tick at the anchor). Zero means the opening
# phrase. These are drawing controls, not audio timestamps or subtitle edges.
ANCHORS = {
    3: ('모래시계', 0), 4: ('문을', 10), 5: ('떠', 15),
    6: ('한 알', 0), 7: ('떨어지고', 22), 8: ('비스듬히', 26),
    9: ('세 칸', 15), 10: ('꼼짝도', 18), 11: ('옆 칸', 24),
    12: ('네 알', 18), 13: ('네 방울', 12), 14: ('남아요', 48), 15: ('한 줄', 36),
    16: ('위부터', 24), 17: ('한 번', 0), 18: ('다섯 칸', 41), 19: ('같은 알', 20),
    20: ('아래에서', 0), 21: ('지나갔어요', 32), 22: ('한 칸', 10),
    23: ('위에서', 0), 24: ('점을', 36), 25: ('다음에', 32),
    28: ('처음', 0), 29: ('받침', 0), 30: ('목록', 16),
    31: ('문을', 10), 32: ('목록에', 15), 33: ('다시', 15),
    34: ('그대로', 10), 35: ('한 칸만', 25), 36: ('떨어지네요', 22),
    37: ('열릴 때마다', 16), 38: ('주변을', 0), 39: ('왼쪽', 0),
    40: ('오른쪽', 0), 41: ('첫 차례엔', 0), 42: ('떠난 자리', 0),
    43: ('열두 칸', 30), 44: ('따라가죠', 36), 45: ('비어요', 46),
}


def requested(row, cue, tick):
    """Disambiguate D4/D12 and allow holds only on equal draw inputs."""
    if type(cue) is not int or cue not in ANCHORS:
        raise ValueError('Expected a demonstration cue')
    if tick is None:
        tick = row['tick']
    model = drop115 if 12 <= cue <= 15 else score115
    actual = model.pose(cue if cue <= 15 else cue-4, tick)
    if row != model.pose(actual['id'], row['tick']) or poses115.visual_key(row) != poses115.visual_key(actual):
        raise ValueError('Different native clock, cue or draw state')
    return actual


def captions(row, lang='ko', *, cue, reached, tick=None, value_reached=None):
    """One heading plus a centre line or two aligned column labels."""
    row = requested(row, cue, tick)
    if lang not in ('ko', 'en') or type(reached) is not bool:
        raise ValueError('Expected ko/en and a measured onset flag')
    if value_reached is not None and (type(value_reached) is not bool or (value_reached and not reached)):
        raise ValueError('Invalid number reveal')
    number = reached if value_reached is None else value_reached

    def tr(ko, en):
        return ko if lang == 'ko' else en

    if row['view'] == 12:
        header, left, right = drop115.captions(row, lang)
        if cue == 12 and not reached:
            left = tr('모래', 'Sand')
        if cue == 12 or (cue == 13 and not reached):
            right = tr('물', 'Water')
        if cue == 14 and reached and row['turn'] == 8:
            header = tr('여덟 차례 뒤  ·  위에 남은 한 알', 'After eight turns  ·  One grain above')
        if cue == 15 and reached and row['tick'] >= 36:
            header = tr('물 네 방울이 한 줄로', 'Four drops in a row')
        return header, left, right

    heading, middle = guide.captions(row, lang)
    if cue == 5:
        heading = tr('모형에서 생긴 오류', 'A fault in our model')
        middle = tr('문은 열렸는데 왜 떠 있을까요?', 'Why is the grain still up?') if reached else middle
    elif cue == 6:
        heading = tr('한 알 주위만 볼게요', 'Look around one grain')
        middle = tr('바로 아래와 양쪽 대각선', 'Below and both diagonals')
    elif cue == 9:
        middle = tr('왼쪽 옆 칸은 비어 있어요', 'The cell on the left is open')
    elif cue == 11 and not reached:
        middle = tr('같은 자리에서 물은?', 'What happens to water here?')
    elif cue == 23 or (cue == 24 and not reached):
        heading = tr('이번에도 위에서 아래로', 'Top to bottom again')
    elif cue in (39, 40):
        left, right = guide.columns(row, lang)
        if cue == 39 and not number:
            left = tr('전체', 'All')
        if cue == 39 or not number:
            right = tr('문 주변', 'Near gate')
        return heading, left, right
    elif cue == 43 and not reached:
        middle = tr('겹친 칸은 한 번만 세요', 'Count overlapping cells once')
    return heading, middle


def neighbors(pen, board, cue, tick, reached):
    """Point only at empty or blocked cells, never over the original grain."""
    x, y = board['origin']
    x, y, unit = 60+.8*x, 552+.8*y, .8*board['scale']
    cells = [(0, 1), (-1, 1), (1, 1)]
    if cue == 6:
        cells = [cells[min(2, tick//20)]] if reached else []
    elif reached:
        cells.append((-1, 0))
    else:
        cells = []
    for dx, dy in cells:
        u, v = x+dx*unit, y+dy*unit
        r = unit*.43
        pen.rectangle((round(u-r), round(v-r), round(u+r), round(v+r)),
                      outline=guide.GOLD if dy else guide.MINT, width=4)


def panel(rgb, row, trace, lang='ko', *, frame, cue, reached, tick=None, value_reached=None):
    """Return a full RGB 984x984 panel. Supply the original frame and trace.

    Pass tick for the requested clock when the native frame is a retained
    representative. The two labels use the final cue, never the old model ID.
    """
    if type(frame) is not int or frame < 0:
        raise ValueError('Expected native frame')
    names = captions(row, lang, cue=cue, reached=reached, tick=tick, value_reached=value_reached)
    tile = guide_drop115.panel(rgb, row, trace, lang, frame=frame)
    pen = ImageDraw.Draw(tile)
    pen.rectangle((0, 0, 983, 59), fill=guide.DARK)
    pen.rectangle((0, 492, 983, 551), fill=guide.DARK)
    guide.text(pen, 492, 29, names[0], 39, guide.GOLD, 860)
    if len(names) == 2:
        guide.text(pen, 492, 522, names[1], 38, guide.PAPER, 860)
    else:
        focus = int(trace['boards'][0]['water']) if row['view'] == 12 else (cue-39 if reached else -1)
        for j, text in enumerate(names[1:]):
            guide.text(pen, (282, 702)[j], 522, text, 38, guide.MINT if j == focus else guide.PAPER, 395)
    if cue in (6, 9):
        neighbors(pen, trace[1]['boards'][0], cue, row['tick'] if tick is None else tick, reached)
    return tile
