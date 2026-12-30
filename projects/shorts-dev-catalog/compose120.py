"""Tetris Effect #120. Two simultaneous Unity cameras and silent G1a/G2b.

The guarded assembly owns the reader and calls Composer(job, game=reader).
Only Native.read opens a Unity image. A shared image never determines copy
or timing. Both come from the requested cue and its complete spoken words.
"""
from bisect import bisect_right
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

import bind120 as binding
import catalog_edit as cut
import clock120 as clock
import game120 as game
import guide120 as art
import inspect_pairs
import prep120 as states
import score120 as score
from scene_windows import digest, require
from series import D, P, W, sha

PLAN = clock.PLAN
PILOT = '707cf44b01669440b322a21a317daefcceca7e76b3486ffdb445b88fe0d7d1ee'
NATIVE = 'e390c265da84315aecebe430bd8c267e38407a81163e4c70457b28ef18782c70'
Q = binding.Q
NEW = W/'token120-517564e5f9f8e124'
AUDIT = Q/(NEW.name+'-native-audit.json')
SOURCES = {
    **clock.SOURCES,
    'clock120.py':'402d33a2b691d020db6e5518e0abc87533799e901360f2a42463820a07fd2aa8',
    'inspect_pairs.py':'44e439281ab61f1f60749254b10aca75d4dd27efcbe0816c6eeba2849ceade8e',
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'TokenRack120.cs.txt':'2538a57432f84c6bcddf9b30e6df91fdc9ea48bc9778028a9a7aa9edd96d2857',
    'TokenLab120.cs.txt':'836e1991124f1b13f652796ac3f66dd09595586aa506b2c32151eb4ca85e757f',
}
PANEL = (48,396,1032,1380)
TILE = (0,1920,1080,2160)
CLEAN = (0,0,1080,1920)
TITLE = ('테트리스 이펙트에서 긴 막대는','얼마나 늦게 나올 수 있을까?')
BREAKS = {54:'이번엔 떴죠?',60:'왼쪽은 고정 확률을 곱해',68:'많아야 열두 개예요.'}
REACTIONS = {1:'puzzled',3:'puzzled',10:'realize',13:'puzzled',20:'realize',24:'realize',
             27:'puzzled',33:'relief',36:'puzzled',39:'puzzled',46:'realize',49:'puzzled',
             54:'realize',59:'puzzled',64:'realize',68:'relief'}


def prompts(plan):
    result = {e['shot']:'우리 실험 · '+e['question'] for e in plan['experiments']}
    result.update(G1='실제 게임 · 왼쪽 한 칸 틈을 보세요',G2='실제 게임 · 판 위의 조각이 바뀌어요',
                  D5='우리 실험 · 두 막대 사이는 몇 칸일까?',D8='우리 실험 · 마지막에 뭐가 남을까?',
                  D15='우리 실험 · 연속 성공도 같을까?')
    return result


def layout(plan):
    require(plan['title'].split(' #')[0]==' '.join(TITLE),'Check the Tetris Effect title')
    questions = prompts(plan)
    widths = [cut.font(s).getlength(t) for s,t in zip((60,51),TITLE,strict=True)]
    longest = max(cut.font(41).getlength(x) for x in questions.values())
    require(len(questions)==19 and max(*widths,longest)<=884,'Check heading width')
    captions = {}
    for row in plan['lines']:
        i = row['id']
        lines,size,w = cut.subtitle_lines(row['ko'],BREAKS.get(i))
        require(' '.join(lines)==row['ko'] and size==49 and w<=419 and row['shot'] in questions
                and (len(lines)==1 or lines[0]==BREAKS.get(i)),f'Check caption {i}')
        captions[i] = lines
    return widths,longest,captions


def _validate(job):
    plan = clock.takes_plan()
    require(type(job['samples48']) is type(job['frames']) is int and job['paddingSamples']==0
            and not job['humanApproved'] and not job['videoComplete'] and job['rate']==48000
            and job['gate']['voice']==job['voice'] and job['gate']['audit']==job['audit'],
            'Expected the reviewed local clock')
    # Includes exact 16/17 ms source PTS, whole phrases and the secondary events.
    clock._coverage(job,plan)
    for c in job['cues']:
        require(c.get('sourceAudio',False) is False and c['end48']<=job['samples48'],
                'Unexpected source audio or overrun')
    return plan


@dataclass(frozen=True)
class Native:
    folder: Path
    serial: int
    digest: str
    pose: tuple

    def read(self):
        rgb,pin = inspect_pairs.read_frame(self.folder,self.serial)
        require(pin==self.digest,'Changed token capture')
        return rgb


def _doc(path,pin):
    return game._read(binding.local(path,D),pin)


def _bank(name,folder,report,poses):
    require(report['capture']==folder.as_posix() and not report['flags'] and
            len(poses)==len(report['frames'])==len(report['checks'])==report['inputs']['count']
            and sha(binding.local(folder/'trace.jsonl',D))==report['trace'],
            'Changed native bank '+name)
    bank = {}
    for j,((i,t),check) in enumerate(zip(poses,report['checks'],strict=True)):
        require((check['frame'],check['id'],check['tick'],check['view'])==(j,i,t,score.VIEWS[i])
                and len(check['panels'])==2 and all(not p['pixels']['inspect'] for p in check['panels']),
                f'Wrong paired exposure {name}/{j}')
        bank[name,j] = Native(folder,j,report['frames'][f'{j:05}.png'],(i,t))
    return bank


def resolve():
    """Bind all usable cue positions without opening video, audio or PNGs."""
    require(__debug__ and all(sha(binding.local(P/k,P))==v for k,v in {**cut.SHARED,**SOURCES}.items()),
            'Changed Tetris Effect compositor inputs')
    plan = game._read(binding.PLAN,PLAN)
    trial = game._read(binding.TRIAL,SOURCES['trials/120.json'])
    proof = _doc(binding.PILOT,PILOT)
    link = _doc(binding.LINK,trial['sha256'])
    pilot = _doc(binding.RAW,proof['rawPilot']['sha256'])
    extra = _doc(AUDIT,NATIVE)
    spec = extra['inputs']
    require(proof['n']==extra['n']==120 and trial['pilotSha']==PILOT
            and proof['planSha']==link['inputs']['plan']==trial['plan']==PLAN
            and proof['lessonSha']==plan['story']==spec['draft']==states.DRAFT
            and proof['rawPilot']==link['diagnostics'] and spec['pilot']==proof['rawPilot']['sha256']
            and proof['guide']==link['guide']==SOURCES['trials/120-guide-review-v2.json']
            and link['frames']==pilot['frames'] and link['trace']==pilot['trace']
            and all(k in proof['experiments'] for k in (f'D{i}' for i in range(1,18)))
            and extra['ok'] and extra['traceCompared'] and extra['pilotHashesChecked']
            and extra['localReviewOnly'] and extra['verifier']==SOURCES['inspect_pairs.py']
            and extra['sourceGeometry']==pilot['sourceGeometry'] and extra['missingOffset']==0
            and spec['count']==extra['count']==extra['newStates']==746 and digest(spec)[:16]==NEW.name[-16:],
            'Unverified lesson, pilot or supplemental capture')
    require(all(sha(binding.local(P/k,P))==v for k,v in {**spec['source'],**extra['verifierSources']}.items())
            and sha(art.FONT)==pilot['inputs']['font']
            and all(sha(binding.local(NEW.with_suffix(ext),D))==v for ext,v in spec['settings'].items())
            and all(sha(binding.local(NEW/k,D))==v for k,v in {**spec['checks'],'done.txt':extra['done']}.items())
            and sha(binding.local(states.W.with_suffix('.txt'),D))==pilot['inputs']['settings']
            and sha(binding.local(states.W.with_suffix('.jsonl'),D))==pilot['inputs']['score']
            and sha(binding.local(states.W/'mesh.json',D))==pilot['mesh'],'Changed native evidence')
    attempt,child,exit_doc = [_doc(Q/(NEW.name+'-'+k+'.json'),extra[k]) for k in ('attempt','child','exit')]
    require(attempt==spec and child['launch']==extra['attempt'] and exit_doc['child']==extra['child']
            and exit_doc['trace']==extra['trace'] and exit_doc['exitCode']==0
            and exit_doc['pilotImagesVerified']==232 and exit_doc['count']==746,'Wrong capture receipts')
    bank = _bank('pilot',states.W,pilot,list(score.pilot()))
    known = {}
    for slot,src in bank.items():
        pair = [score.scene(*src.pose,side) for side in (0,1)]
        first = known.setdefault(states.pose_key(pair),slot[1])
        require(bank['pilot',first].digest==src.digest,'Inconsistent equivalent poses')
    grid = states.coverage(plan,known)
    require(digest(grid['bindings'])==spec['route'] and grid['usableTicks']==3812
            and grid['reusablePilotStates']==112 and grid['missingStates']==746,
            'Changed token routing')
    bank.update(_bank('missing',NEW,extra,grid['toFilm']))
    routes = {(i,t):slot for i,slots in grid['bindings'].items() for t,slot in enumerate(slots)}
    require(len(set(routes.values()))==858 and set(routes.values())<=bank.keys()
            and (39,30) not in routes,'Unverified pose or early reveal')
    return routes,bank


def panel(rgb,words):
    """Same 27px native margins as guide120.panel. Resize once, at production size."""
    require(rgb.mode=='RGB' and rgb.size==(1080,1080) and len(words)==2,'Expected paired token views')
    tile = Image.new('RGB',(1080,1080),art.INK)
    draw = ImageDraw.Draw(tile)
    face = art.font(43)
    for j,line in enumerate(words):
        y = 540*j
        l,t,r,b = draw.textbbox((0,0),line,font=face)
        require(r-l<=1020 and b-t<=53,'Token label overflow')
        draw.text((round(540-(l+r)/2),round(y+27-(t+b)/2)),line,fill=art.MINT if j else art.GOLD,font=face)
        tile.paste(rgb.crop((0,y+27,1080,y+513)),(0,y+54))
    return tile.resize((984,984),Image.Resampling.LANCZOS)


class Composer:
    def __init__(self,job,*,game):
        plan = _validate(job)
        self.metrics = layout(plan)
        self._prompts = prompts(plan)
        self._routes,self._bank = resolve()
        self._game = game
        self._cues = deepcopy(job['cues'])
        self._starts = [c['start'] for c in self._cues]
        self._total = job['frames']
        self._current = self._tile_key = self._last = None

    def _panel(self,c,n):
        if c['shot'].startswith('G'):
            rgb = self._game(c['shot'],c['sourcePts'][n-c['start']])
            require(rgb.mode=='RGB' and rgb.size==(1080,1080),'Expected Tetris Effect viewport')
            return rgb.resize((984,984),Image.Resampling.LANCZOS)
        i,t,words = clock.motion.resolve(c,n)
        slot = self._routes[i,t]
        # Cue 68 changes its guide on the same native tick. A byte-only key
        # would also lose hidden token identity while the trays are flipping.
        if self._last!=slot:
            self._rgb = self._bank[slot].read()
            self._last = slot
        if self._tile_key!=(slot,words):
            self._tile = panel(self._rgb,words)
            self._tile_key = slot,words
        return self._tile

    def pair(self,n):
        require(type(n) is int and 0<=n<self._total,'Frame out of range')
        c = self._cues[bisect_right(self._starts,n)-1]
        i = c['id']
        if self._current!=i:
            self._base = cut.label(TITLE,self._prompts[c['shot']],c['ko'],BREAKS.get(i),REACTIONS.get(i))
            self._current = i
        out = self._base.copy()
        if not c['captionStart']<=n<c['captionEnd']:
            out.paste('black',TILE)
        out.paste(self._panel(c,n),PANEL)
        return out

    def frame(self,n,*,captioned=True):
        require(type(captioned) is bool,'Choose captioned or clean')
        stack = self.pair(n)
        return cut.captioned(stack) if captioned else stack.crop(CLEAN)
