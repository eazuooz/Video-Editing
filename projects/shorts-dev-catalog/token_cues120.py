"""Word-gated native poses and two guide lines for episode 120.

Use resolve() before looking up either camera in prep120's bindings. Supply
the words reached in this cue, in order, from the verified Korean readback.
Ticks are animation progress only. Neither captions nor audio are timed here.
"""
from functools import lru_cache

import prep120
import revision120 as guide
import score120 as score


@lru_cache(1)
def _lesson():
    return prep120.load(prep120.P / 'drafts/120-lesson-v3.json', prep120.DRAFT)['lines']


def marks(i):
    """Ordered (phrase, tick) pairs. The last phrase of 68 changes text only."""
    if type(i) is not int or i not in score.VIEWS:
        raise ValueError('Expected a demonstration cue')
    line = _lesson()[i-1]
    sequence = [*line.get('earlier', ()), (line['spokenKo'], line['tick']), *line.get('later', ())]
    if i == 68:
        sequence.append(('열세 번째엔', 60))
    return tuple((word, t) for word, t in sequence)


def _pose(i, tick, sequence, count):
    # These changes already exist in the first native pose. Hold the previous
    # result until its replacement is spoken, even with a fast picture clock.
    if not count and i in (40, 62, 63):
        return i-1, 29 if i == 40 else 60
    lo = sequence[count-1][1] if count else 0
    hi = _lesson()[i-1].get('endTick', 60)
    if count < len(sequence):
        hi = min(hi, max(lo, sequence[count][1]-1))
    return i, max(lo, min(hi, tick))


def _words(s, count, lang):
    i, t = s['id'], s['tick']
    top, bottom = guide.labels(s, lang)

    def tr(ko, en):
        return ko if lang == 'ko' else en

    if i in (8, 34, 42, 47) and any(
            p['kind'] == 'token' and p['tint'] == score.DIM for p in s['items']):
        top = tr('패를 섞는 중이에요', 'Shuffling the tokens')
        if i in (42, 47):
            bottom = tr('윗줄 →    아랫줄 ←', 'Top row →    Bottom row ←')
    elif i == 11:
        if t < 30:
            return (tr('3번을 다시 넣어요', 'Returning the 3'),
                    tr('윗줄에 6개', 'Six tokens on top'))
        bottom = tr('윗줄에 7개', 'Seven tokens on top')
    elif i == 12:
        top = tr('다음에도 3번이 나올 확률은?', 'Chance of another 3?')
        bottom = tr('일곱 패 중 하나  ·  1/7', 'One of seven  ·  1 in 7') if count else tr(
            '모두 다시 넣었어요', 'All seven are back')
    elif i in (13, 14) or (i == 15 and not count):
        bottom = tr('다시 넣고 뽑으면 확률이 바뀔까요?', 'Do earlier misses change the odds?')
    elif i == 19 or (i == 20 and not count):
        top = tr('양끝 노란 점은 빼고 세어요', 'Count only the dots between the two 1s')
    elif i == 24:
        top = tr('한 번 이상  ·  계산값 70.43%', 'At least once  ·  70.43%') if count else tr(
            '한 번이라도 생길 확률은?', 'What are the odds of at least one run?')
        bottom = tr('1,000번 중 31번 이상 연속 실패', '31 or more misses in a row in 1,000 draws')
    elif i == 25:
        first = score.start(i, t/60)+1
        top = tr('가능한 시작점 970곳', '970 possible starts') if count else tr(
            '자의 시작점을 옮겨 봐요', 'Move the start of the ruler')
        bottom = tr(f'구간 예시  ·  {first}~{first+30}번째', f'Sample window  ·  Draws {first} to {first+30}')
    elif i == 33:
        top = tr('마지막으로 뽑은 패는 1번', 'Last draw  ·  1') if count else tr(
            '마지막 패를 꺼내요', 'Draw the last token')
    elif i in (45, 67) or (i in (46, 68) and not count):
        a, b = (sum(p['kind'] == 'bar' and p['group'] == side for p in s['items']) for side in (0, 1))
        top = tr('두 막대는 빼고 세어요', 'Count only the pieces between the bars')
        bottom = tr(f'윗줄 {a}개  +  아랫줄 {b}개', f'{a} above  +  {b} below')
    elif i == 50 or (i == 51 and not count):
        top, bottom = tr('직접 정한 치명타 규칙', 'Our critical hit rule'), tr(
            '백 칸 중 몇 칸일까요?', 'How many squares out of 100?')
    elif i == 52 and not count:
        top = tr('한 번 빗나가면?', 'After one miss?')
    elif i == 53 and count < 2:
        top = tr('한 번 빗나간 뒤 19%', 'After one miss  ·  19%')
    elif i in (55, 56):
        top = tr('성공까지 평균 약 3.78번', 'About 3.78 tries per hit') if i == 56 or count else tr(
            '한 번 성공하려면 평균 몇 번?', 'How many tries per hit on average?')
        if i == 55 or not count:
            bottom = tr('다음 한 번 10%  ·  장기 평균은?', 'Next try 10%  ·  Long-run rate?')
    elif i == 58 and not count:
        top = tr('두 규칙으로 한 번씩 시도해요', 'One try under each rule')
    elif 60 <= i <= 65:
        bottom = tr('첫 성공 뒤 두 번 더 성공할 확률', 'Two more hits after a hit')
        if i == 60 and not count:
            top = tr('왼쪽은 매번 26.44%', 'Fixed on the left  ·  26.44%')
        elif i == 61:
            top = tr('고정 6.99%  ·  오른쪽은 성공 뒤 초기화', 'Fixed 6.99%  ·  Right resets on a hit')
        elif i == 62:
            top = tr('오른쪽은 성공 뒤 다시 10%', 'After a hit  ·  Back to 10% on the right')
        elif i == 63 or (i == 64 and not count):
            top = tr('오른쪽은 10% × 10%', 'Right  ·  10% × 10%')
        elif i >= 64:
            bottom = tr('고정 6.99%  ·  직접 만든 규칙 1%', 'Fixed 6.99%  ·  Our rule 1%')
            top = tr('첫 성공 뒤 두 번 더 성공할 확률', 'Two more hits after a hit')
            if i == 65 and count:
                top = tr('두 번 더 성공할 확률은 고정의 약 1/7', 'Two more hits  ·  About 1/7 as likely')
    elif i == 68:
        top = tr('막대 사이에 많아야 12개', 'At most 12 pieces between bars')
        if count == 2:
            bottom = tr('늦어도 13번째에는 막대가 나와요', 'A bar by draw 13')
    return top, bottom


def resolve(i, tick, arrived=(), lang='ko'):
    """Return (native cue, native tick, (upper, lower)) for the two original panels."""
    sequence = marks(i)
    if lang not in ('ko', 'en') or type(tick) is not int or not 0 <= tick <= 60:
        raise ValueError('Expected ko/en and progress 0..60')
    if not isinstance(arrived, (list, tuple)) or tuple(arrived) != tuple(
            word for word, _ in sequence[:len(arrived)]):
        raise ValueError('Expected ordered whole phrases from this cue')
    j, t = _pose(i, tick, sequence, len(arrived))
    reached = len(arrived) if j == i else len(marks(j))
    labels = _words(score.scene(j, t, 0), reached, lang)
    for label in labels:
        guide.dimensions(label)
    return j, t, labels
