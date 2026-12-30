"""Local v3 desk edition. Bare 118 checks inputs only. Pictures require a reservation."""
from contextlib import contextmanager
from pathlib import Path
import re
import sys

from PIL import ImageDraw

import catalog_edit as edit
import clock118 as clock
import compose118 as view
import game118 as game
import revision_assembly as shared
import sound118 as sound
import voice117_118 as voice
import voice_cut118
from clock130 import digest, require
from heard130 import encode
from series import A, D, P, Q, W, disk, read, sha


CLOCK = 'ea6e6a4e883451b26fee59e2b5e597ec6d97ffbd1e206c8336a7b7ab8f470687'
PINS = {
    **edit.SHARED, **view.SOURCES, **game.SOURCES, **sound.TOOLS,
    'revision_assembly.py':'bc8768be3aa73e47a5f055d81e4fe2921fe39bebdf1da0a6d2a0be9016fca652',
    'sound118.py':'c3ed5579e1ad87e5db861634c6e7af14c61228c78298c1f8c37f1d6516262596',
    'trials/118-selected-listen-v1.json':'d75b4aa47920aa586052c095b66a9344b72425d92a2e6e0e7a3f3503dcbdfd1b',
    'plans/118.json':view.PLAN,
    'trials/118.json':voice.PINS[118][2],
    'trials/118-revision-field-v1.json':game.binding.FIELD_SHA,
}
PROGRAMS = (*PINS, 'assembly118.py','voice117_118.py','readback117_118.py','readback130.py',
            'revision_clock.py','revision_voice_cut.py','revised_voice.py','revised_readback.py',
            'heard130.py','speech_review.py','voice130.py','series.py','guide_inset118.py',
            'prep118.py','table118.py','ink118.py','inspect_pairs.py','capture_studies.py',
            'local_sources117.py','scene_windows.py','desk_inset118.py')

# English sidecar only. Keep each Korean caption's exact word edges, including pauses.
SHORT = {
    1:'For one button,', 3:'Copies would pile up.', 4:'Send just the new dots?',
    14:'White space sent again.', 15:'With the same background,',
    20:'A 3-cell brush.', 25:'The next dot lands.', 26:'Their app joins the two dots.',
    29:'Follow the line.', 30:'Miss one dot on the kite?',
    34:'Same path, now 20 points.', 35:'The corner sharpens.', 36:'At 6 bytes a point,',
    38:'60 points triple the data.', 44:'Left: the upper cell.',
    45:'Right: the lower cell.', 47:'The other rounds. Two cells differ.',
    50:'Overlay the drawings.', 52:'What if you join late?',
    54:'Only the right gets pen coordinates.', 56:'64 cells still differ.',
    58:'Image data gives us a tag.', 59:'Compare hashes.',
    60:'A match? Skip sending the image.', 67:'Same base and rules? New dots only.',
}


def captions(job):
    lines = clock.takes_plan()['lines']
    require(job['n']==118 and job['plan']==clock.PLAN and len(job['cues'])==67,'Expected the desk clock')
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


NOTE = '새 점 = 방금 찍은 점'
HEAD = (0,285,1080,396)


def clarification(c,n):
    """Wait for the whole-word onset. Never displace the cat or the bilingual flashback."""
    if c['id'] not in (4,67) or n<c['anchorFrame']:
        return ()
    require(c['spokenKo']=='새 점만' and c['anchorFrame']==c['changes']['frame']
            and c['shot']==('D1' if c['id']==4 else 'G3'),'Wrong gloss placement')
    if c['id']==4:
        return ((316,view.PROMPTS[4],edit.mint),(365,NOTE,edit.white))
    return ((1430,NOTE,edit.mint),)


class Composer(view.Composer):
    def pair(self,n):
        stack = super().pair(n)
        lines = clarification(self._cues[self._current-1],n)
        if lines:
            if self._current==4:
                stack.paste('black',HEAD)
            draw = ImageDraw.Draw(stack)
            for y,line,tint in lines:
                require(edit.text(draw,540,y,line,41,tint,884)==41,'Gloss too wide')
        return stack


def _sources():
    require(__debug__ and all(sha(P/k)==v for k,v in PINS.items())
            and all(Path(m.__file__).resolve()==P/(m.__name__+'.py')
                    for m in (shared,view,clock,voice_cut118,game,sound)), 'Check desk assembly sources')
    trial = read(game.binding.TRIAL)
    require((trial['lockedPlan'],trial['pilotSha'],sha(game.binding.TRIAL))==voice.PINS[118]
            and trial['pilotSha']==view.PILOT and trial['plan']==view.PLAN==game.PLAN==clock.PLAN
            and trial['proof']==game.binding.LINK.name and sha(game.binding.LINK)==trial['sha256']
            and sha(game.binding.PILOT)==view.PILOT and trial['localOnly'] and not trial['humanApproved']
            and not trial['fullFilm'] and voice_cut118.PIN==sound.LISTEN==PINS['trials/118-selected-listen-v1.json'],
            'Changed pilot or raw listening evidence')
    face = edit.font(41)
    for word in (NOTE,view.PROMPTS[4]):
        left,top,right,bottom = face.getbbox(word)
        require(max(face.getlength(word),right-left)<=884 and bottom-top<=46,'Check the point note')


def _paths(pin):
    require(re.fullmatch('[0-9a-f]{64}',pin),'Expected full edition digest')
    key = pin[:20]
    paths = Q/'118'/('edition-'+key), A/'118'/key, W/('edition118-'+key)
    return tuple(game.binding.local(path,D) for path in paths)


def _selection(job,rows,pcm):
    chosen,audit,edits = rows
    keys = [f's{i:02}' for i in range(1,19)]
    require(digest(encode(chosen))==job['voice']==sound.VOICE
            and digest(encode(audit))==job['audit']==sound.AUDIT and digest(pcm)==job['pcmSha']
            and job['gate']['listen']==sound.LISTEN and digest(encode(job))==CLOCK
            and [r['id'] for r in audit['items']]==list(edits)==keys
            and all(digest(edits[r['id']])==r['asrSha'] for r in audit['items']),
            'Changed selection, words or desk clock')
    sound.check_voice(job,pcm)


class Assembly(shared.Assembly):
    captions = staticmethod(captions)

    def __init__(self,n=118):
        require(type(n) is int and n==118,'Only catalog #118')
        super().__init__(n)
        self._phase = None

    def inputs(self):
        disk()
        voice.scope(118)
        _sources()
        programs = {k:sha(P/k) for k in PROGRAMS}
        sound._policy()
        require(sound.M==edit.M and sha(sound.M)==sound.MUSIC,'Different music')
        job,rows,pcm = clock.build(voice_cut118.selection())
        _selection(job,rows,pcm)
        plan = clock.takes_plan()
        view.layout(plan)
        view.resolve()
        log = game._records(plan)
        game.index(job,plan,log)
        game.cover_row(plan,log)
        sub,en = captions(job)
        require(all(sha(P/k)==pin for k,pin in programs.items()),'Changed source during desk inspection')
        meta = dict(n=118,plan=job['plan'],voice=job['voice'],audit=job['audit'],frameCount=job['frames'],
                    programs=programs,clock=CLOCK,music=sound.MUSIC,pcm=job['pcmSha'],
                    subtitles=digest(encode(sub)),english=digest(encode(en)),game=plan['evidence'],
                    native=view.REPORT,guideProofs={k:v[1] for k,v in view.PROOFS.items()},
                    pointGloss=dict(text=NOTE,frames=[job['cues'][k-1]['anchorFrame'] for k in (4,67)]),
                    localReviewOnly=True,humanApproved=False)
        pin = digest(encode(meta))
        return pin,meta,job,rows,pcm,*_paths(pin)

    @staticmethod
    def owned(phase):
        voice.scope(118)
        return shared.owned(phase)

    @contextmanager
    def resource(self,phase):
        require(self._phase is None,'Nested desk job')
        voice.scope(118)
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
        require(self._phase in ('preview-118','encode-118','decode-118') and digest(encode(job))==CLOCK,
                'Missing desk reservation or changed clock')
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
                    and not any(q.parent.glob('edition-*')) and not any(W.glob('edition118-*')),
                    'Prior edition or changed desk path')
        fresh()
        with self.resource('mix-118'):
            current = self.inputs()
            require(current[0]==pin,'Inspect changed #118 edition')
            fresh()
            q.mkdir()
            for path,data in self.evidence(current):
                with path.open('xb') as f:
                    f.write(data)
            self.owned('mix-118')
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
        for c in job['cues']:
            i,start = c['id'],c['start']
            if i in (4,38,50,54,55,61,67):
                wanted.update((c['anchorFrame']-1,c['anchorFrame'],start+c['count']-1))
            if i in view.inset.PREDICATE:
                wanted.update((c['resultFrame']-1,c['resultFrame']))
            if i in clock.SAMPLES:
                hit = start+c['clockFrames'].index(60)
                wanted.update((hit-1,hit))
            if i==50:
                # Cover the former moving-window occlusions on both sides of the overlap.
                for t in (11,17,43,56):
                    wanted.add(start+next(j for j,v in enumerate(c['clockFrames']) if v>=t))
            if c['shot']=='G1' and 12801*game.STEP in c['sourcePts']:
                wanted.add(start+c['sourcePts'].index(12801*game.STEP))
        require(all(0<=f<job['frames'] for f in wanted),'Invalid preview range')
        return sorted(wanted)


if __name__=='__main__':
    args = sys.argv[1:]
    if args not in ([],['118']) and not (len(args)==3 and args[0]=='118'
                                          and args[1] in ('--prepare','--preview','--check')):
        raise SystemExit('118 [--prepare|--preview|--check SHA256]')
    assembly = Assembly()
    bundle = assembly.inputs()
    print(bundle[0],bundle[5],flush=True)
    if len(args)==3:
        require(args[2]==bundle[0],'Inspect current edition first')
        if args[1]=='--prepare':
            assembly.mix(bundle)
        (assembly.verify if args[1]=='--check' else assembly.preview)(bundle)
