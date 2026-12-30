"""Motion schedules for catalog-only 117 and 119. No editor invocation."""
from pathlib import Path
import json

import prep117_states as exposure
import state_map119 as bodies
from scene_windows import require
from series import P, read, sha


SCORES = {
    117:'4997d0b17b5f0a48f28052438b3f5fad495e6631445f2260786fcb6cf2e5a981',
    119:'95b0003b48b028edb7c77d9deab252b21664162ccbfd06cefa99600acf14d792'}


def prepare(n,folder,doc):
    cfg = doc['inputs']
    require(n in SCORES and folder==(exposure.PILOT if n==117 else bodies.PILOT)
            and all(sha(P/name)==pin for name,pin in cfg['support'].items()),'Check the motion study')
    settings = {'.txt':folder.with_suffix('.txt').read_bytes()}
    if n==117:
        work = exposure.plan()
        require(sha(P/'shutter117.py')==cfg['model'] and len(work['toFilm'])==960
                and work['traceRows']==1818 and work['scoreSha256']==SCORES[n],
                'Shutter or lanes changed')
        plan = dict(draft=sha(exposure.DRAFT),bindings=work['bindings'])
        lesson = read(exposure.DRAFT)
        settings['.jsonl'] = exposure.capture_bytes(work)
        probes = {'axis.jsonl':doc['axisHash'],'toy.txt':doc['geometry']}
        tools = ['prep117_states.py','explain117.py','shutter117.py','score117.py']
    else:
        # Replay archived solver poses. The regular grid includes the four contact pickups.
        work = bodies.build()
        bank = work['bank']
        require(bank['dense'] is False and len(bank['poses'])==1169 and bank['scoreSha']==SCORES[n]
                and sha(P/'impact119.py')==cfg['model'] and sha(P/'score119.py')==cfg['timeline']
                and sha(folder.with_suffix('.runs'))==cfg['runs'] and cfg['solverRerun'] is False
                and all(sha(bodies.BASE/(trial+'.jsonl'))==doc['native'][trial+'.jsonl']
                        for trial in bodies.score.TRIALS),'Physics source or contact schedule changed')
        plan = dict(draft=work['draftSha'],bindings=bank['route'])
        lesson = read(P/'drafts/119-revision-20261230.json')
        require(sha(P/'drafts/119-revision-20261230.json')==plan['draft'],'Check cue assignment')
        settings['.runs'] = folder.with_suffix('.runs').read_bytes()
        settings['.jsonl'] = bodies.score_bytes(bank['poses'])
        probes = {'assets.json':doc['native']['assets.json']}
        tools = ['state_map119.py','prep119.py','impact119.py','score119.py']
    return plan,lesson,settings,probes,[Path(__file__).name,*tools]


def check_rows(n,rows,traces,starts=None):
    j = 0
    for frame,shot in enumerate(rows):
        if n==117:
            size = len(shot['lanes'])
            require(size==((3 if shot['view']==16 else 1) if shot['road'] else 2),
                    'Wrong exposure lane count')
            logs = traces[j:j+size]
            require(len(logs)==size and all((log['frame'],log['lane'])==(frame,k) and
                    all(log[name]==shot[name] for name in ('id','tick','view'))
                    for k,log in enumerate(logs)),'Mixed shutter inputs')
        else:
            require(n==119 and starts,'Missing recorded hits')
            size = 4
            tick = bodies.physics_tick(shot,starts)
            bodies.verify_camera(shot,tick,frame,traces[j:j+size])
        j += size
    require(j==len(traces),'Unmapped camera entries')


def verify(n,folder,lines):
    score = folder.with_suffix('.jsonl')
    require(sha(score)==SCORES[n] and len(lines)==(1818 if n==117 else 4676),'Changed motion inventory')
    rows = [json.loads(raw) for raw in score.read_bytes().splitlines()]
    starts = bodies.prep.build()['trialStarts'] if n==119 else None
    check_rows(n,rows,[json.loads(line) for line in lines],starts)
