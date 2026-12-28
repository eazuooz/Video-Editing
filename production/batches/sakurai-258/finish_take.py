"""Finish an already launched recording once, using the saved decision and ASR checks."""
from pathlib import Path
import argparse
import datetime
import msvcrt
import os
import re
import subprocess
import sys
import psutil
from inventory import HERE,LOCAL,load,save

ROOT=HERE.parents[2]


def needs_listening(row):
    """A clipped opening can still score above 95% on a full paragraph."""
    if row['similarity'] < .93 or not row['acousticChecks']['endingHeuristicPassed']:
        return True
    target, heard = (re.sub(r'[\W_]', '', row[key]).casefold()
                     for key in ('expected', 'recognized'))
    return not heard or target[:2] != heard[:2] or target[-2:] != heard[-2:]


def selected_take(code, ahead=False):
    """Only assemble the current take or the explicitly selected immediate successor."""
    state=load(HERE/'state.json')
    if code==state['next']:
        pick=state['activeVoice']
    elif ahead:
        queue=load(HERE/'queue.json')
        idx=len(state['delivered'])
        if queue[idx]['id']!=state['next'] or queue[idx+1]['id']!=code:
            raise ValueError('Only the immediate successor may be pre-rendered')
        pick=state.get('aheadVoice',{})
    else:
        raise ValueError('Different active episode')
    if pick.get('code')!=code or not pick.get('folder'):
        raise ValueError('No matching take selected')
    return pick


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--code',required=True)
    parser.add_argument('--wait-pid',type=int)
    parser.add_argument('--ahead',action='store_true',help='Pre-render the selected next take without registering it')
    parser.add_argument('--listened',help='SHA-256 of the ASR report after listening to every flagged take')
    args=parser.parse_args()
    code=args.code
    voice=selected_take(code,args.ahead)
    folder=(HERE/voice['folder']).resolve()
    if not folder.is_relative_to(LOCAL):raise ValueError('Unexpected take directory')
    manifest=load(folder/'tts-manifest.json')
    name=manifest['slug']
    def note(stage,**data):
        save(folder/'assembly.json',dict(code=code,pid=os.getpid(),stage=stage,
             updated=datetime.datetime.now().isoformat(timespec='seconds'),**data))
        print(code,stage,flush=True)
    with (folder/'assembly.lock').open('a+b') as lock:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        if args.wait_pid:
            take=psutil.Process(args.wait_pid)
            command=take.cmdline()
            if not any(x.endswith('prepare_voice.py') for x in command) or load(folder/'stage.json')['identity'] not in command:
                raise RuntimeError('Different job')
            note('waiting-for-voice',voicePid=args.wait_pid)
            take.wait()
        try:
            if load(folder/'stage.json')['stage']!='review-asr-differences-and-listen':
                raise RuntimeError('Voice is incomplete')
            if voice.get('identity') and load(folder/'stage.json')['identity']!=voice['identity']:
                raise ValueError('Unexpected voice identity')
            if selected_take(code,args.ahead)!=voice:
                raise ValueError('Selected take changed')
            report=folder/'voice'/(name+'.asr-review.json')
            asr=load(report)
            if not asr['complete']:raise ValueError('ASR incomplete')
            from check_scenes import pending_retakes
            redo=pending_retakes(folder,load(ROOT/manifest['paths']['script']))
            if redo:
                note('retake-voice',scenes=redo)
                return
            check=[r['scene'] for r in asr['scenes'] if needs_listening(r)]
            if check:
                from inspect_design import sha
                digest=sha(report)
                if not args.listened:
                    note('inspect-voice',scenes=check,reportSha256=digest)
                    return
                if args.listened!=digest or args.wait_pid:
                    raise ValueError('Listen to this completed take before resuming')
                save(folder/'voice-listening.json',dict(code=code,scenes=check,reportSha256=digest,
                     method='read-back, edge checks and editorial listening to flagged audio; no user approval'))
            common=['--code',code,'--work',str(folder)]
            for stage,file,flags in [('timing','cue_clock.py',[]),('encoding','lesson_video.py',['--render'])]:
                note(stage)
                with (folder/(stage+'.log')).open('a',encoding='utf8') as log:
                    subprocess.run([sys.executable,'-u','-B','-X','utf8',str(HERE/file),*common,*flags],check=True,
                                   cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            note('auditing')
            with (folder/'audit.log').open('a',encoding='utf8') as log:
                subprocess.run([sys.executable,'-u','-B','-X','utf8',str(HERE/'inspect_take.py'),'--work',str(folder)],
                               check=True,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
                               creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            note('encoded-awaiting-review')
        except Exception as exc:
            note('inspect-job',reason=str(exc))
            raise


if __name__=='__main__':
    main()
