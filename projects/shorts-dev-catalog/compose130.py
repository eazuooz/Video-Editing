"""One #130 v3 frame, with readers supplied by the verified media job.

    editor = Composer(job, rows, unity=read_unity, game=read_game)
    stack = editor.pair(n)                 # RGB 1080x2160 for paired103_bt709
    clean = stack.crop((0,0,1080,1920))
    subbed = cut.captioned(stack)
    # Alternatively editor.frame(n, captioned=False/True) for a single output.

job and rows are the first two values of clock130.build(). n is global and
zero-based. The constructor resolves the Unity catalogue once. The caller
verifies each PNG's file SHA and each silent source image against the frame
log, and supplies these callbacks returning RGB PIL images, not paths:
    read_unity(pilot_index, expected_png_sha)       -> raw 1080 square
    read_game(window, index_in_window, source_pts) -> [420,0,1080,1080] square
PTS are integers at 1/15360. Read pair() once if the decoder only goes forward.
No playback, decoding, encoding, approval, or evidence writes here.
"""
from bisect import bisect_right
import json

from PIL import Image

import catalog_edit as cut
import clock130 as clock
import frames130
import guide130

TITLE = ('카운터 스트라이크 2에서','벽 뒤로 숨고도 맞은 것 같은 이유는?')
# A stable pointer for the comparison, changing when attention moves to a
# different part or a different question. The two track labels stay separate.
PROMPTS = {
    1:'밝은 문틈을 보세요', 2:'상대는 언제 시야에서 사라질까요?',
    3:'불빛 하나를 두 줄에 그려 볼게요', 4:'위아래가 같은 순간을 보여 줄까요?',
    6:'실험에 쓰는 시계는 어떻게 갈까요?', 7:'새 위치가 매번 올까요?',
    8:'신호가 오는 동안에도 불빛은 움직여요',
    9:'새 위치가 올 때만 움직인다면?', 10:'위쪽 불빛이 멈춘 횟수를 세어 보세요',
    12:'조금 더 기다리면 뭐가 좋을까요?', 13:'두 위치 사이를 이어 봐요',
    14:'이번에는 아래쪽 불빛을 보세요',
    15:'두 위치 사이에도 불빛을 그리려면?', 16:'세 칸 중 첫 칸은 어디일까요?',
    18:'위쪽 불빛 한가운데를 누르면?', 19:'누른 순간의 두 번호를 비교해 보세요',
    21:'내가 누른 점은 언제 도착할까요?', 22:'위는 그대로 두고 아래만 보세요',
    24:'점과 불빛 중심이 얼마나 떨어졌죠?', 25:'불빛 너비와 비교해 보세요',
    26:'가운데를 눌렀는데 왜 빗나갔죠?',
    27:'내가 본 위치를 다시 찾을 수 있을까요?', 28:'위쪽 번호를 거꾸로 따라가 보세요',
    30:'저장한 위치로 다시 확인하면?', 32:'지금 위치까지 되돌렸을까요?',
    33:'복도 모서리 옆의 사람을 보세요', 34:'숨는 쪽에선 어떻게 보일까요?',
    35:'실험에 벽 하나만 더하면?', 36:'아래쪽 불빛은 몇 번에 사라지죠?',
    38:'불빛이 숨은 다음에 신호가 왔어요', 39:'판정할 때는 어느 순간을 볼까요?',
    40:'숨고도 맞은 것 같은 이유가 보이죠?',
    41:'아래쪽 신호만 늦어진다면?', 42:'아래쪽은 다음 위치가 아직 없어요',
    44:'멈춘 화면을 보고 눌렀다면?', 45:'어느 번호를 꺼내야 할까요?',
    47:'옛날 위치는 언제까지 남을까요?', 49:'신호가 더 늦어지면?',
    50:'남아 있는 가장 오래된 번호는?', 52:'내가 본 번호가 남아 있나요?',
    53:'기록만 남으면 늘 맞을까요?', 54:'두 점 사이에서 방향을 틀면?',
    56:'흰 점은 불빛 안에 있나요?', 57:'위아래의 왼쪽 끝을 비교해 보세요',
    59:'작은 담 옆에서 상대가 보이죠?', 60:'이 화면에 서버의 시계도 보일까요?',
}
BREAKS = {25:'구십 센티미터,'}
REACTIONS = {2:'puzzled',11:'puzzled',26:'puzzled',31:'relief',40:'realize',52:'puzzled'}
PANEL = (48,396,1032,1380)  # 113 v3 leaves 6 px before the approved cat.
TILE = (0,1920,1080,2160)
CLEAN = (0,0,1080,1920)


def label(cue):
    i = cue['id']
    prompt = PROMPTS[max(j for j in PROMPTS if j<=i)]
    return cut.label(TITLE,prompt,cue['ko'],BREAKS.get(i),REACTIONS.get(i))


def _validate(job, rows):
    """Check the edit against the locked words, measured poses and allowed cuts."""
    source = frames130.PLAN.read_bytes()
    if not (clock.digest(source)==frames130.PIN==clock.PLAN==job['plan'] and job['n']==130
            and job['localReviewOnly'] is True and job['sourceAudio'] is False
            and job['fps']==60 and job['rate']==48000 and job['paddingSamples']==0
            and job['frames']==clock.frame(job['samples48']) and job['gate']['acceptedRaw'] is True
            and job['gate']['listened'] is True and job['gate']['holds']==[]):
        raise ValueError('Expected the locked #130 local timeline')
    plan = json.loads(source)
    if ' '.join(TITLE)!=plan['title'].split(' #',1)[0]:
        raise ValueError('Header changed')
    data = ''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode()
    if clock.digest(data)!=job['scoreSha'] or len(rows)!=job['poseCount']:
        raise ValueError('Changed pose order')
    cursor = 0
    for line,c in zip(plan['lines'],job['cues'],strict=True):
        if (any(c[k]!=v for k,v in line.items()) or c['start']!=cursor
                or not cursor<=c['captionStart']<c['captionEnd']<=cursor+c['count']
                or c['captionStart']!=clock.frame(c['start48'])
                or c['captionEnd']!=clock.frame(c['end48'])):
            raise ValueError(f'Unexpected text or frame at {line["id"]}')
        if c['shot'].startswith('D'):
            if 'sourcePts' in c:
                raise ValueError('Game frame substituted for a lesson')
            for j,v,t in zip(range(c['count']),c['views'],c['clockFrames'],strict=True):
                name,slot,idx = v
                if (name!=c['shot'] or slot!=j or type(idx)!=int or not 0<=idx<len(rows)
                        or rows[idx]!=clock.score.pose(c['id'],t)):
                    raise ValueError('Pose does not match caption and local tick')
        cursor += c['count']
    if cursor!=job['frames']:
        raise ValueError('Incomplete frame coverage')
    games = [s for s in job['shots'] if s['shot'].startswith('G')]
    if [s['shot'] for s in games]!=['G1','G2','G3']:
        raise ValueError('Wrong game shots')
    for shot in games:
        name = shot['shot']
        block = [c for c in job['cues'] if c['shot']==name]
        expected,copy = dict(shot),[dict(c) for c in block]
        clock.game(expected,plan['sourceSlots'][name],plan['gameShots'][name],copy)
        if (expected!=shot or copy!=block or shot['start']!=block[0]['start']
                or shot['count']!=sum(c['count'] for c in block)):
            raise ValueError('Wrong game source, PTS or shot timing')
    return {s['shot']:s for s in games}


class Composer:
    def __init__(self, job, rows, *, unity, game):
        self._games = _validate(job,rows)
        self._matches = frames130.resolve(rows)
        if len(self._matches)!=len(rows):
            raise ValueError('Incomplete pilot mapping')
        self._rows,self._unity,self._game = rows,unity,game
        self._cues = job['cues']
        self._starts = [c['start'] for c in self._cues]
        self._total = job['frames']
        self._current = None

    def _panel(self, c, n):
        j = n-c['start']
        if c['shot'] in self._games:
            s = self._games[c['shot']]
            image = self._game(s['window'],s['sourceFirst']+n-s['start'],c['sourcePts'][j])
        else:
            idx = c['views'][j][2]
            image = self._unity(*self._matches[idx])
        if image.mode!='RGB' or image.size!=(1080,1080):
            raise ValueError('Supply an uncropped RGB 1080 square')
        if c['shot'] not in self._games:
            image = guide130.panel(image,self._rows[idx])
        return image.resize((984,984),Image.Resampling.LANCZOS)

    def pair(self, n):
        """RGB 1080x2160 with a separate 240-pixel caption tile at the bottom."""
        if type(n)!=int or not 0<=n<self._total:
            raise ValueError('Frame out of range')
        c = self._cues[bisect_right(self._starts,n)-1]
        if self._current!=c['id']:
            self._base = label(c)
            self._current = c['id']
        result = self._base.copy()
        if not c['captionStart']<=n<c['captionEnd']:
            result.paste('black',TILE)
        result.paste(self._panel(c,n),PANEL)
        return result

    def frame(self, n, *, captioned=True):
        """RGB 1080x1920 with the guide in both variants, KO subtitle when active."""
        if type(captioned)!=bool:
            raise ValueError('Choose a captioned or clean frame')
        stack = self.pair(n)
        return cut.captioned(stack) if captioned else stack.crop(CLEAN)
