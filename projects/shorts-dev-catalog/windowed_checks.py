"""Pause between frame pairs during an external Unity session. Keep both decoders open."""
from contextlib import contextmanager, ExitStack
from pathlib import Path
import os
import sys
import time
import psutil
from render_revisions import (Assembly, Wind, PINS, PAIR115, available, render, finish,
                              encoder, require, sha, read, W, R, Q)

LOCK=R/'unity/VideoEditing/Temp/UnityLockfile'
STOP=W/'remaining98.stop'


def other_render():
    for p in psutil.process_iter(['name']):
        if p.pid==os.getpid() or (p.info['name'] or '').lower()!='python.exe':
            continue
        try:
            names={Path(arg).name.lower() for arg in p.cmdline() if arg.lower().endswith('.py')}
            if names & {'compose.py','unity_run.py','channel_voice.py','voice.py','fr_relisten.py','new_voice.py'}:
                return True
        except psutil.NoSuchProcess:
            continue
        except psutil.AccessDenied:
            return True
    return False


def stable(n,stage):
    for _ in range(1800):
        require(not STOP.exists(),'Stop requested')
        if not other_render():
            try:
                available(n,stage)
            except ValueError as exc:
                if str(exc)!='Resources busy':
                    raise
                time.sleep(6)
                continue
            time.sleep(1)
            if not LOCK.exists() and not other_render():
                return
        time.sleep(6)
    raise TimeoutError('Another render is still running')


class Window:
    def __init__(self, source, header):
        self.source=source
        self.n=source.n
        self.header=header
        self.inputs=source.inputs
        self.verify=source.verify
        self.samples=source.samples
        self.captions=source.captions
        self.phase=f'decode-{self.n}'
        self.frame=-1

    @contextmanager
    def resource(self,phase):
        require(phase==self.phase,'Decoder only')
        with ExitStack() as stack:
            self.stack=stack
            self.acquire()
            yield

    def acquire(self):
        for _ in range(90):
            stable(self.n,'decode')
            try:
                self.stack.enter_context(self.source.resource(self.phase))
                return
            except (RuntimeError,ValueError) as err:
                if str(err) not in ('Resources changed during acquisition','Resources busy',
                                    'Resource status changed before launch','Review GPU headroom'):
                    raise
                time.sleep(8)
        raise TimeoutError('Resource check never stabilized')

    def owned(self,phase):
        require(phase==self.phase and not STOP.exists(),'Stopped or different phase')
        if LOCK.exists() or other_render():
            print('Pausing decode before new work',self.n,self.frame,flush=True)
            # Exit through the regular exception path, yielding only this process's worker and lease.
            pause=InterruptedError('External editor started')
            self.stack.pop_all().__exit__(type(pause),pause,None)
            self.acquire()
            h=self.header
            require(finish.inspect(self.source,h['preview'],h['encoded'],h['copy'])==h,
                    'Changed pair or decoder during pause')
            print('Resumed same decoder',self.n,self.frame,flush=True)
        return self.source.owned(phase)

    @contextmanager
    def editor(self,job,rows):
        with self.source.editor(job,rows) as (reel,reader):
            self.reel=reel
            yield self,reader

    def pair(self,frame):
        self.frame=frame
        require(not STOP.exists(),'Stop requested')
        if LOCK.exists():
            self.owned(self.phase)
        return self.reel.pair(frame)


def archive_115(a,root,header):
    start=root/'decode-start.json'
    require(root.resolve()==Q.resolve()/'115'/'edition-7b96f46c927cd7001647'
            and not (root/'decoded.json').exists() and not start.is_symlink()
            and sha(start)=='0892acdfd5c31cc528930135235205d868f1ef0c6697a027323cecb24fabab9b'
            and read(start)==header,'Unexpected prior decode')
    frames=[r['n'] for r in read(root/'preview/proof.json')['frames'] if r['n']<3900]
    files=[start]+[root/f'decoded-{size}-{frame:04}.jpg' for frame in frames for size in ('full','phone')]
    require(len(files)==217 and set(files[1:])==set(root.glob('decoded-*.jpg')) and
            all(p.is_file() and not p.is_symlink() for p in files),'Unexpected samples')
    with a.resource('archive-115'):
        old=root/'interrupted-decode-session36433'
        old.mkdir()
        hashes={p.name:sha(p) for p in files}
        encoder._write(old/'interruption.json',dict(session=36433,reason='Competing job or lost lease at 3900; foreign Unity lock observed',files=hashes))
        for p in files:
            p.rename(old/p.name)
        require(all(sha(old/k)==v for k,v in hashes.items()),'Archive mismatch')


def run(n):
    require(sha(Path(finish.__file__))=='0dda2620bf097b2cd77bd2dd93fa56aff93d562e7c682a8dec65482670681fc5','Different decoder')
    a=Assembly(115) if n==115 else Wind()
    edition,review,copy=PINS[n]
    q=Q/str(n)/('edition-'+edition[:20])
    require(a.inputs()[0]==edition==sha(q/'inputs.json'),'Unknown edition')
    if not (q/'encoded.json').exists():
        require(n==116 and not (q/'encode-start.json').exists(),'Inspect earlier encode')
        stable(n,'encode')
        encoder.make(a,review)
    pair=sha(q/'encoded.json')
    require(n!=115 or pair==PAIR115,'Check Noita pair')
    if not (q/'decoded.json').exists():
        h=finish.inspect(a,review,pair,copy)
        if n==115 and (q/'decode-start.json').exists():
            stable(n,'decode')
            archive_115(a,q,h)
        finish.run(Window(a,h),review,pair,copy)
    stable(n,'asr')
    render(n)


if __name__=='__main__':
    require(sys.argv[1:] in (['115'],['116'],['115','116']),'115 and/or 116 only')
    for n in sys.argv[1:]:
        run(int(n))
