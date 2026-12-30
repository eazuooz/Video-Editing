"""Local v3 TABS edition. Bare 119 checks inputs only. Pictures require a reservation."""
from contextlib import contextmanager
from pathlib import Path
import re
import sys

from PIL import ImageDraw

import catalog_edit as edit
import clock_pick119 as clock
from clock_pick119 import view
import game_pick119 as game
import revision_assembly as shared
import sound_pick119 as sound
import voice119 as voice
import voice_cut119
from clock130 import digest, require
from heard130 import encode
from series import A, D, P, Q, W, disk, read, sha


CLOCK = '08a897b041951255596084b096c80f36b2b59a2e43ba8616112d2c3f0003d750'
SUPPORT = '91825ebeed4778320d45205c3e03195bf07f8f0933aecee260a48b5690cf63cc'
NATIVE = '068ef843f2528c262e156ce4a3c7e76595d41fd46ad234ed85f1fe0e544bbabd'
PINS = {
    **edit.SHARED, **view.SOURCES, **clock.SOURCES, **sound.TOOLS,
    'trials/119-selected-listen-v1.json':'33d7db57a21fa5b3db09a38491c7d67f60d22fe1e7ad9f86c60d9a650e5be52f',
    'trials/119.json':voice.PINS[119][2],
    'clock_pick119.py':'f7d060ae8fa9c756ca6e248901c09e552cac859229c0645264080642f45d57cc',
    'finish_pick119.py':'b17ac2aab592d7ed99a8aeff258a106debf457dfc35b2e09f22b8c3606e483ba',
    'finish119.py':'b01d2ce94b085dbe6a0e419ba3ce5bbb69180b9e04525be643b974ff49e4208a',
    'sound_pick119.py':'550671cc63b13e3a2c0d20b9a32a9f235dba9b5eb808df3bc9e9ef6c3d667719',
    'resume_voice119.py':'dbf3af2fd520523589416566c30c11662e85e07c3d6afe8a7043a9492cc34583',
    'revision_assembly.py':'bc8768be3aa73e47a5f055d81e4fe2921fe39bebdf1da0a6d2a0be9016fca652',
    'sound119.py':'6ba8e9e7368d77101eb1de41eb0efb4c0f61592218fde678d482c22bcb7e8ccd',
    'compose119.py':'0f1624cc653b3f4d15c3884c1db095b48b48c29e229050f7106b6a916b43f26c',
    'guide_body119.py':'e1f75fdd14c40a27e4a15acb930112c594a2e43126aec9769af36e40d0821bd9',
    'impact119.py':'e38caa9b4cc6feb5aa172d6fff2c7d15203009b1cb1fb1215047b583bbd35f7d',
    'trials/119-support-review-v1.json':'547cb8347b5977554265d9e3aaed4276d105913d60732e3a44e954d5cfc852d6',
    'voice_cut118.py':'9b4c313ee9784d276a6803aac8c7ae7edc29740da44717c8f4f9d8c13be8125a',
    'voice_cut119.py':'4a22cbd653c9dad7a08a9bee9d6c4d1da3f591ae427a996aa84ad1fe89ba71c3',
    'pickup119.py':'0cc6185de185b1613980e83f425f6447cf5e4eacefe85fedc2c99008c4495edc',
    'resume_pickup119.py':'33989939cf2b64c274af9b087669bdc949a7031273f9f749130bb6424ba0135a',
    'continue_pickup119.py':'6e53ce4587ae51ae51a9baaab5833fa308a9be54774c2ecf2086d685c37ed8db',
    'revision_clock.py':'dd9881226cb21dbfed4178eb273f63103ac85cee23e36aab0005b069c5636fd2',
    'trials/119-raw-listen-v1.json':'695a8f5c7a4811d6f93717535da18ef246ff59e1d3386751266645ce1e23b995',
    'trials/119-alignment-v1.json':'9fa4e5d27747bff59d3a19b6a1620a38baa459e0f5e67577feb1020dafa0ef11',
    'encode119.py':'b568c7fedac69cfa3355134ef1c47775c96866d0e57d4a7219b689ca40f6c00b',
    'game_pick119.py':'5dc7e4ce4072de9325a41f972b34edeba4c0f0fbe7cb7e81e227183dffce3629',
    'clock119.py':'55137d26a763e56176d2bcc075264d323e37258ecae6a1ce4b0f84a8b2351a41',
    'game119.py':'d288d10d1e16b3453fdcd7b302cf899f5906dcfa35785b42e101a752f737787f',
    'plans/119.json':'55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43',
}
PROGRAMS = (*PINS, 'assembly119.py','revision_voice_cut.py','revised_voice.py','revised_readback.py',
            'series.py','inspect_pairs.py','capture_studies.py','pilot118.py')
SHORT = {
    2: "Why does each fall",
    3: "end differently?",
    7: "Stop animating the right figure.",
    11: "How do we detect that contact?",
    13: "Head: sphere.",
    15: "Overlapping shapes light up.",
    16: "Give each mass.",
    18: "Loose elbows drift apart.",
    22: "The shin bends forward, too.",
    34: "Both land together.",
    38: "Figures too?",
    42: "It lands lower. The body rolls.",
    44: "Does position matter?",
    46: "Push at its center of mass.",
    47: "It slides without spin.",
    52: "Arm speed changes at once",
    53: "versus no push.",
    62: "It travels 1.5 m forward.",
    66: "Fallen soldiers.",
    67: "Legs point apart."
}
LEGEND = '민트색 고리 = 처음 받친 곳'


def captions(job):
    lines = clock.takes_plan()['lines']
    require(job['n']==119 and job['plan']==clock.PLAN and len(job['cues'])==67,'Expected the TABS clock')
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


class Composer(view.Composer):
    def pair(self,n):
        result = super().pair(n)
        if 32<=self._current<=41:
            c=self._cues[self._current-1]
            result.paste('black',(0,285,1080,396))
            draw=ImageDraw.Draw(result)
            for y,line,tint in ((316,self._prompts[c['shot']],edit.mint),(365,LEGEND,edit.white)):
                require(edit.text(draw,540,y,line,41,tint,884)==41,'Long contact caption')
        return result


def _sources():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items())
            and Path(view.__file__).resolve()==P/'compose119.py'
            and all(Path(m.__file__).resolve()==P/(m.__name__+'.py')
                    for m in (shared,clock,voice_cut119,game,sound)), 'Check TABS sources')
    trial = read(game.binding.TRIAL)
    require((trial['lockedPlan'],trial['pilotSha'],sha(game.binding.TRIAL))==voice.PINS[119]
            and trial['pilotSha']==view.PILOT and trial['plan']==view.PLAN==game.PLAN==clock.PLAN
            and trial['proof']==game.binding.LINK.name and sha(game.binding.LINK)==trial['sha256']
            and sha(game.binding.PILOT)==view.PILOT and trial['localOnly'] and not trial['humanApproved']
            and not trial['fullFilm'] and voice_cut119.PIN==PINS['trials/119-selected-listen-v1.json'],
            'Changed pilot or raw listening evidence')
    study=read(P/'trials/119-support-review-v1.json')
    folder=Q/'119'/('support119-'+study['study'][:16])
    require(sha(folder/'proof.json')==study['proofSha']==SUPPORT
            and all(sha(folder/k)==v for k,v in study['sheets'].items())
            and sha(Q/'119'/(view.study.NEW.name+'-native-audit.json'))==NATIVE,
            'Check first positive impact on the stairs')


def _paths(pin):
    require(re.fullmatch('[0-9a-f]{64}',pin),'Expected full edition digest')
    key = pin[:20]
    paths = Q/'119'/('edition-'+key), A/'119'/key, W/('edition119-'+key)
    return tuple(game.binding.local(path,D) for path in paths)


def _selection(job,rows,pcm):
    require(digest(encode(job))==CLOCK, 'Check TABS clock')
    sound.check_selection(job,rows,pcm)


class Assembly(shared.Assembly):
    captions = staticmethod(captions)

    def __init__(self,n=119):
        require(type(n) is int and n==119,'Only catalog #119')
        super().__init__(n)
        self._phase = None

    def inputs(self):
        disk()
        voice.scope(119)
        _sources()
        programs = {k:sha(P/k) for k in PROGRAMS}
        sound._policy()
        require(sound.M==edit.M and sha(sound.M)==sound.MUSIC,'Different music')
        job,rows,pcm = clock.build(voice_cut119.selection())
        _selection(job,rows,pcm)
        plan = clock.takes_plan()
        view.layout(plan)
        view.resolve()
        log = game._records(plan)
        game.index(job,plan,log)
        game.cover_row(plan,log)
        sub,en = captions(job)
        require(all(sha(P/k)==pin for k,pin in programs.items()),'Changed source during TABS inspection')
        meta = dict(n=119,plan=job['plan'],voice=job['voice'],audit=job['audit'],frameCount=job['frames'],
                    programs=programs,clock=CLOCK,music=sound.MUSIC,pcm=job['pcmSha'],
                    subtitles=digest(encode(sub)),english=digest(encode(en)),game=plan['gameEvidence'],
                    native=NATIVE,guideProofs={'support':SUPPORT},legend=LEGEND,
                    localReviewOnly=True,humanApproved=False)
        pin = digest(encode(meta))
        return pin,meta,job,rows,pcm,*_paths(pin)

    @staticmethod
    def owned(phase):
        voice.scope(119)
        return shared.owned(phase)

    @contextmanager
    def resource(self,phase):
        require(self._phase is None,'Nested TABS job')
        voice.scope(119)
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
        require(self._phase in ('preview-119','encode-119','decode-119') and digest(encode(job))==CLOCK,
                'Missing TABS reservation or changed clock')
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
                    and not any(q.parent.glob('edition-*')) and not any(W.glob('edition119-*')),
                    'Prior edition or changed TABS path')
        fresh()
        with self.resource('mix-119'):
            current = self.inputs()
            require(current[0]==pin,'Inspect changed #119 edition')
            fresh()
            q.mkdir()
            for path,data in self.evidence(current):
                with path.open('xb') as f:
                    f.write(data)
            self.owned('mix-119')
            levels = sound.mix(media,q,current[2],current[4])
            print('Mix',levels['final'],sha(q/'levels.json'),flush=True)

    def verify(self,bundle):
        pin,meta,job,rows,pcm,q,media,dest = bundle
        require((q,media,dest)==_paths(pin) and digest(encode(meta))==pin
                and set(meta['programs'])==set(PROGRAMS)
                and all(sha(P/k)==v for k,v in meta['programs'].items())
                and meta['clock']==CLOCK and job['pcmSha']==meta['pcm'],'Changed edition or programs')
        _selection(job,rows,pcm)
        for path,data in self.evidence(bundle):
            require(game.binding.local(path,D).read_bytes()==data,'Changed '+path.name)
        sound.verify(media,q,job,pcm)

    def samples(self,job):
        wanted = set(super().samples(job))
        landmarks = clock.takes_plan()['guideEvidence']['landmarks']
        for c in job['cues']:
            start=c['start']
            if c['shot'].startswith('G'):
                continue
            wanted.update((start,start+c['count']-1))
            times = [view.states.prep.scheduled(c['id'],t,view.STARTS)[1] for t in c['clockFrames']]
            for mark in landmarks:
                if c['id']==mark['id']:
                    hit=start+times.index(mark['physicsTick'])
                    wanted.update((hit-1,hit))
        require(all(0<=f<job['frames'] for f in wanted),'Invalid preview range')
        return sorted(wanted)


if __name__=='__main__':
    args = sys.argv[1:]
    if args not in ([],['119']) and not (len(args)==3 and args[0]=='119'
                                          and args[1] in ('--prepare','--preview','--check')):
        raise SystemExit('119 [--prepare|--preview|--check SHA256]')
    assembly = Assembly()
    bundle = assembly.inputs()
    print(bundle[0],bundle[5],flush=True)
    if len(args)==3:
        require(args[2]==bundle[0],'Inspect current edition first')
        if args[1]=='--prepare':
            assembly.mix(bundle)
        (assembly.verify if args[1]=='--check' else assembly.preview)(bundle)
