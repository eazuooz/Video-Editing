"""Forza #117, local v3 composition. No scheduling or speech alignment here.

Composer(job, game=reader).pair(n) returns a clean 1080×1920 picture plus
the 240 px subtitle strip. reader(shot, pts) supplies a verified silent RGB
1080 square. Use the G3c viewport for G3. The caller verifies the raw audio,
ASR and game reader. Each cue carries changes (a revision_clock.marker), its
anchorFrame, and either sourcePts or clockFrames. 49/61/62 additionally
need firstChange and firstFrame. The 60 Hz presentation never retimes audio.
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
import exposure_cues117 as words
import guide_gap117 as guides
import prep117_states as states
from scene_windows import require
from series import D, P, sha

Q = states.Q
PLAN = '4c240991fab1c7d6fa0b985243f82559d0feb2adcdae8150f0ff681a7a707c0e'
PILOT = 'c3045bc957e44bb8ccaedba6ca87b43da3fed3af2d8a5874b6e94cc287653fab'
STUDY = '585f98988f17f99ad2acb7257269e639df0fba99a0821aeb5d9e5e8a9a119b90'
REPORT = '9ce3d02536bc8036704f9a922d5179f1c560816b8c5b6e60ab144ea9a3d91736'
SOURCES = {
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'guide_gap117.py':'55940e99b48b8b58e3a13716ca57facaa263c5323662064a285b2061b7c0a0d0',
}
TITLE = ('포르자 호라이즌 5에서', '왜 차는 또렷하고 길은 흐릴까?')
PROMPTS = {
    1:'실제 게임 · 빨간 뒷등을 보세요',
    2:'실제 게임 · 뒷등 바로 밑의 길은요?',
    4:'같은 순간인데 두 점의 모양이 다르죠?',
    6:'날개 끝 노란 점을 따라가 보세요',
    8:'사진과 사진 사이에 얼마나 움직일까요?',
    10:'두 사진에서 점의 중심을 비교해요',
    12:'한 장만 봐도 꼬리가 보이나요?',
    14:'한 장을 찍는 동안 무슨 일이 일어날까요?',
    16:'셔터를 연 시간만큼 따라가 봐요',
    19:'한순간만 그리면 어떻게 보일까요?',
    21:'다음 점은 얼마나 멀리 있을까요?',
    23:'왼쪽과 오른쪽을 번갈아 보세요',
    26:'오른쪽 점 사이의 틈은 어떤가요?',
    29:'실제 게임 · 길 옆 나무를 보세요',
    31:'실제 게임 · 이번엔 차를 보세요',
    32:'모형차에 붙인 별을 따라가요',
    35:'카메라가 차를 따라가면?',
    37:'기둥은 어느 쪽으로 갈까요?',
    38:'화면을 한꺼번에 흐려 볼까요?',
    40:'별의 양 끝을 보세요',
    41:'화면에서 움직인 거리를 재 봐요',
    43:'기둥과 별은 각각 얼마나 움직였죠?',
    45:'같은 순간에 찍은 별 두 개를 비교해요',
    47:'더 자주 그리면 틈도 줄어들까요?',
    49:'다음 점까지의 거리를 비교해요',
    51:'이번에는 두 날개의 속도를 보세요',
    53:'찍는 장수만 같으면 충분할까요?',
    55:'한 장에 남길 흔적의 길이는?',
    57:'셔터가 열려 있는 부분을 보세요',
    60:'장수가 달라지면 흔적은 어떻게 될까요?',
    63:'왼쪽 셔터를 더 빨리 닫으면?',
    66:'기둥과 별을 차례로 보세요',
    69:'흔적을 늘려도 별은 또렷한가요?',
    70:'실제 게임 · 다시 도로를 볼까요?',
    71:'어느 쪽이 더 편하게 보이나요?',
}
POINTER = '실제 게임 · 왼쪽 회색 차도 보이나요?'
PREVIEW = '실제 게임 · 다음은 풍차로 실험해요'
BREAKS = {8:'영화처럼 일 초에', 11:'한 바퀴의 이십사 분의 일,', 16:'셔터를 두 사진 사이',
          35:'카메라가 차와', 49:'일 초에 서른 장 대신', 56:'다음 장까지의 시간을'}
REACTIONS = {1:'puzzled', 5:'puzzled', 13:'realize', 22:'puzzled', 28:'realize',
             31:'puzzled', 40:'puzzled', 46:'relief', 52:'realize', 65:'realize', 69:'relief'}
PANEL = (48,396,1032,1380)
TILE = (0,1920,1080,2160)
CLEAN = (0,0,1080,1920)


def layout(plan):
    require(list(TITLE)==plan['header'],'Changed #117 header')
    widths = [cut.font(size).getlength(s) for size,s in zip((60,51),TITLE,strict=True)]
    longest = max(cut.font(41).getlength(s) for s in (*PROMPTS.values(),POINTER,PREVIEW))
    require(max(*widths,longest)<=884,'Check heading width')
    captions = {}
    for cue in plan['lines']:
        i = cue['id']
        lines,size,half = cut.subtitle_lines(cue['ko'],BREAKS.get(i))
        require(' '.join(lines)==cue['ko'] and size==49 and half<=419
                and (len(lines)==1 or lines[0]==BREAKS.get(i)),f'Check caption {i}')
        captions[i] = lines
    return widths,longest,captions


def label(cue,preview=False,*,pointer=False):
    i = cue['id']
    prompt = POINTER if pointer else PREVIEW if preview else PROMPTS[max(j for j in PROMPTS if j<=i)]
    return cut.label(TITLE,prompt,cue['ko'],BREAKS.get(i),REACTIONS.get(i))


def _json(path,pin):
    raw = guides.binding.local(path,P if path.is_relative_to(P) else D).read_bytes()
    require(sha256(raw).hexdigest()==pin,'Changed evidence '+path.name)
    return json.loads(raw)


def _mark(c,mark,frame,phrase):
    require(isinstance(mark,dict) and type(frame) is int and mark['phrase']==phrase and
            all(type(mark[k]) is int for k in ('start48','end48','frame','firstWord','afterWord')) and
            c['start48']<=mark['start48']<mark['end48']<=c['end48'] and
            c['firstWord']<=mark['firstWord']<mark['afterWord']<=c['afterWord'] and
            len(mark['words'])==mark['afterWord']-mark['firstWord'] and all(mark['words']) and
            frame==mark['frame']==(mark['start48']+799)//800<(mark['end48']+799)//800,
            f"Check whole-word marker at {c['id']}")


def _game(c,source,prior):
    window, = source['cuts']
    anchor, = source['anchors']
    pts = c['sourcePts']
    require('clockFrames' not in c and len(pts)==c['count'] and all(type(t) is int for t in pts)
            and c.get('viewport',window['viewport'])==window['viewport']
            and c.get('window',window['window'])==window['window']
            and c.get('sourceSha',source['sha256'])==source['sha256']
            and window['timeBase']==[1,15360] and window['pts'][0]<=pts[0]<=pts[-1]<=window['pts'][-1]
            and pts[0]%256==0 and pts==list(range(pts[0],pts[-1]+256,256))
            and (prior is None or pts[0]==prior+256),'Discontinuous game window '+c['shot'])
    pos = pts[c['anchorFrame']-c['start']]
    require(c.get('sourceFrame',pos//256)==pos//256,'Changed source frame')
    if c['id']==anchor['id']:
        require(c['changes']['phrase']==anchor['spokenKo'] and pos==anchor['sourcePts'],
                'Missed game event '+c['shot'])
    return pts[-1]


def _demo(c):
    i = c['id']
    ticks = c['clockFrames']
    view = states.score.VIEWS[i]
    require('sourcePts' not in c and len(ticks)==c['count'] and
            all(type(t) is int and 0<=t<=60 for t in ticks) and ticks==sorted(ticks),
            f'Invalid exposure clock at {i}')
    if view in (2,3,4,5,13,14,15):
        return  # Stepped pictures, diagrams and held shutter comparisons.
    if i in (32,33):
        require(ticks[-1]==0,'Keep camera and star fixed until 34')
        return
    end = 40 if i==34 else 59
    expected = min(end,c['count']-1-(c['anchorFrame']-c['start'] if i==51 else 0))
    require(ticks[0]==0 and ticks[-1]==expected and all(b==a+1 or a==b and a in (0,end)
                                                       for a,b in zip(ticks,ticks[1:])),f'Non-native speed at {i}')
    if i==51:
        require(ticks[c['anchorFrame']-c['start']]==0,'Wait for the speed word')


def _validate(job):
    plan = _json(P/'plans/117.json',PLAN)
    terms = words.phrases(plan)
    gate = job['gate']
    require(job['n']==117 and job['plan']==PLAN and job['fps']==60 and job.get('rate',48000)==48000
            and job.get('paddingSamples',0)==0 and job['sourceAudio'] is False and job['localReviewOnly'] is True
            and gate.get('n')==117 and gate.get('plan')==PLAN and gate.get('reviewed')==list(range(1,72))
            and gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds']==[]
            and type(job['samples48']) is int and type(job['frames']) is int
            and job['frames']==(job['samples48']+799)//800,'Expected the reviewed #117 local timeline')
    start = last = 0
    prior = None
    for c,line in zip(job['cues'],plan['lines'],strict=True):
        i = line['id']
        require(all(c[k]==v for k,v in line.items()) and c.get('sourceAudio',False) is False
                and all(type(c[k]) is int for k in ('id','start','count','start48','end48','firstWord',
                                                    'afterWord','captionStart','captionEnd','anchorFrame'))
                and c['start']==start and last<=c['start48']<c['end48']<=job['samples48']
                and (c['captionStart'],c['captionEnd'])==((c['start48']+799)//800,(c['end48']+799)//800)
                and start<=c['captionStart']<=c['anchorFrame']<c['captionEnd']<=start+c['count'],
                f'Edited text or invalid caption at {i}')
        main,first = terms[i]
        _mark(c,c.get('changes'),c['anchorFrame'],main)
        if first:
            _mark(c,c.get('firstChange'),c.get('firstFrame'),first)
            require(c['firstFrame']<c['anchorFrame'] and c['firstChange']['end48']<=c['changes']['start48']
                    and c['firstChange']['afterWord']<=c['changes']['firstWord'],f'Merged rate and result at {i}')
        else:
            require(c.get('firstFrame') is None and c.get('firstChange') is None,'Unexpected rate word')
        if c['shot'] in plan['gameShots']:
            prior = _game(c,plan['gameShots'][c['shot']],prior)
        else:
            _demo(c)
            prior = None
        start += c['count']
        last = c['end48']
    require(start==job['frames'],'Incomplete picture coverage')
    return plan


@dataclass(frozen=True)
class Native:
    path: Path
    digest: str

    def read(self):
        raw = guides.binding.local(self.path,D).read_bytes()
        require(sha256(raw).hexdigest()==self.digest,'Changed native image '+self.path.name)
        with Image.open(BytesIO(raw)) as src:
            require(src.format=='PNG' and src.size==(1080,1080),'Incorrect exposure sensor')
            return src.convert('RGB')


def resolve():
    """Verify both scores and trace identities. Never open the images until requested."""
    plan = _json(P/'plans/117.json',PLAN)
    pilot = _json(Q/'pilot.json',PILOT)
    study = _json(P/'trials/117-model-check-8c15765c68c96eb1.json',STUDY)
    report = _json(D/study['audit'],REPORT)
    model = states.plan()
    raw = _json(states.REPORT,model['inputs']['pilot'])
    cards = _json(guides.PROOF,guides.PROOF_SHA)
    cfg = report['inputs']
    route = json.dumps(model['bindings'],sort_keys=True,separators=(',',':')).encode()
    require(plan['story']==cfg['draft']==pilot['lessonSha']==model['inputs']['draft']
            and pilot['planSha']==cards['inputs']['plan']==PLAN and study['auditSha']==REPORT
            and pilot['rawPilot']['sha256']==cfg['pilot']==model['inputs']['pilot']
            and sha(guides.REVIEW)==guides.REVIEW_SHA and sha(guides.old.FONT)==cards['inputs']['font']
            and report['n']==117 and report['newStates']==report['count']==len(model['toFilm'])==960
            and report['traceRows']==model['traceRows']==1818 and not report['flags']
            and report['ok'] and report['traceCompared'] and report['pilotHashesChecked']
            and cfg['route']==sha256(route).hexdigest() and cfg['settings']['.jsonl']==model['scoreSha256'],
            'Check shutter audit and route')
    for pins in (SOURCES,cut.SHARED,cards['inputs']['sources'],cfg['source'],report['verifierSources'],
                 {'inspect_motion.py':report['verifier']}):
        require(all(sha(P/name)==pin for name,pin in pins.items()),'Changed shutter or composition source')
    folder = Path(report['capture'])
    require(folder==cut.W/'exposure117-v3-8c15765c68c96eb1' and
            all(sha(Q/(folder.name+'-'+k+'.json'))==report[k] for k in ('attempt','child','exit')) and
            all(sha(folder/name)==pin for name,pin in {**cfg['checks'],'done.txt':report['done'],
                                                       'trace.jsonl':report['trace']}.items()) and
            all(sha(folder.with_suffix(k))==pin for k,pin in cfg['settings'].items()),'Changed native trace')
    bank = {}
    for kind,proof,poses in (('pilot',raw,states.POSES),
                             ('missing',report,[states.score.pose(*p) for p in model['toFilm']])):
        require(len(poses)==len(proof['frames'])==len(proof['checks']),'Image inventory changed')
        for j,(pose,check) in enumerate(zip(poses,proof['checks'],strict=True)):
            require(check['frame']==j and all(check[k]==pose[k] for k in ('id','view','tick')),
                    'Native comparison order changed')
            name = f'{j:05}.png'
            bank[kind,j] = Native(Path(proof['capture'])/name,proof['frames'][name])
    return model,bank


class Composer:
    def __init__(self,job,*,game):
        plan = _validate(job)
        self.metrics = layout(plan)
        self._model,self._bank = resolve()
        self._pointer = tuple(x*256 for x in plan['gameShots']['G3']['pointerFrames'])
        self._game = game
        self._cues = deepcopy(job['cues'])
        self._starts = [c['start'] for c in self._cues]
        self._total = job['frames']
        self._current = self._last = self._tile_key = self._wrong = None

    def _panel(self,c,n):
        j = n-c['start']
        if c['shot'].startswith('G'):
            rgb = self._game(c['shot'],c['sourcePts'][j])
            require(rgb.mode=='RGB' and rgb.size==(1080,1080),'Expected 1080 game viewport')
            return rgb.resize((984,984),Image.Resampling.LANCZOS)
        i,t = c['id'],c['clockFrames'][j]
        spoken = n>=c['anchorFrame']
        first = n>=c['firstFrame'] if i in words.FIRST else None
        key = (i,t,spoken,first)
        if self._tile_key!=key:
            state = guides.resolve(self._model,i,t,spoken,first=first)
            if self._last!=state['primary']:
                self._rgb = self._bank[state['primary']].read()
                self._last = state['primary']
            if state['prior'] and self._wrong is None:
                require(state['prior']==('pilot',72),'Unexpected earlier star')
                self._wrong = self._bank[state['prior']].read()
            tile = guides.panel(self._rgb,state['row'],spoken,cue=i,first=first,
                                wrong=self._wrong if state['prior'] else None)
            require(tile.mode=='RGB' and tile.size==(984,984),'Incorrect annotated panel')
            self._tile_key,self._tile = key,tile
        return self._tile

    def pair(self,n):
        require(type(n) is int and 0<=n<self._total,'Frame out of range')
        c = self._cues[bisect_right(self._starts,n)-1]
        preview = c['id']==1 and c['count']>=180 and n>=120
        # Direct attention only within the observed G3c frames. Keep the game pixels clear.
        pointer = (c['id']==70 and n>=c['anchorFrame'] and
                   self._pointer[0]<=c['sourcePts'][n-c['start']]<self._pointer[1])
        key = (c['id'],preview,pointer)
        if self._current!=key:
            self._base = label(c,preview,pointer=pointer)
            self._current = key
        result = self._base.copy()
        if not c['captionStart']<=n<c['captionEnd']:
            result.paste('black',TILE)
        result.paste(self._panel(c,n),PANEL)
        return result

    def frame(self,n,*,captioned=True):
        require(type(captioned) is bool,'Choose a captioned or clean frame')
        stack = self.pair(n)
        return cut.captioned(stack) if captioned else stack.crop(CLEAN)
