"""Ghost of Tsushima #116. One centered v3 frame from a measured local timeline.

Composer(job, game=read_game).pair(n) -> 1080x2160 RGB for the paired encoder.
read_game(shot, source_pts) returns the verified [520,0,1080,1080] RGB viewport
of the silent source at 1/15360 s per PTS. The caller verifies the game and
speech inputs. The native reader checks the actual PNG before decoding.
The only retained pixels belong to this Composer instance. No disk cache.
"""
from bisect import bisect_right
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image

import catalog_edit as cut
import check_capture116 as audit
from checks116 import require
import labels116 as labels

P = Path(__file__).resolve().parent
Q = cut.Q/'116'
PLAN = 'b84c7685588ae2187b50345578d2fe6aed9de74e4073a74d2ed9fe04e6686b8f'
SHEETS = 'c7b1358e20370ecf716b8d17866db076492f10ab69b976b4d9f6d9a8f603c849'
PILOT = '335c9e03346b87e95e6f2585e1ea917c18133e454928da7918186e0585062c39'
REPORT = '99121a17e5b1cc6c97afbde6e53846787afb272c7faee161dd2fc098c5d08f66'
SOURCES = {
    'catalog_edit.py': '443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'labels116.py': '1c51f2204e8f88a694a17de4c0dda0436803f053c3d04f1add4182629275c319',
    'guide116.py': 'af22fc9ddc204c4f0cfaab50bbf4ea077d1388c88877cda7d322cfbd2dde6b20',
    'check_capture116.py': 'fcdf91ac31711f7a22be3537635b107e4d9a43457274157e5fcbd22cd1892d9d',
}
TITLE = ('고스트 오브 쓰시마', '풀밭에 파도가 치는 이유')
PROMPTS = {
    1: '실제 게임 · 바위 아래 흰 이삭을 보세요',
    2: '밝은 띠가 지나가면 어디가 휠까요?',
    5: '노란 고리도 옆으로 움직이나요?',
    6: '풀잎을 통째로 밀면 생기는 문제',
    8: '뿌리를 바닥에 붙여 두려면?',
    10: '잎의 중간과 끝을 비교해 보세요',
    12: '다 같이 흔들리면 물결이 될까요?',
    14: '저마다 다른 박자로 흔들리면?',
    16: '이번엔 왼쪽 끝에서 시작해요',
    17: '두 포기가 얼마나 떨어져 있나요?',
    19: '가장 깊이 휘는 순간을 재 볼게요',
    21: '띠의 속력만 바꾸면?',
    23: '두 결과를 나란히 볼까요?',
    25: '실제 게임 · 왼쪽 숲 아래 흰 풀을 보세요',
    26: '이 풀밭의 점은 모두 몇 개일까요?',
    28: '매번 새 위치를 다 보내야 할까요?',
    30: '같은 모양을 그리는 또 다른 방법',
    33: '두 화면에서 다시 보낸 점은 몇 개죠?',
    34: '여러 포기를 한 구역으로 묶어 봐요',
    36: '구역을 나누면 뭐가 좋을까요?',
    37: '멀리 있는 풀도 네 마디가 필요할까요?',
    39: '풀은 그대로인데 무엇이 줄었죠?',
    40: '왼쪽 D 구역과 시야 경계를 보세요',
    42: '구역을 통째로 빼도 되는 순간은?',
    44: '제작진이 겹친 두 무늬를 시험해 봐요',
    45: '앞쪽 잎끝의 작은 움직임이 보이나요?',
    46: '풀과 깃발이 같은 바람을 받으면?',
    48: '이번엔 어느 쪽이 먼저 휠까요?',
    51: '실제 게임 · 물결이 보이나요?',
}
PREVIEW = '실제 게임 · 다음은 밝은 띠 시연'
BREAKS = {31: '그릴 때 그래픽 카드가', 38: '먼 두 구역만', 41: '구역의 경계가',
          44: '게임 제작진은 큰 무늬에', 50: '이번엔 오른쪽이 먼저', 51: '이렇게 차례로 휘면'}
REACTIONS = {1:'puzzled', 7:'puzzled', 11:'realize', 16:'realize', 21:'puzzled',
             33:'relief', 36:'puzzled', 43:'realize', 51:'relief'}
PANEL = (48,396,1032,1380)
TILE = (0,1920,1080,2160)
CLEAN = (0,0,1080,1920)


def label(cue, preview=False):
    i = cue['id']
    prompt = PREVIEW if preview else PROMPTS[max(j for j in PROMPTS if j<=i)]
    return cut.label(TITLE, prompt, cue['ko'], BREAKS.get(i), REACTIONS.get(i))


def layout(plan):
    """Check the short on-screen header and whole Korean line breaks by metrics."""
    require(list(TITLE) == plan['header'], 'Changed v3 header')
    widths = [cut.font(z).getlength(s) for z,s in zip((60,51), TITLE, strict=True)]
    prompts = [cut.font(41).getlength(s) for s in (*PROMPTS.values(),PREVIEW)]
    require(max(widths+prompts) <= 884, 'Check title or question width')
    subtitles = {}
    for cue in plan['lines']:
        i = cue['id']
        lines, size, half = cut.subtitle_lines(cue['ko'], BREAKS.get(i))
        require(' '.join(lines) == cue['ko'] and size == 49 and half <= 419
                and (len(lines) == 1 or lines[0] == BREAKS.get(i)), f'Check caption {i}')
        subtitles[i] = lines
    return widths, max(prompts), subtitles


def _json(path, digest):
    raw = path.read_bytes() if path.is_relative_to(P) else audit.file(path)
    require(sha256(raw).hexdigest() == digest, f'Changed evidence {path.name}')
    return json.loads(raw)


def _game(c, mark, source):
    window, = source['cuts']
    pts = c['sourcePts']
    require('clockFrames' not in c and len(pts) == c['count'] and all(type(t) is int for t in pts)
            and window['viewport'] == [520,0,1080,1080] and window['timeBase'] == [1,15360]
            and c.get('viewport', window['viewport']) == window['viewport']
            and c.get('window', window['window']) == window['window']
            and c.get('sourceSha', source['sha256']) == source['sha256']
            and pts[0] >= window['pts'][0] and pts[-1] <= window['pts'][-1]
            and pts[0] % 256 == 0 and pts == list(range(pts[0], pts[0]+256*len(pts), 256)),
            'Outside the verified continuous game window '+c['shot'])
    lo, hi = mark['wordWindow']
    require(lo*256 <= pts[c['anchorFrame']-c['start']] < hi*256,
            'Missed the observed game action '+c['shot'])


def _demo(c, mark):
    i = c['id']
    ticks = c['clockFrames']
    focus = mark['focusTick']
    run = mark['modelRun'] or [focus,focus+1]
    require('sourcePts' not in c and (mark['phrase'],focus) == labels.ANCHORS[i]
            and len(ticks) == c['count'] and all(type(t) is int and run[0] <= t < run[1] for t in ticks)
            and ticks == sorted(ticks) and ticks[c['anchorFrame']-c['start']] == focus,
            f'Check spoken action and requested model ticks at {i}')
    if i in labels.VALUE_ANCHORS:
        require(type(c.get('valueFrame')) is int and c['anchorFrame'] <= c['valueFrame'] < c['captionEnd'],
                f'Check the number spoken after anchor {i}')
    if i == 50:
        require(ticks[0] == 61 and ticks[-1] == 120, 'Incomplete return after the single D13 turn')


def _validate(job):
    plan = _json(P/'plans/116.json', PLAN)
    gate = job['gate']
    require(job['n'] == 116 and job['plan'] == PLAN and job['fps'] == 60 and
            job.get('rate',48000) == 48000 and job.get('paddingSamples',0) == 0 and
            job['localReviewOnly'] is True and job['sourceAudio'] is False and
            gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds'] == [] and
            type(job['samples48']) is int and type(job['frames']) is int and
            job['frames'] == (job['samples48']+799)//800, 'Expected the reviewed #116 local timeline')
    cursor = prior = 0
    for line, mark, cue in zip(plan['lines'], plan['anchors'], job['cues'], strict=True):
        i, shot = line['id'], line['shot']
        first, last = cue['captionStart'], cue['captionEnd']
        require(all(cue[k] == v for k,v in line.items())
                and all(type(cue[k]) is int for k in ('id','start','count','captionStart','captionEnd',
                                                       'start48','end48','anchorFrame'))
                and cue.get('sourceAudio', False) is False and cue['start'] == cursor
                and prior <= cue['start48'] < cue['end48'] <= job['samples48']
                and (first,last) == ((cue['start48']+799)//800, (cue['end48']+799)//800)
                and cursor <= first <= cue['anchorFrame'] < last <= cursor + cue['count']
                and (i in labels.VALUE_ANCHORS or cue.get('valueFrame') is None),
                f'Changed lesson or measured caption at {i}')
        if shot in plan['gameShots']:
            _game(cue, mark, plan['gameShots'][shot])
        else:
            _demo(cue, mark)
        prior = cue['end48']
        cursor += cue['count']
    require(cursor == job['frames'], 'Gap or duplicate display coverage')
    return plan


@dataclass(frozen=True)
class Native:
    path: Path
    frame: int
    digest: str
    trace: dict

    @property
    def pose(self):
        return labels.model.packet(self.trace['shot'], self.trace['tick'])

    def read(self):
        data = audit.file(self.path)
        require(sha256(data).hexdigest() == self.digest, f'Changed native image {self.path}')
        return Image.fromarray(audit.verify.decode(data))


def resolve():
    """Verify approved inputs and rebuild the shot routes. Defer PNG reads until display."""
    sheets = _json(P/'trials/116-native-sheet-review-v1.json', SHEETS)
    plan = _json(P/'plans/116.json', PLAN)
    pilot = _json(Q/'pilot.json', PILOT)
    report = _json(Path(sheets['report']), REPORT)
    require(sheets['reportSha'] == REPORT and pilot['planSha'] == PLAN and
            sheets['lessonSha'] == pilot['lessonSha'] == plan['story'] == report['lesson'] and
            report['n'] == 116 and report['count'] == len(report['checks']) == 1141 and
            len(report['reuse']) == 42 and report['ticks'] == 1515 and not report['flags'] and
            report['verifier'] == SOURCES['check_capture116.py'] and report['routing'] == audit.ROUTING
            and all(report[k] is True for k in ('ok','traceCompared','verifiedChildExited',
                                                'allNewPngChecked','pilotHashesChecked')), 'Check native audit')
    for pins in (SOURCES, cut.SHARED, report['inputs']['sources']):
        for name, digest in pins.items():
            require(sha256((P/name).read_bytes()).hexdigest() == digest, 'Changed guide or capture '+name)
    folders = {Path(report['capture']).name:report}
    for experiment in pilot['experiments'].values():
        diag = experiment['diagnostics']
        name = diag['path'].removesuffix('-check.json')
        if name not in folders:
            folders[name] = _json(Q/diag['path'], diag['sha256'])
    for name, proof in folders.items():
        folder = cut.W/name
        require(Path(proof['capture']) == folder and not proof['flags'] and
                sha256(audit.file(folder/'trace.jsonl')).hexdigest() == proof['trace'],
                'Wrong capture folder or trace '+name)
    banks = {'new':[], 'pilot':[]}
    for kind, records in (('new',report['checks']),('pilot',report['reuse'])):
        for entry in records:
            name, index = entry['trial'], entry['frame']
            file = f'{index:05d}.png'
            if kind == 'pilot':
                require(folders[name]['frames'][file] == entry['pngSha'] and
                        folders[name]['checks'][index]['panels'] == entry['panels'], 'Changed pilot measurements')
            else:
                require(index == len(banks[kind]) and folders[name] is report, 'Reordered capture')
            banks[kind].append(Native(cut.W/name/file,index,entry['pngSha'],entry))
    routes = {s:[banks[x['source']][x['frame']] for x in row] for s,row in report['bindings'].items()}
    require({s:len(a) for s,a in routes.items()} == {s:t+1 for s,t in labels.model.LAST_TICK.items()},
            'Incomplete demo routes')
    return {i:routes[s] for i,s in labels.SHOTS.items()}


class Composer:
    def __init__(self, job, *, game):
        plan = _validate(job)
        self.metrics = layout(plan)
        self._native = resolve()
        self._game = game
        self._cues = deepcopy(job['cues'])
        self._starts = [c['start'] for c in self._cues]
        self._total = job['frames']
        self._current = self._last = self._tile_key = None

    def _panel(self, c, n):
        j = n-c['start']
        if c['shot'].startswith('G'):
            image = self._game(c['shot'], c['sourcePts'][j])
            require(image.mode == 'RGB' and image.size == (1080,1080), 'Expected the 1080 game viewport')
            return image.resize((984,984), Image.Resampling.LANCZOS)
        tick = c['clockFrames'][j]
        sample = self._native[c['id']][tick]
        if self._last is not sample:
            self._rgb = sample.read()
            self._last = sample
            self._tile_key = None
        reached = n >= c['anchorFrame']
        value = c.get('valueFrame')
        show_number = None if value is None else n >= value
        key = (c['id'],tick,reached,show_number)
        if self._tile_key != key:
            tile = labels.panel(self._rgb, sample.pose, sample.trace, frame=sample.frame,
                                cue=c['id'], tick=tick, reached=reached, value_reached=show_number)
            require(tile.size == (984,984) and tile.mode == 'RGB', 'Wrong native guide')
            self._tile = tile
            self._tile_key = key
        return self._tile

    def pair(self, n):
        require(type(n) is int and 0 <= n < self._total, 'Frame out of range')
        cue = self._cues[bisect_right(self._starts,n)-1]
        # A longer opening still previews the demo by 2 s in the text strip.
        preview = cue['id'] == 1 and cue['count'] >= 180 and n >= 120
        key = (cue['id'], preview)
        if self._current != key:
            self._base = label(cue, preview)
            self._current = key
        result = self._base.copy()
        if not cue['captionStart'] <= n < cue['captionEnd']:
            result.paste('black', TILE)
        result.paste(self._panel(cue,n), PANEL)
        return result

    def frame(self,n,*,captioned=True):
        require(type(captioned) is bool, 'Choose a captioned or clean frame')
        stack = self.pair(n)
        return cut.captioned(stack) if captioned else stack.crop(CLEAN)
