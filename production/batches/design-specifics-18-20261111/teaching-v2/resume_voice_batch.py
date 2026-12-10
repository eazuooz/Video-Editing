"""Resume only the explicitly authorized finite DS teaching batch, serially.

Every child uses the existing GPU coordinator and immutable paragraph ledger.
This starts no rendering, platform action, future batch, or automation.
"""
import argparse
from datetime import datetime,timezone
import os
from pathlib import Path
import subprocess
import sys
from config import EPISODES,HERE,REVISION,load,save,sha,paths


def run(episodes,dry_run=False):
    assert episodes and len(set(episodes))==len(episodes)
    revision=load(REVISION)
    assert revision['currentScreenShareEndedConfirmed'] is True
    assert not revision['youtubeAuthorized']
    plan=[]
    for episode in episodes:
        source,work,_=paths(episode)
        preflight=load(work/'preflight.json')
        assert preflight['narrationSha256']==sha(source/'narration.json'),episode
        narration=load(source/'narration.json');manifest=load(work/'tts-manifest.json')
        assert manifest['revision']=='teaching-v2'
        plan.append(dict(episode=episode,narrationSha256=sha(source/'narration.json'),
                         paragraphs=sum(len(s['lines'])for s in narration['scenes'])))
    if dry_run:
        print(plan,flush=True);return
    state_path=HERE/'local/voice-batch-progress.json'
    if state_path.exists():
        prior=load(state_path)
        assert prior.get('scope')=='Finite user-authorized DS01–DS18 teaching revision'
        history=HERE/'local/voice-batch-history'/(sha(state_path)+'.json')
        if not history.exists():save(history,prior)
    state=dict(scope='Finite user-authorized DS01–DS18 teaching revision',requestedEpisodes=episodes,
               plan=plan,status='running',completed=[],humanListened=False)
    save(state_path,state)
    env=os.environ.copy()
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):env[key]='2'
    for item in plan:
        episode=item['episode'];source,work,_=paths(episode)
        assert sha(source/'narration.json')==item['narrationSha256']
        state.update(activeEpisode=episode,updatedUtc=datetime.now(timezone.utc).isoformat())
        save(state_path,state)
        log=work/'paragraph-voice-resume.log'
        print('Starting',episode,'paragraphs',item['paragraphs'],flush=True)
        with log.open('ab') as output:
            child=subprocess.run([sys.executable,'-u','-X','utf8',str(HERE/'voice_paragraph_worker.py'),episode],
                cwd=HERE.parents[3],env=env,stdout=output,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW)
        if child.returncode:
            state.update(status='yielded-before-model-for-native-capture' if child.returncode==86 else 'stopped-on-worker-failure',exitCode=child.returncode,log=str(log))
            save(state_path,state)
            if child.returncode==86:
                print('GPU handed back before',episode,'for this batch\'s native capture. Completed takes retained.',flush=True)
                return
            raise RuntimeError(f'{episode} worker failed; completed paragraphs retained. See {log}')
        manifest=load(work/'tts-manifest.json');voice=work/'voice'/(manifest['tts']['filenameStem']+'.wav')
        timing=voice.with_suffix('.timing.json');ledger=work/'voice/chunk-inputs.json'
        assert load(ledger)['narrationSha256']==sha(source/'narration.json')
        done=dict(episode=episode,voiceSha256=sha(voice),timingSha256=sha(timing),
                  durationSeconds=load(timing)['duration_seconds'],ledgerSha256=sha(ledger))
        state['completed'].append(done);save(state_path,state)
        print('Completed',episode,done['durationSeconds'],'seconds; ASR and edit remain.',flush=True)
    state.update(status='voice-generation-complete',activeEpisode=None)
    save(state_path,state)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episodes',nargs='+',choices=EPISODES)
    parser.add_argument('--dry-run',action='store_true');args=parser.parse_args()
    run(args.episodes,args.dry_run)
