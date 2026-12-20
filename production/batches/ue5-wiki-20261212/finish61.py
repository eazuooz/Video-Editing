"""Finish one edit whose first concat used an AAC preroll as a timestamp offset.
Don't run other work or overwrite deliveries. Reuse the existing verified pieces.
"""
from pathlib import Path
import sys, subprocess, time, os, msvcrt
from voice import BASE, HERE

work=BASE/'work/lesson61'
dest=BASE/'review/6.1-assembly'
proof=dest/'verification.json'
error=BASE/'review/assembly-failure.txt'
def active():
    with (work/'assembly.lock').open('a+b') as f:
        f.seek(0)
        try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:return True
        msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        return False

def run(file,*flags):
    subprocess.run([sys.executable,'-B','-X','utf8',HERE/file,*flags],check=True,
                   cwd=HERE.parents[2],creationflags=subprocess.CREATE_NO_WINDOW)

if __name__=='__main__':
    assert os.environ['TEMP'][:2].upper()=='D:'
    end=time.monotonic()+2*3600
    while active():
        if time.monotonic()>=end:raise SystemExit('Existing job still active')
        time.sleep(12)
    if not proof.exists():
        assert error.is_file() and 'len(points)==count' in error.read_text(encoding='utf-8'), 'Inspect failed work'
        assert (BASE/'work/ue-native-v1/clips/6.1-24.json').is_file()
        run('assemble61.py','--resume-checked-reels')
    assert proof.is_file()
    if not (dest/'decoded-qa.json').is_file():
        run('qa61.py')
    print('Checked video pair, not approved for publication.',flush=True)
