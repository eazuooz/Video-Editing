"""Wood block, target lamp and automatic key. Times are integer sample boundaries.

The lamp stays on briefly so the uncovered cue is observable after the shutter.
Both controllers use the same actuator. Its travel is a design choice, not a
human reaction estimate. The third beat is a time reference, not another cue.
"""
RATE, FPS, BPM = 24000, 60, 120
STEP = RATE // FPS
BEAT = 60 * RATE // BPM
CUES = (15*STEP, 15*STEP + BEAT)
TARGET = CUES[1] + BEAT
LAMP_OFF = TARGET + 12*STEP
SHUTTER = (TARGET - 3*STEP, TARGET + 6*STEP)
STROKE = 3*STEP
FRAMES = 120

# controller, shutter over the lamp only, cue playback lag, manual timing trim
CASES = {
    'watch': ('watch', False, 0, 0),
    'count': ('count', False, 0, 0),
    'covered_watch': ('watch', True, 0, 0),
    'covered_count': ('count', True, 0, 0),
    'early': ('count', False, 0, -1200),
    'late': ('count', False, 0, 1200),
    'lag': ('count', True, 2400, 0),
}


def display(sample):
    """First sampled picture at or after an event, not its audio block index."""
    if type(sample) is not int or sample < 0:
        raise ValueError('nonnegative sample boundary required')
    return (sample+STEP-1)//STEP


def trial(mode, covered=False, delay=0, trim=0):
    if mode not in ('watch','count') or type(covered) is not bool:
        raise ValueError('unknown controller or shutter')
    if type(delay) is not int or delay<0 or type(trim) is not int:
        raise ValueError('use samples for delay and trim')
    heard=[s+delay for s in CUES]
    seen=SHUTTER[1] if covered else TARGET
    if not TARGET<=seen<LAMP_OFF:
        raise ValueError('target never visible')
    if mode=='watch':
        if trim:
            raise ValueError('the lamp controller starts only on observation')
        start=seen
    else:
        prediction=heard[1]+(heard[1]-heard[0])
        start=prediction-STROKE+trim
        if start<heard[1]:
            raise ValueError('cannot predict before the second sound')
    press=start+STROKE
    if max(heard[1],press+2*STROKE)>(FRAMES-1)*STEP:
        raise ValueError('sequence exceeds the stage clock')
    error=press-TARGET
    return dict(mode=mode,covered=covered,delay=delay,trim=trim,heard=heard,seen=seen,
                start=start,press=press,pressFrame=display(press),errorSamples=error,
                errorMs=error*1000/RATE,order='early' if error<0 else 'late' if error else 'on')


def plan(case):
    if type(case) is not str or case not in CASES:
        raise ValueError('unknown beat case')
    return trial(*CASES[case])


def events(case):
    """Presentation sample indices for two wooden cues and one key contact."""
    r=plan(case)
    return [dict(kind=k,sample=s) for k,s in zip(('cue1','cue2','key'),[*r['heard'],r['press']])]


def frame(case,tick):
    """Snapshot at the start of a 60 Hz frame. Travel ranges from 0 to STROKE."""
    if type(tick) is not int or not 0<=tick<FRAMES:
        raise ValueError('bad picture index')
    r=plan(case)
    now=tick*STEP
    hidden=r['covered'] and SHUTTER[0]<=now<SHUTTER[1]
    lamp=TARGET<=now<LAMP_OFF
    age=now-r['press']
    # Three-frame downstroke, then six frames back to idle.
    travel=max(0,STROKE+age if age<0 else STROKE-age//2)
    return dict(tick=tick,sample=now,hidden=hidden,lamp=lamp,visible=lamp and not hidden,
                heard=sum(t<=now for t in r['heard']),seen=now>=r['seen'],
                travel=travel,contact=tick==r['pressFrame'],pressed=age>=0,
                errorSamples=r['errorSamples'] if age>=0 else None)


def report():
    return dict(rate=RATE,fps=FPS,bpm=BPM,frames=FRAMES,samplesPerFrame=STEP,
                interval=BEAT,cues=list(CUES),target=TARGET,targetFrame=display(TARGET),
                lampOff=LAMP_OFF,shutter=list(SHUTTER),stroke=STROKE,
                cases={name:plan(name) for name in CASES})
