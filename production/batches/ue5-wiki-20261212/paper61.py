"""Local, review-only alternate while the native UE recorder is in use.
Never changes the production editor, receipt, source files or native media.
"""
from pathlib import Path
from assemble61 import mux, ROOT, DEST
import edit61 as e
import subprocess,sys,shutil,os
from voice import HERE, BASE

def teaching_reels(rows):
    pieces={}
    for lo,hi in [(2,19),(20,23),(25,30)]:
        sel=rows[lo-1:hi]
        # Only verified working reels with a unique video pair are eligible.
        candidates=[d for d in ROOT.glob(f'{lo:02d}-{hi:02d}-*') if (d/'verification.json').exists()]
        assert len({e.digest(d/'6.1.captioned.mp4') for d in candidates})==1
        d=candidates[0]
        proof=e.read(d/'verification.json')
        for name,a in proof['files'].items():
            assert e.digest(d/name)==a['sha256'] and a['fullDecode']
        assert proof['frames']==sum(r['frames'] for r in sel)
        pieces[lo]=(sel,d)
    return pieces

def main():
    work=DEST/'paper'
    work.mkdir(exist_ok=True)
    assert os.environ['TEMP'][:2].upper()=='D:'
    source=BASE/'captures/6.1-24.mp4'
    refs=e.read(HERE/'sources.json')
    assert e.digest(source)==refs[source.name]['sha256']
    rows=e.read(DEST/'timeline.json')
    dest=BASE/'review/6.1-wiki-cut'
    assert not dest.exists() and len(rows)==30
    pieces=teaching_reels(rows)
    region={'rect':[31,91,193,125],'starts':0,'until':122}
    for n in [1,24]:
        d=work/str(n)
        sel=rows[n-1:n]
        if not d.exists():e.render(sel,DEST,d,region,piece=True,reference=True)
        pieces[n]=(sel,d)
    print('Checking all frames and audio',flush=True)
    d=mux(rows,pieces,region,work,source,False)
    d.rename(dest)
    print('Review cut only',dest,flush=True)

if __name__=='__main__':main()
