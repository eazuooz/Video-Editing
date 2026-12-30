"""Local 120. Verify the selected whole takes before preparing a new edition.

The first call binds the actual selected listening record to this edition.
issued() reads only an already issued matching edition. No preview until
resource ownership and the selected originals have been verified.
"""
from contextlib import contextmanager
from pathlib import Path
import re
import sys

import catalog_edit as edit
import clock120 as clock
import compose120 as view
import encode120 as writer
import finish120
import game120 as game
import mixed_pick120 as mixed
import revision_assembly as shared
import score120 as score
import sound_pick120 as sound
import voice120 as voice
from clock130 import digest, require
from heard130 import encode
from series import A, D, P, Q, W, disk, read, sha

PINS = {
    **edit.SHARED, **finish120.TOOLS, **voice.SOURCES,
    'finish120.py':'8b4c0087229c3e54425e28067a21d2283c1e6867e769d45809e69013063fb791',
    'revision_assembly.py':'bc8768be3aa73e47a5f055d81e4fe2921fe39bebdf1da0a6d2a0be9016fca652',
    'series.py':'dc78672dd94a99989a6b02c8e49155dc77303b7da49ff942e239cb93d0b2e5bf',
    'revision_voice_cut.py':'af830d88ea3bfb8d65740adac0b7310f43af9bb2d08b73186feb755d13c763b5',
    'voice_cut118.py':'9b4c313ee9784d276a6803aac8c7ae7edc29740da44717c8f4f9d8c13be8125a',
    'trials/120-native-sample-review-v1.json':'f8c423cdf0e0012f20a89fccdf0587b6a63829f38ff20e5907203a9e0c897d5e',
    'pilot120.py':'853b742e0d3394a92518400e0b31cf81668ee2ec20c46d01e5fd11ac8e677597',
    'capture_studies.py':'a803e23577aebc5beefb93398369445af64b6165cdae5c3ba75c602bc281b13d',
    'capture_locked120.py':'9e538e35f222468756e1fa86c49e91530b1e80ccf027d564b7bd4de300d0b86d',
    'checks120.py':'08c859ebc1b10b1dc267e750080c898be2ed0d4111a7477f30cf81ab3170a18f',
}
PROGRAMS = (*PINS, 'assembly120.py','voice_cut120.py',sound.RECEIPT)
Composer = view.Composer


# Shorten complete phrases together. Never extend a caption to cover a pause.
SHORT = {
    1: "That gap?",
    5: "One of each, from 1 to 7.",
    6: "Let 1 be the bar.",
    8: "Return it and shuffle.",
    9: "That 3",
    10: "can repeat.",
    11: "All 7 are back.",
    12: "Another 3? A 1 in 7 chance.",
    13: "What if we missed 1?",
    19: "Count the dots between.",
    21: "Rare in one fixed span.",
    22: "In 1,000 draws,",
    23: "a run of at least 31 misses?",
    24: "About a 70% chance.",
    26: "What if we bag all seven",
    27: "and draw each just once?",
    29: "Keep it out until empty.",
    32: "All six others drawn?",
    33: "Only the 1 is left.",
    34: "Empty? Refill and shuffle.",
    35: "One number",
    36: "twice in a row?",
    37: "Bag one ends in 1.",
    38: "Bag two starts with 1.",
    39: "A third 1?",
    40: "No. Bag two used its 1.",
    46: "At most 12 in between.",
    47: "Mixing the rest adds none.",
    48: "Combat has this issue too.",
    49: "No critical hits? Ouch.",
    50: "Try our own rule.",
    52: "Add 9 percentage points per miss.",
    55: "3.78 tries per hit on average.",
    57: "Two rules, same rate.",
    59: "Odds of two more?",
    61: "Each hit resets our odds",
    62: "to 10%.",
    63: "10% times 10%.",
    64: "Exactly 1%.",
    65: "About 1/7 as likely.",
}


def captions(job):
    lines = clock.takes_plan()['lines']
    require(job['n']==120 and job['plan']==clock.PLAN and len(job['cues'])==68,'Expected the Tetris Effect clock')
    sub = []
    end = 0
    for line,c in zip(lines,job['cues'],strict=True):
        i = line['id']
        a,b = c['captionStart'],c['captionEnd']
        require(all(c[k]==v for k,v in line.items()) and type(a) is type(b) is int
                and end<=a<b<=job['frames'] and (a,b)==(clock.frame(c['start48']),clock.frame(c['end48'])),
                f'Changed caption or word edge {i}')
        sub.append(dict(id=i,ko=line['ko'],en=SHORT.get(i,line['en']),start=a,end=b))
        end = b
    english = edit.english_report(sub,lines)
    require(not english['holds'],f"Review English {english['holds']}")
    return sub,english


def _hashes(names):
    return {k:sha(game.binding.local(P/k,P)) for k in names}


def _sources():
    require(__debug__ and _hashes(PINS)==PINS and set(mixed.PROGRAMS)<=set(PROGRAMS)
            and all(Path(m.__file__).resolve()==P/(m.__name__+'.py')
                    for m in (shared,clock,view,game,sound,mixed,writer,finish120,voice,score)),
            'Changed Tetris Effect programs')
    trial = read(game.binding.TRIAL)
    require(trial['n']==120 and trial['pilotSha']==sha(game.binding.PILOT)==view.PILOT
            and trial['lockedPlan']==trial['plan']==view.PLAN==game.PLAN==clock.PLAN
            and trial['proof']==game.binding.LINK.name and sha(game.binding.LINK)==trial['sha256']
            and trial['localOnly'] is True and trial['humanApproved'] is False
            and trial['fullFilm'] is False and sha(view.AUDIT)==view.NATIVE,
            'Changed native pilot, evidence or lesson')


def _programs():
    _sources()
    paths = ('assembly120.py','voice_cut120.py',sound.RECEIPT)
    require(all(game.binding.local(P/k,P).is_file() for k in paths),
            'Missing selected 120 listening record or reader')
    import voice_cut120 as cut
    extra = _hashes(paths)
    require(Path(cut.__file__).resolve()==P/'voice_cut120.py' and cut.LISTEN==P/sound.RECEIPT
            and extra[sound.RECEIPT]==cut.PIN,'Changed listening record')
    return {**PINS,**extra}


def _paths(pin):
    require(re.fullmatch('[0-9a-f]{64}',pin),'Expected full edition digest')
    key = pin[:20]
    paths = Q/'120'/('edition-'+key), A/'120'/key, W/('edition120-'+key)
    return tuple(game.binding.local(path,D) for path in paths)


def _binding(meta,job,pin,programs):
    mixed._programs(meta,job,pin)
    gate = job['gate']
    require(meta['programs']==programs and meta['music']==sound.MUSIC and meta['native']==view.NATIVE
            and gate['acceptedRaw'] is True and gate['listened'] is True
            and gate['humanApproved'] is False and gate['holds']==[] and gate['reviewed']==clock.LINES
            and job['sourceAudio'] is False and job['localReviewOnly'] is True
            and job['humanApproved'] is False and job['videoComplete'] is False,
            'Wrong selected sources or voice review')
    return pin,meta['clock']


def issued():
    """Return the unique inputs and timeline SHA pair. No status or media access."""
    folders = list((Q/'120').glob('edition-*'))
    require(len(folders)==1,'Expected exactly one issued 120 edition')
    q, = folders
    path = game.binding.local(q/'inputs.json',D)
    pin = sha(path)
    require(q==_paths(pin)[0],'Check 120 edition path')
    meta = read(path)
    timeline = game.binding.local(q/'timeline.json',D)
    require(sha(timeline)==meta['clock'],'Changed issued timeline')
    return _binding(meta,read(timeline),pin,_programs())


def __getattr__(name):
    # mixed_pick120 expects the exact issued clock, even on a fresh interpreter.
    if name=='CLOCK':
        return issued()[1]
    raise AttributeError(name)


def _shuffles(c):
    """Bracket every visible turn, including both turns with the end bars fixed."""
    i = c['id']
    before = False
    flips = 0
    for j,t in enumerate(c['clockFrames']):
        dim = any(p['kind']=='token' and p['tint']==score.DIM for p in score.scene(i,t,0)['items'])
        if dim!=before:
            at = c['start']+j
            yield at-1
            yield at
            flips += int(dim)
            before = dim
    require(not before and flips==(2 if i==47 else 1),f'Incomplete shuffle at {i}')


def _landmarks(c):
    """Select both sides of the actual observed transition, never an invented tick."""
    start = c['start']
    yield start
    yield start+c['count']-1
    for m in c['events']:
        yield m['frame']-1
        yield m['frame']
    i = c['id']
    if i in (8,34,42,47):
        yield from _shuffles(c)
    if i==11:
        j = next((j for j,t in enumerate(c['clockFrames']) if t>=30),None)
        require(j and c['clockFrames'][j-1]<30,'Missing return of token 3')
        yield start+j-1
        yield start+j
    if i==39:
        require(max(c['clockFrames'])==29,'Premature answer to the third bar question')


class Assembly(shared.Assembly):
    captions = staticmethod(captions)

    def __init__(self,n=120):
        require(type(n) is int and n==120,'Only catalog #120')
        super().__init__(n)
        self._phase = None
        self.clock = None

    def inputs(self):
        disk()
        voice.scope(120)
        programs = _programs()
        import voice_cut120
        sound._policy()
        require(sound.M==edit.M and sha(sound.M)==sound.MUSIC,'Different music')
        job,rows,pcm = clock.build(voice_cut120.selection())
        sound.check_selection(job,rows,pcm)
        plan = clock.takes_plan()
        view.layout(plan)
        view.resolve()
        log = game._records(plan)
        game.index(job,plan,log)
        game.cover_row(plan,log)
        sub,en = captions(job)
        self.samples(job)
        require(_hashes(PROGRAMS)==programs,'Changed sources during 120 inspection')
        study = read(P/'trials/120-game-selection-v1.json')
        meta = dict(n=120,plan=job['plan'],voice=job['voice'],audit=job['audit'],frameCount=job['frames'],
                    programs=programs,clock=digest(encode(job)),music=sound.MUSIC,pcm=job['pcmSha'],
                    subtitles=digest(encode(sub)),english=digest(encode(en)),native=view.NATIVE,
                    game=dict(study=plan['gameReview'],frames=study['frames'],source=log['source'],
                              evidence=log['evidence'],shots=game.SHOTS),
                    guideProofs=dict(guide=PINS['trials/120-guide-review-v2.json'],pilot=view.PILOT,
                                     native=PINS['trials/120-native-sample-review-v1.json']),
                    localReviewOnly=True,humanApproved=False)
        pin,self.clock = _binding(meta,job,digest(encode(meta)),programs)
        return pin,meta,job,rows,pcm,*_paths(pin)

    @staticmethod
    def owned(phase):
        voice.scope(120)
        return shared.owned(phase)

    @contextmanager
    def resource(self,phase):
        require(self._phase is None,'Nested Tetris Effect job')
        voice.scope(120)
        with super().resource(phase):
            self.owned(phase)
            self._phase = phase
            try:
                yield
                self.owned(phase)
            finally:
                self._phase = None

    @contextmanager
    def editor(self,job,rows):
        require(self._phase in ('preview-120','encode-120','decode-120') and digest(encode(job))==self.clock,
                'Missing Tetris Effect reservation or changed clock')
        self.owned(self._phase)
        reader = game.Reader(game.prepare(job))
        try:
            self.owned(self._phase)
            yield Composer(job,game=reader),reader
        finally:
            reader.close()

    def mix(self,bundle):
        pin = bundle[0]
        q,media,dest = _paths(pin)
        def fresh():
            require(bundle[5:]==(q,media,dest) and not any(p.exists() or p.is_symlink() for p in (q,media,dest))
                    and not any(q.parent.glob('edition-*')) and not any(W.glob('edition120-*')),
                    'Prior edition or changed Tetris Effect path')
        fresh()
        with self.resource('mix-120'):
            current = self.inputs()
            require(current[0]==pin,'Inspect changed #120 edition')
            fresh()
            q.mkdir()
            for path,data in self.evidence(current):
                with path.open('xb') as f:
                    f.write(data)
            self.owned('mix-120')
            levels = sound.mix(media,q,current[2],current[4])
            print('Mix',levels['final'],sha(q/'levels.json'),flush=True)

    def verify(self,bundle):
        pin,meta,job,rows,pcm,q,media,dest = bundle
        require((q,media,dest)==_paths(pin),'Changed 120 edition path')
        _,stamp = _binding(meta,job,pin,_programs())
        require(self.clock in (None,stamp),'Different 120 assembly')
        sound.check_selection(job,rows,pcm)
        for path,data in self.evidence(bundle):
            require(game.binding.local(path,D).read_bytes()==data,'Changed '+path.name)
        sound.verify(media,q,job,pcm)
        self.clock = stamp

    def samples(self,job):
        wanted = set(super().samples(job))
        wanted.update(writer._timing(job))
        for c in job['cues']:
            if 'clockFrames' in c:
                wanted.update(_landmarks(c))
        require(all(0<=f<job['frames'] for f in wanted),'Invalid 120 preview range')
        return sorted(wanted)


if __name__=='__main__':
    args = sys.argv[1:]
    if args not in ([],['120']) and not (len(args)==3 and args[0]=='120'
                                          and args[1] in ('--prepare','--preview','--check')):
        raise SystemExit('120 [--prepare|--preview|--check SHA256]')
    assembly = Assembly()
    bundle = assembly.inputs()
    print(bundle[0],bundle[5],flush=True)
    if len(args)==3:
        require(args[2]==bundle[0],'Inspect current edition first')
        if args[1]=='--prepare':
            assembly.mix(bundle)
        (assembly.verify if args[1]=='--check' else assembly.preview)(bundle)
