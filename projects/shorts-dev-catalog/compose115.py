"""Noita #115, v3. Consume a measured clock without changing its timebase.

Composer(job, game=read_game).pair(n) returns a 1080x2160 paired RGB stack.
The caller verifies the silent game stream and returns a 1080 square, using
read_game(shot, source_pts) with the plan's viewport and timebase 1/15360.
Native traces, poses and original frame numbers remain together. No writes.
"""
from bisect import bisect_right
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

import catalog_edit as cut
import labels115 as labels
import poses115
from prep115 import D, P, Q, document, require, sha, signature


PLAN = '55445a2900a1406bba4dff5a9134e69bfe8acddc53649c2459a4ddf36f6e3076'
SHEETS = '622f9d228a064e1d427ca3beeb167e2008a777b1ad51c598783eab4e8e50d52c'
SOURCES = {
    'catalog_edit.py': '443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'labels115.py': '025fca5bab618ecf6af6efadf4350acfd2582442b639e65355ba1bbb7ff7aba5',
    'poses115.py': 'a7f340bcb718a63f9b0b86fc05c998446eb0804586715950b3fabba957ed5a3b',
    'score115.py': '679a094d7428b20367e9f509291488f5b6d5b7e1baa3ec39cc1d263731c7b48d',
    'drop115.py': '6a96ae0a11cb5937d38b1c9d9dd39f515afabd4472de4b1f46d69332f4549c47',
}
TITLE = ('노이타는 가만히 쌓인', '가루까지 매번 계산할까?')
PROMPTS = {
    1: '발판에 쌓인 붉은 가루를 보세요',
    3: '모래시계의 문을 빼면 어떻게 될까요?',
    5: '이 모형에서 무엇을 놓쳤을까요?',
    6: '한 알이 갈 수 있는 곳을 찾아봐요',
    8: '바로 밑이 막혔다면?',
    9: '왼쪽에 빈칸 하나가 보이죠?',
    11: '같은 자리에 물을 놓으면?',
    12: '같은 구멍을 지나면 모양도 같을까요?',
    14: '위에 남은 알이 있나요?',
    15: '이번엔 물이 놓인 줄을 보세요',
    16: '한 번 훑을 때 몇 칸이나 갈까요?',
    19: '다음 줄에 있는 알은 어느 알이죠?',
    20: '훑는 방향만 바꿔 봐요',
    23: '방향을 그대로 두고 해결하려면?',
    25: '점이 있는 알을 다시 만나면?',
    26: '섬광 아래로 떨어지는 불똥을 보세요',
    27: '움직이지 않는 곳은 어떻게 할까요?',
    28: '처음 모형의 받침부터 볼게요',
    30: '다음 차례에 살펴볼 칸이 있나요?',
    31: '문만 빼고 목록을 그대로 두면?',
    34: '모래를 건드리지 않고 떨어뜨리려면?',
    37: '어디까지 다시 보면 될까요?',
    39: '양쪽에서 살펴보는 칸 수를 비교해요',
    41: '첫 차례에 내려간 거리는 같을까요?',
    42: '떠난 곳과 도착한 곳 주변을 보세요',
    43: '두 범위가 겹치면 몇 칸이 될까요?',
    44: '다음에 살펴볼 곳도 움직일까요?',
    46: '비탈에서 모양이 바뀌는 곳을 보세요',
}
BREAKS = {14: '밑이 막히면', 42: '떠난 자리와 도착한 자리', 43: '겹친 칸은 한 번만 세면', 46: '노이타도 구역마다'}
REACTIONS = {2: 'puzzled', 5: 'puzzled', 15: 'realize', 19: 'realize',
             27: 'puzzled', 33: 'realize', 36: 'relief', 47: 'relief'}
PANEL = (48, 396, 1032, 1380)
TILE = (0, 1920, 1080, 2160)
CLEAN = (0, 0, 1080, 1920)


def label(cue):
    i = cue['id']
    prompt = PROMPTS[max(j for j in PROMPTS if j <= i)]
    return cut.label(TITLE, prompt, cue['ko'], BREAKS.get(i), REACTIONS.get(i))


def layout(plan):
    """Font metrics only. Keep the v3 type sizes, without auto-shrinking."""
    require(' '.join(TITLE) == plan['title'].split(' #', 1)[0], 'Title changed')
    widths = [cut.font(size).getlength(text) for size, text in zip((60, 51), TITLE, strict=True)]
    prompts = [cut.font(41).getlength(text) for text in PROMPTS.values()]
    require(max(widths + prompts) <= 884, 'Heading too wide')
    subtitles = {}
    for line in plan['lines']:
        i = line['id']
        rows, size, half = cut.subtitle_lines(line['ko'], BREAKS.get(i))
        require(size == 49 and half <= 419 and ' '.join(rows) == line['ko'] and
                (len(rows) == 1 or rows[0] == BREAKS.get(i)), f'Check caption {i}')
        subtitles[i] = rows
    return widths, max(prompts), subtitles


def _validate(job):
    plan, pin = document(P/'plans/115.json')
    gate = job['gate']
    require(job['n'] == 115 and job['plan'] == PLAN == pin and job['fps'] == 60 and
            job.get('rate', 48000) == 48000 and job.get('paddingSamples', 0) == 0 and
            job['localReviewOnly'] is True and job['sourceAudio'] is False and
            gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds'] == [] and
            type(job['samples48']) is int and job['frames'] == (job['samples48']+799)//800,
            'Expected the locked 115 local timeline')
    cursor = prior_end = 0
    games = {s: [] for s in plan['gameShots']}
    for line, c in zip(plan['lines'], job['cues'], strict=True):
        i, shot = line['id'], line['shot']
        first, last = c['captionStart'], c['captionEnd']
        require(all(c[k] == v for k, v in line.items()) and
                all(type(c[k]) is int for k in ('id', 'start', 'count', 'captionStart',
                                                'captionEnd', 'start48', 'end48')) and
                prior_end <= c['start48'] < c['end48'] <= job['samples48'] and
                first == (c['start48']+799)//800 and last == (c['end48']+799)//800 and
                c['start'] == cursor and cursor <= first < last <= cursor+c['count'],
                f'Changed words or timing at {i}')
        if shot in games:
            pts = c['sourcePts']
            require('clockFrames' not in c and len(pts) == c['count'] and
                    all(type(t) is int for t in pts), f'Expected game frames at {i}')
            games[shot].extend(pts)
        else:
            ticks, anchor = c['clockFrames'], c['anchorFrame']
            require('sourcePts' not in c and type(anchor) is int and first <= anchor < last and
                    len(ticks) == c['count'] and all(type(t) is int and 0 <= t <= 60 for t in ticks)
                    and ticks == sorted(ticks) and ticks[anchor-cursor] == labels.ANCHORS[i][1],
                    f'Check measured demonstration anchor {i}')
            if i in (14, 15, 18, 21, 24, 25, 35, 45):
                require(ticks.index(labels.ANCHORS[i][1]) == anchor-cursor,
                        f'Premature native landmark at {i}')
            value = c.get('valueFrame')
            require(value is None or (i in (39, 40) and type(value) is int and anchor <= value < last),
                    f'Check count reveal at {i}')
        cursor += c['count']
        prior_end = c['end48']
    require(cursor == job['frames'], 'Incomplete visual coverage')
    for shot, pts in games.items():
        window, = plan['gameShots'][shot]['cuts']
        require(pts[0] in window['pts'] and pts[-1] in window['pts'] and
                pts == list(range(pts[0], pts[0]+256*len(pts), 256)), f'Check source clock {shot}')
    return plan


@dataclass(frozen=True)
class Native:
    path: Path
    digest: str
    frame: int
    pose: dict
    trace: object

    def read(self):
        require(self.path.resolve() == D.resolve()/self.path.relative_to(D), 'Unexpected PNG path')
        raw = self.path.read_bytes()
        require(sha256(raw).hexdigest() == self.digest, f'Changed native frame {self.path.name}')
        with Image.open(BytesIO(raw), formats=['PNG']) as im:
            require(im.size == (1080, 1080) and im.mode == 'RGB' and im.n_frames == 1, 'Native format')
            return im.copy()


def _bank(check, stride):
    folder = Path(check['capture'])
    path = folder/'trace.jsonl'
    require(path.resolve() == D.resolve()/path.relative_to(D), 'Unexpected trace path')
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == check['trace'], 'Changed Unity trace')
    rows = [json.loads(line) for line in raw.splitlines()]
    require(not check['flags'] and len(rows) == stride*len(check['checks']) == stride*len(check['frames']),
            'Incomplete bank')
    result = []
    for i, sample in enumerate(check['checks']):
        filename = f'{i:05}.png'
        traces = rows[i*stride:(i+1)*stride]
        require(sample['frame'] == i and all(r['frame'] == i for r in traces), 'Reordered trace')
        result.append(Native(folder/filename, check['frames'][filename], i, sample['pose'],
                             traces[0] if stride == 1 else traces))
    return result


def resolve():
    """Rebuild the approved route from the two pilot banks and two additional banks."""
    review, pin = document(P/'trials/115-native-sheet-review-v1.json')
    pilot, pilot_pin = document(Q/'pilot.json')
    require(pin == SHEETS and review['pilotSha'] == pilot_pin and
            review['planSha'] == pilot['planSha'] == PLAN, 'Changed native evidence')
    for file, expected in {**SOURCES, **cut.SHARED, **review['sourcePins']}.items():
        require(sha(P/file) == expected, 'Changed guide or layout '+file)
    result = {}
    for bank in review['banks']:
        check, digest = document(Q/bank['check'])
        name, cfg = check['bank'], check['inputs']
        require(digest == bank['sha256'] and check['trace'] == bank['traceSha'] and
                cfg['plan'] == PLAN and all(check[k] is True for k in
                    ('ok', 'traceCompared', 'allNewPngChecked', 'pilotHashesChecked', 'verifiedChildExited')),
                'Unverified capture')
        original, digest = document(Q/(poses115.BANKS[name]+'-check.json'))
        require(digest == cfg['pilot'] and original['trace'] == cfg['trace'], 'Changed pilot')
        old, new = _bank(original, cfg['stride']), _bank(check, cfg['stride'])
        requests = [(cue, model, int(shot[1:])) for shot, demo in pilot['experiments'].items()
                    if (shot == 'D12') == (name == 'drop115')
                    for cue, model in zip(demo['cues'], demo['modelIds'], strict=True)]
        source = [dict(pose=f.pose, pngSha=f.digest) for f in old]
        table = poses115.cover(name, source, requests)
        require(source == cfg['reuse'] and table['poses'] == [f.pose for f in new] and
                signature(table['route']) == cfg['routing'], 'Changed teaching clock')
        for cue, route in table['route'].items():
            result[int(cue)] = [(old if kind == 'pilot' else new)[slot] for kind, slot in route]
    require(result.keys() == labels.ANCHORS.keys(), 'Missing demonstration')
    return result


class Composer:
    def __init__(self, job, *, game):
        plan = _validate(job)
        self._native = resolve()
        self.metrics = layout(plan)
        self._game = game
        self._cues = deepcopy(job['cues'])
        self._starts = [c['start'] for c in self._cues]
        self._total = job['frames']
        self._current = self._last = None

    def _panel(self, c, n):
        j = n-c['start']
        if c['shot'].startswith('G'):
            image = self._game(c['shot'], c['sourcePts'][j])
            require(image.mode == 'RGB' and image.size == (1080, 1080), 'Expected a 1080 square RGB viewport')
            return image.resize((984, 984), Image.Resampling.LANCZOS)
        tick = c['clockFrames'][j]
        sample = self._native[c['id']][tick]
        if sample is not self._last:
            self._rgb = sample.read()
            self._last = sample
        value = c.get('valueFrame')
        return labels.panel(self._rgb, sample.pose, sample.trace, frame=sample.frame, cue=c['id'],
                            tick=tick, reached=n >= c['anchorFrame'],
                            value_reached=None if value is None else n >= value)

    def pair(self, n):
        """One global, zero-based frame with a separate caption tile."""
        require(type(n) is int and 0 <= n < self._total, 'Frame out of range')
        cue = self._cues[bisect_right(self._starts, n)-1]
        if self._current != cue['id']:
            self._base = label(cue)
            self._current = cue['id']
        result = self._base.copy()
        if not cue['captionStart'] <= n < cue['captionEnd']:
            result.paste('black', TILE)
        result.paste(self._panel(cue, n), PANEL)
        return result

    def frame(self, n, *, captioned=True):
        require(type(captioned) is bool, 'Choose a captioned or clean frame')
        stack = self.pair(n)
        return cut.captioned(stack) if captioned else stack.crop(CLEAN)
