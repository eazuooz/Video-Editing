"""Resume only the D edits with a single active render and an atomic per-episode receipt."""
import os,sys,time,msvcrt,traceback
from datetime import datetime
from subprocess import run
from repair import BASE, TEMP, OUTPUT, edits, regions, r, RECEIPTS, sha, folder
from pathlib import Path
HERE=Path(__file__).resolve().parent
def write_state(e,status,**more):
    r.save(BASE/'job.json',dict(pid=os.getpid(),time=datetime.now().isoformat(timespec='seconds'),episode=e,status=status,**more))
def main():
    BASE.mkdir(exist_ok=True,parents=True)
    with (BASE/'render.lock').open('a+b') as fd:
        msvcrt.locking(fd.fileno(),msvcrt.LK_NBLCK,1)
        # On initial hand-off only, allow the already launched batch to finish.
        if '--after-initial' in sys.argv:
            import ctypes
            lib=ctypes.WinDLL('kernel32',use_last_error=True)
            lib.OpenProcess.restype=ctypes.c_void_p
            handle=lib.OpenProcess(0x00100000,0,int(sys.argv[sys.argv.index('--after-initial')+1]))
            if handle:
                try:
                    write_state('DS02-04','initial-worker-running')
                    if lib.WaitForSingleObject(ctypes.c_void_p(handle),3600000)!=0:
                        raise RuntimeError('Check active initial worker before resuming.')
                finally:lib.CloseHandle(ctypes.c_void_p(handle))
        failed=[]
        plan=edits()
        assert set(plan)==set(range(1,19))-{1,5}
        for n,cuts in sorted(plan.items()):
            e=f'DS{n:02}'; target=OUTPUT/e; check=target/'checks.json'
            if check.is_file():
                data=r.load(check)
                if data['cuts']==regions(cuts) and all((target/k).exists() and (target/k).stat().st_size>0 for k in data['hashes']):continue
                failed.append(e);continue
            write_state(e,'rendering',failed=failed)
            log=TEMP/(e+'.log')
            with log.open('a',encoding='utf8') as f:
                print(datetime.now().isoformat(),regions(cuts),file=f,flush=True)
                result=run([sys.executable,'-B','-u','-X','utf8',str(HERE/'repair.py'),'build',str(n)],stdout=f,stderr=f)
            if result.returncode or not check.is_file():
                failed.append(e);print('Check',log,flush=True)
            else:print('validated',e,flush=True)
        write_state(None,'needs-attention' if failed else 'rendered',failed=failed)
        if failed:raise RuntimeError(failed)
if __name__=='__main__':main()
