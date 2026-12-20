"""Replace just the UE start-up flash. Keep previous version until new QA passes."""
from course_scope import *
import paper61,assemble61,edit61 as e,course_check
from timeline61 import DEST
def repair():
    old=dest('6.1')
    before=read(old/'verification.json')
    if before.get('prerollCorrected'):return
    assert before['files']['6.1.captioned.mp4']['sha256'].startswith('e31bd9e2c3')
    rows=read(old/'timeline.json')
    pieces=paper61.teaching_reels(rows)
    region=before['region']
    assert region['starts']==1
    for n in (1,24):
        sel=rows[n-1:n]
        if n==1:
            intro=WORK/'first-frame-repaired'
            if not intro.exists():e.render(sel,DEST,intro,region,piece=True)
            path=intro
        else:path=assemble61.ROOT/'24-24-489230422896'
        assert read(path/'verification.json')['frames']==rows[n-1]['frames']
        pieces[n]=(sel,path)
    if '--reuse' in sys.argv:
        out=Path(sys.argv[sys.argv.index('--reuse')+1]).resolve()
        assert out.parent==DEST.resolve() and out.name.startswith('deliver-')
        assert read(out/'verification.json').get('prerollCorrected')
    else:out=assemble61.mux(rows,pieces,region,DEST,e.NATIVE,True)
    proof=read(out/'verification.json')
    proof['prerollCorrected']=True
    save(out/'verification.json',proof)
    course_check.check('6.1',out)
    verified=read(out/'decoded-qa.json')
    assert verified['audio']['identicalAacSha256']==read(old/'decoded-qa.json')['audio']['identicalAacSha256']
    asr=read(old/'asr.json')
    assert len(asr['items'])==30 and asr['sourceSha256']==before['files']['6.1.captioned.mp4']['sha256']
    asr['originalSourceSha256']=asr['sourceSha256'];asr['sourceSha256']=verified['sha256']
    asr['verifiedIdenticalAudio']=verified['audio']['identicalAacSha256']
    save(out/'asr.json',asr)
    from PIL import Image
    import io,numpy as np
    def frame(path,t):
        return np.asarray(Image.open(io.BytesIO(e.run(['ffmpeg','-v','error','-ss',str(t),'-i',path/'6.1.captioned.mp4','-frames:v','1','-c:v','png','-f','image2pipe','-'])))).astype(float)
    x=frame(out,0)
    assert np.abs(x-frame(old,1/60)).mean()<1.1
    assert np.abs(x-frame(old,0)).mean()>2
    archive=WORK/'before-intro-cleanup'
    assert not archive.exists()
    old.rename(archive)
    try:out.rename(old)
    except BaseException:
        archive.rename(old)
        raise
    print(verified['sha256'],flush=True)
if __name__=='__main__':
    with hold('opening'):repair()
