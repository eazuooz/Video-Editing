"""Local v3 Forza assembly. A bare 117 prints the input pin. No public actions.

The existing v3 preview and evidence writer retain their formats. The game
movie and native PNGs are opened only inside a guarded editor. Preview does
not clear the separate decoded-audio, movement or publication checks.
"""
from contextlib import contextmanager
from pathlib import Path
import re
import sys

import catalog_edit as edit
import compose117
import game117
import revision_assembly as shared
import shutter_clock117 as clock
import voice117_118 as voice
from clock130 import digest, require
from heard130 import encode
from series import A, D, P, Q, W, disk, read, sha


PINS = {
    'revision_assembly.py':'bc8768be3aa73e47a5f055d81e4fe2921fe39bebdf1da0a6d2a0be9016fca652',
    'compose117.py':'df2dbd8b5b37ee2587ddc87a82d7997918d9212c6c815bae794e3a322cd9a2c3',
    'game117.py':'bb104910562d16a68a29085a43d62105d8d06815ce54f58d48ba311f5854e4a0',
    'shutter_clock117.py':'40e6980ca3feb9ea50feb4bb2e9e6c21eb4d8cfe495c33b9a4f2498e9e5b748e',
    'trials/117-ruler-visual-v1.json':'97d30cc7e79a9d39abfb03ad4d73119142c9f8e567e1b4b25a50cc25fe0318b3',
    'trials/117-selected-listen-v1.json':'fd4338b790d57803e10bfb7f0449a3504ab9e481a50952e552358108464089cb',
    'trials/117-model-check-8c15765c68c96eb1.json':compose117.STUDY,
    'plans/117.json':compose117.PLAN,
}
SELECTION = (
    '18c9a423c52f965a5123efb0454675ef6d13deee2eb019176710a27bbf0282e5',
    'e85daabfa63c838b12f9ec6cc26a124eab2f1347b9cc3e2722574fb138f8edf3',
    '8ee40b80508fb574cb4c0760e27322d38be42436ac6303d88d0396bb17e327f9',
)
PROGRAMS = (*PINS,*edit.SHARED,*compose117.SOURCES,
    'assembly117.py','voice_cut117.py','sound117.py','revised_sound.py','revised_game.py',
    'bind117.py','voice117_118.py','readback117_118.py','pickup117.py','screen_pickup117.py',
    'revision_clock.py','revision_voice_cut.py','revised_voice.py','revised_readback.py',
    'clock130.py','readback130.py','heard130.py','guide_shutter117.py','exposure_cues117.py',
    'score117.py','explain117.py','prep117_states.py','inspect_motion.py',
    'trials/117-revision-field-v1.json','trials/117-shutter-guide-review-v1.json')
SHORT = {
    1:"The car’s sharp.", 2:'Why’s the road', 3:'so blurry?',
    4:'Two shots. One rotor.', 5:'Why is only the right dot longer?',
    6:'One turn per second.', 7:'Watch the tip’s yellow dot.',
    10:'How far between shots?', 13:'See the dot’s tail?',
    16:'Open the shutter for half that time.', 18:'That’s the streak length.',
    19:'Draw one instant per frame.', 20:'Each dot is crisp.',
    21:'At 30 fps,', 23:'Same speed on both sides.',
    24:'Follow the left dot.', 26:'A short trail on the right.',
    27:'Gaps may fade.', 28:'That’s motion blur.',
    29:'Trees', 30:'rush past.', 31:'Why is the car still?',
    36:'The star stays put.',
    38:'Blur everything', 39:'like the post?', 40:'Star tips blur.',
    41:'Measure each shift on screen.', 42:'In 1/60 s,',
    43:'the post goes 16 px left.', 44:'The star moves 0 px.',
    45:'Blend along each path.', 46:'Sharp tips again!',
    47:'Draw more often?', 48:'Both rotors spin alike.',
    49:'Switch from 30 to 60 fps.', 51:'Double speed on the right',
    53:'Even at 60 fps', 54:'speed can reveal gaps.',
    55:'How long a streak?', 56:'One dial per frame interval.',
    57:'Open for half that time.', 58:'Half the dial, too.',
    60:'Same shutter. One turn a second.', 65:'The same 3° streak!',
    66:'Track the car again.', 67:'A post trail of 8 px,',
    68:'then 16 px.', 70:'See the left car too?', 71:'Which feels best?',
}


def captions(job):
    lines = clock.takes_plan()['lines']
    require(job['n']==117 and job['plan']==clock.PLAN and len(job['cues'])==71,'Expected Forza clock')
    sub = []
    end = 0
    for line,c in zip(lines,job['cues'],strict=True):
        i = line['id']
        a,b = c['captionStart'],c['captionEnd']
        require(all(c[k]==v for k,v in line.items()) and type(a) is type(b) is int
                and end<=a<b<=job['frames'],f'Changed caption or boundary {i}')
        sub.append(dict(id=i,ko=line['ko'],en=SHORT.get(i,line['en']),start=a,end=b))
        end = b
    en = edit.english_report(sub,lines)
    require(not en['holds'],f"Review English {en['holds']}")
    return sub,en


def _sources():
    for pins in (PINS,edit.SHARED,compose117.SOURCES):
        require(all(sha(P/k)==v for k,v in pins.items()),'Changed #117 assembly method')
    review = read(P/'trials/117-ruler-visual-v1.json')
    path = game117.binding.local(Path(review['proof']),D)
    proof = compose117._json(path,review['proofSha'])
    require(proof['inputs']['source']==compose117.SOURCES['guide_gap117.py'] and
            proof['inputs']['plan']==clock.PLAN and proof['sheets']==review['sheets']
            and set(review['inspectedByAssistant'])==set(proof['sheets'])=={'ko.png','en.png'}
            and len(proof['records'])==26,'Check six-degree guide review')
    return review['proofSha']


def _paths(pin):
    require(re.fullmatch('[0-9a-f]{64}',pin),'Expected a full edition digest')
    key = pin[:20]
    paths = Q/'117'/('edition-'+key), A/'117'/key, W/('edition117-'+key)
    return tuple(game117.binding.local(path,D) for path in paths)


def _services():
    import sound117
    import voice_cut117
    require(all(Path(m.__file__).resolve()==P/(m.__name__+'.py') for m in (sound117,voice_cut117)),
            'Wrong sound or selection source')
    return sound117,voice_cut117


class Assembly(shared.Assembly):
    captions = staticmethod(captions)

    def __init__(self,n=117):
        require(type(n) is int and n==117,'Only catalog #117')
        super().__init__(n)
        self._phase = None

    def inputs(self):
        disk()
        voice.scope(117)
        ruler = _sources()
        sound,selection = _services()
        programs = {k:sha(P/k) for k in PROGRAMS}
        require(sound.M==edit.M and sha(sound.M)==sound.MUSIC,'Different music')
        job,rows,pcm = clock.build(selection.selection())
        chosen,audit,edits = rows
        require(digest(encode(chosen))==job['voice'] and digest(encode(audit))==job['audit']
                and digest(pcm)==job['pcmSha'] and len(job['shots'])==len(edits)==19
                and (job['voice'],job['audit'],job['pcmSha'])==SELECTION
                and job['gate']['listen']==PINS['trials/117-selected-listen-v1.json']
                and set(edits)=={f's{i:02}' for i in range(1,20)}
                and all(digest(edits[r['id']])==r['asrSha'] for r in audit['items']),
                'Changed selection, words or narration')
        plan = self.composer._validate(job)
        self.composer.layout(plan)
        self.composer.resolve()
        game117.index(job,plan,game117._records(plan))
        sound.check_voice(job,pcm)
        sub,en = captions(job)
        require(all(sha(P/k)==pin for k,pin in programs.items()),'Inputs changed during inspection')
        meta = dict(n=117,plan=job['plan'],voice=job['voice'],audit=job['audit'],frameCount=job['frames'],
                    programs=programs,clock=digest(encode(job)),music=sound.MUSIC,pcm=job['pcmSha'],
                    subtitles=digest(encode(sub)),english=digest(encode(en)),game=plan['gameEvidence'],
                    native=compose117.REPORT,ruler=ruler,localReviewOnly=True,humanApproved=False)
        pin = digest(encode(meta))
        return pin,meta,job,rows,pcm,*_paths(pin)

    @staticmethod
    def owned(phase):
        voice.scope(117)
        return shared.owned(phase)

    @contextmanager
    def resource(self,phase):
        require(self._phase is None,'Nested Forza job')
        voice.scope(117)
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
        require(self._phase in ('preview-117','encode-117','decode-117'),'Missing picture reservation')
        self.owned(self._phase)
        reader = game117.Reader(game117.prepare(job))
        try:
            self.owned(self._phase)
            yield self.composer.Composer(job,game=reader),reader
        finally:
            reader.close()

    def mix(self,bundle):
        pin = bundle[0]
        q,media,dest = _paths(pin)
        require(bundle[5:]==(q,media,dest) and not any(p.exists() or p.is_symlink() for p in (q,media,dest))
                and not any(q.parent.glob('edition-*')) and not any(W.glob('edition117-*')),
                'Check prior edition or changed path')
        with self.resource('mix-117'):
            current = self.inputs()
            require(current[0]==pin,'Inspect changed #117 edition')
            q.mkdir()
            for path,data in self.evidence(current):
                with path.open('xb') as f:
                    f.write(data)
            self.owned('mix-117')
            sound,_ = _services()
            levels = sound.mix(media,q,current[2],current[4])
            print('Mix',levels['final'],sha(q/'levels.json'),flush=True)

    def verify(self,bundle):
        pin,meta,job,rows,pcm,q,media,dest = bundle
        require((q,media,dest)==_paths(pin) and digest(encode(meta))==pin and set(meta['programs'])==set(PROGRAMS) and
                all(sha(P/name)==value for name,value in meta['programs'].items())
                and meta['clock']==digest(encode(job)) and digest(pcm)==meta['pcm'],
                'Changed edition or clock')
        for path,data in self.evidence(bundle):
            require(game117.binding.local(path,D).read_bytes()==data,'Changed '+path.name)
        sound,_ = _services()
        sound.verify(media,q,job,pcm)

    def samples(self,job):
        wanted = set(super().samples(job))
        for c in job['cues']:
            i,a,b = c['id'],c['start'],c['start']+c['count']
            markers = [c['firstFrame']] if i in (49,61,62) else []
            if i in (45,51,64,70):
                markers.append(c['anchorFrame'])
            for event in markers:
                wanted.update(range(max(a,event-1),min(b,event+3)))
            if i in (23,34,37,47,51):
                # First actual advancing steps, not repeated lead holds.
                for t in (1,2,40 if i==34 else 59):
                    if t in c['clockFrames']:
                        j = a+c['clockFrames'].index(t)
                        wanted.update((j-1,j))
            if i==70:
                pts = c['sourcePts']
                stop = 23585*game117.STEP
                if stop in pts:
                    j = a+pts.index(stop)
                    wanted.update((j-1,j))
        require(all(0<=f<job['frames'] for f in wanted),'Invalid preview range')
        return sorted(wanted)


if __name__=='__main__':
    args = sys.argv[1:]
    if args not in ([],['117']) and not (len(args)==3 and args[0]=='117' and
                                          args[1] in ('--prepare','--preview','--check')):
        raise SystemExit('117 [--prepare|--preview|--check SHA256]')
    assembly = Assembly()
    bundle = assembly.inputs()
    print(bundle[0],bundle[5],flush=True)
    if len(args)==3:
        require(args[2]==bundle[0],'Inspect current edition first')
        if args[1]=='--prepare':
            assembly.mix(bundle)
        (assembly.verify if args[1]=='--check' else assembly.preview)(bundle)
