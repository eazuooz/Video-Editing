"""TABS, episode 119. One verified replay and four simultaneous Unity views.

A model position is a lookup, not elapsed speech time. The camera may come
from a different cue with identical physics and lens. Apply the requested
cue's annotation to those pixels, and keep each game PTS unchanged.
"""
from bisect import bisect_right
from copy import deepcopy
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import json

from PIL import Image

import catalog_edit as cut
import game119 as game
import preview_support119 as study
import state_map119 as states
import support119
from scene_windows import digest, require
from series import P, sha

PLAN = study.PLAN
PILOT = '5d86328bcd255818efc28699279648bc4a84f940c6ba61eb89eeafbb81051342'
Q = study.Q
SOURCES = {
    'game119.py': 'd288d10d1e16b3453fdcd7b302cf899f5906dcfa35785b42e101a752f737787f',
    'preview_support119.py': 'f969d30d2f2cf08dbfbe1d70fad73c6e3aaf4beb1f88642eda1cea04b18adcfa',
    'support119.py': '1fefb22fcda7b5e8fa944d34e125f76506d827b242c0000fb6dad4dd4bd708b4',
    'state_map119.py': 'e4c79708f0235be983afe0a5bd661532999a12a3081cae1d9fceb48ebc778f44',
    'trials/119-arm-review-v1.json': 'd7e95d9549502b7c3706c8e4d9f3c940d9038a9c194c4fcd56663241acd4c862',
    'catalog_edit.py': '443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94'
}
STARTS = dict(support119.STARTS,carry=5)
TITLE = ('탭스에서 병사들은 왜','쓰러질 때마다 자세가 다를까?')
BREAKS = {42:'한 단 아래에 받쳐지면서'}
REACTIONS = {1:'puzzled',3:'puzzled',10:'realize',11:'puzzled',19:'relief',
             22:'puzzled',26:'realize',32:'puzzled',37:'realize',42:'realize',
             44:'puzzled',50:'realize',56:'relief',57:'puzzled',62:'realize',67:'relief'}
PANEL = (48,396,1032,1380)
TILE = (0,1920,1080,2160)
CLEAN = (0,0,1080,1920)


def prompts(plan):
    out = {e['shot']:'우리 실험 · '+e['guide']['ko'] for e in plan['experiments']}
    # Do not reveal the technical term before cue 56.
    out.update(D13='우리 실험 · 이 움직임의 이름은?',G1='실제 게임 · 쓰러진 파란 병사를 보세요',
               G2='실제 게임 · 몽둥이가 어디에 있나요?',G3='실제 게임 · 앞쪽 두 병사의 다리를 보세요')
    return out


def layout(plan):
    require(plan['title'].split(' #')[0]==' '.join(TITLE),'Check the TABS title')
    cues = prompts(plan)
    widths = [cut.font(z).getlength(s) for z,s in zip((60,51),TITLE,strict=True)]
    longest = max(cut.font(41).getlength(v) for v in cues.values())
    require(len(cues)==18 and max(*widths,longest)<=884,'Check heading width')
    captions = {}
    for line in plan['lines']:
        i = line['id']
        lines,size,w = cut.subtitle_lines(line['ko'],BREAKS.get(i))
        require(' '.join(lines)==line['ko'] and size==49 and w<=419 and line['shot'] in cues
                and (len(lines)==1 or lines[0]==BREAKS.get(i)),f'Check caption {i}')
        captions[i] = lines
    return widths,longest,captions


def _validate(job):
    import clock119
    plan = json.loads(study.checked(P/'plans/119.json',PLAN))
    game.index(job,plan,game._records(plan))
    last = 0
    for c in job['cues']:
        i = c['id']
        require(last<=c['start48']<c['end48']<=job['samples48'],'Wrong speech order')
        game._word(c)
        if c['shot'].startswith('D'):
            ticks = clock119.ticks(c)
            require(c['clockFrames']==ticks and len(ticks)==c['count'] and ticks==sorted(ticks)
                    and all(type(t) is int and 0<=t<=60 for t in ticks),f'Changed replay {i}')
        else:
            require('clockFrames' not in c,'Model ticks over gameplay')
        last = c['end48']
    return plan


@dataclass(frozen=True)
class Native:
    path: Path
    digest: str
    cameras: list

    def read(self):
        raw = study.checked(self.path,self.digest)
        with Image.open(BytesIO(raw)) as src:
            require(src.format=='PNG' and src.size==(1080,1080),'Wrong Unity comparison size')
            return src.convert('RGB')


def _archive(plan):
    archive = {}
    for trial,stop in states.score.TRIALS.items():
        path = states.BASE/(trial+'.jsonl')
        raw = study.checked(path,plan['inputsSha256'][path.as_posix()])
        meta,*rows = [json.loads(s) for s in raw.splitlines()]
        require(meta['name']==trial and abs(meta['step']-1/120)<1e-7 and rows[-1]['tick']==stop
                and [r['tick'] for r in rows]==list(range(rows[0]['tick'],stop+1)),'Broken trial '+trial)
        archive[trial] = {r['tick']:r for r in rows}
    return archive


def resolve():
    """Verify both native sources and all 3,660 cue positions without opening images."""
    for pins in (SOURCES,cut.SHARED):
        require(all(sha(P/k)==v for k,v in pins.items()),'Changed comparison source')
    def doc(path,pin):
        return json.loads(study.checked(path,pin))
    plan = doc(P/'plans/119.json',PLAN)
    note = doc(P/f'trials/119-model-check-{study.KEY}.json',study.NOTE)
    proof = doc(Q/'pilot.json',PILOT)
    pilot = doc(Q/proof['rawPilot']['path'],proof['rawPilot']['sha256'])
    extra = doc(Q/(study.NEW.name+'-native-audit.json'),note['auditSha'])
    cfg = extra['inputs']
    require(proof['planSha']==PLAN and proof['rawPilot']['sha256']==cfg['pilot'] and cfg==note['inputs']
            and note['physicsFlags']==extra['physicsFlags'] and not extra['solverRerun']
            and extra['ok'] and not extra['flags'] and not pilot['flags']
            and all(sha(P/k)==v for k,v in cfg['source'].items())
            and all(sha(study.NEW.with_suffix(k))==v for k,v in cfg['settings'].items())
            and all(sha(study.NEW/k)==v for k,v in {**cfg['checks'],'done.txt':extra['done']}.items()),
            'Changed TABS model or replay')
    trial = list(states.score.pilot())
    grid = states.cover(STARTS,[dict(pose=r,physicsTick=states.score.resolve(r,STARTS)) for r in trial])
    evidence = plan['guideEvidence']
    require(grid['counts']==evidence['counts'] and grid['scoreSha']==evidence['score']
            and digest(grid['route'])==cfg['route'],'Changed exposure schedule')
    bank = {}
    for name,folder,source,pin,poses in (
            ('pilot',states.PILOT,pilot,pilot['native']['trace.jsonl'],trial),
            ('new',study.NEW,extra,extra['trace'],grid['poses'])):
        cameras = [json.loads(r) for r in study.checked(folder/'trace.jsonl',pin).splitlines()]
        require(source['capture']==folder.as_posix() and len(cameras)==4*len(poses)==4*len(source['frames']),
                'Incomplete native bank')
        for j,(row,check) in enumerate(zip(poses,source['checks'],strict=True)):
            cams = cameras[4*j:4*j+4]
            t = states.physics_tick(row,STARTS)
            states.verify_camera(row,t,j,cams)
            require(check['time']==t and check['frame']==j,'Changed camera time')
            filename = f'{j:05}.png'
            bank[name,j] = Native(folder/filename,source['frames'][filename],cams)
    routes = {}
    for word,items in grid['route'].items():
        i = int(word)
        for k,slot in enumerate(items):
            row,t = states.prep.scheduled(i,k,STARTS)
            orig = bank[slot].cameras[1]
            pose = states.score.pose(orig['id'],orig['tick'])
            require(orig['time']==t and states.visual_key(row,t)==states.visual_key(pose,t),
                    f'Wrong pose {i}/{k}')
            routes[i,k] = slot
    for event in evidence['landmarks']:
        # Exact pilot hits at 9 and 52 have additional serials for identical pixels.
        slots = [routes[event['id'],k] for k in event['positions']]
        witness = tuple(event['source'])
        require(witness in slots and all(bank[s].digest==bank[witness].digest and
                bank[s].cameras[1]['time']==event['physicsTick'] for s in slots),
                'Changed trial landmark')
    return routes,bank,_archive(plan)


class Composer:
    def __init__(self,job,*,game):
        plan = _validate(job)
        self.metrics = layout(plan)
        self._prompts = prompts(plan)
        self._routes,self._bank,self._archive = resolve()
        self._game = game
        self._cues = deepcopy(job['cues'])
        self._starts = [c['start'] for c in self._cues]
        self._total = job['frames']
        self._current = self._tile_key = self._last = None

    def _panel(self,c,n):
        j = n-c['start']
        if c['shot'].startswith('G'):
            rgb = self._game(c['shot'],c['sourcePts'][j])
            require(rgb.mode=='RGB' and rgb.size==(1080,1080),'Expected TABS viewport')
            return rgb.resize((984,984),Image.Resampling.LANCZOS)
        i,k = c['id'],c['clockFrames'][j]
        reached = n>=c['anchorFrame']
        key = i,k,reached
        if self._tile_key!=key:
            import guide_body119
            slot = self._routes[i,k]
            source = self._bank[slot]
            if self._last!=slot:
                self._rgb = source.read()
                self._last = slot
            row,_ = states.prep.scheduled(i,k,STARTS)
            view = support119 if i in support119.PHRASES else guide_body119
            panel = view.panel(self._rgb,row,source.cameras,self._archive,'ko',reached=reached)
            require(panel.mode=='RGB' and panel.size==(984,984),'Wrong annotation size')
            self._tile_key,self._tile = key,panel
        return self._tile

    def pair(self,n):
        require(type(n) is int and 0<=n<self._total,'Frame out of range')
        c = self._cues[bisect_right(self._starts,n)-1]
        i = c['id']
        if self._current!=i:
            self._base = cut.label(TITLE,self._prompts[c['shot']],c['ko'],BREAKS.get(i),REACTIONS.get(i))
            self._current = i
        result = self._base.copy()
        if not c['captionStart']<=n<c['captionEnd']:
            result.paste('black',TILE)
        result.paste(self._panel(c,n),PANEL)
        return result

    def frame(self,n,*,captioned=True):
        require(type(captioned) is bool,'Choose captioned or clean')
        stack = self.pair(n)
        return cut.captioned(stack) if captioned else stack.crop(CLEAN)
