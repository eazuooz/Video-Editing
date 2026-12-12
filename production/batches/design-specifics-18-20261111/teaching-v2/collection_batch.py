"""Build the complete review batch, or resume selected episodes, on D:."""
import argparse
import os
import traceback
from config import HERE, EPISODES, load, sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episodes',nargs='*',help='e.g. DS06 DS17. Defaults to all 18.')
    parser.add_argument('--verify-only',action='store_true')
    args=parser.parse_args()
    tasks=list(dict.fromkeys(args.episodes or EPISODES))
    if set(tasks)-set(EPISODES):parser.error('Unknown episode')
    cache=HERE/'local/cohort-20261212/temp'
    if cache.resolve().drive.upper()!='D:':raise RuntimeError('Expected a D: workspace')
    cache.mkdir(parents=True,exist_ok=True)
    os.environ.update(TMP=str(cache),TEMP=str(cache),OMP_NUM_THREADS='2')
    from collection_clock import REMAIN,route,prepare_clock
    from collection_movie import run_episode
    from collection_sound import sound
    from collection_check import check,receipt
    from collection_remix import remix
    failed=[]
    for ep in tasks:
        s,w,o=route(ep)
        try:
            history=None
            w.mkdir(exist_ok=True,parents=True)
            if not args.verify_only:
                # Prevent a partially replaced file from being served as verified.
                previous=o/'checks.json'
                if previous.exists():
                    history=w/'qa'/('before-'+sha(previous)+'.json')
                    history.parent.mkdir(exist_ok=True)
                    previous.replace(history)
                if ep in REMAIN:
                    with (w/'clock.log').open('w',encoding='utf8') as log:
                        from contextlib import redirect_stdout
                        with redirect_stdout(log):prepare_clock(ep)
                    sound(ep)
                    run_episode(ep)
                else:
                    remix(ep)
            r=load(receipt(ep))
            assert len(r['hashes'])==4
            for name,h in r['hashes'].items():
                assert sha(o/name)==h,(ep,name,'unexpected media hash')
            if history is not None and history.is_file():
                if load(history)['receipt']==sha(receipt(ep)):
                    import shutil
                    shutil.copyfile(history,o/'checks.json')
            check(ep)
            proof=load(o/'checks.json')
            assert proof['receipt']==sha(receipt(ep)) and proof['decodedBoth']
            assert not proof['nearBlackSamples'],(ep,proof['nearBlackSamples'])
            print(ep,'verified',proof['clockFrames'],flush=True)
        except Exception:
            failed.append(ep)
            (w/'batch-error.log').write_text(traceback.format_exc(),encoding='utf8')
            print(ep,'failed',w/'batch-error.log',flush=True)
    if failed:raise SystemExit('Failed: '+' '.join(failed))

if __name__=='__main__':main()
