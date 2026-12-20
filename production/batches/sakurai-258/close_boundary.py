"""D04 only. Fix the 5-frame overrun at 0:01:07 without re-encoding the body."""
from repair import *
def finish():
    e='DS04';original=folder(e);src=OUTPUT/e;prior=r.load(src/'checks.json')
    if 'boundaryRepair' in prior:return
    work=TEMP/e/'last-frames';work.mkdir(exist_ok=True)
    prev=work/'first-pass';prev.mkdir(exist_ok=True)
    cuts=edits()[4]
    a=4046
    spans={tag:[[a,prior['encodedRanges'][tag][0][1]]] for tag in TAGS}
    # New interval starts with an IDR. Older frames have no B-frame references.
    encode(e,original/'DS04.clean.mp4',work,spans,cuts,V3/e/'update.ass')
    for tag in TAGS:
        name=f'{e}.{tag}.mp4'
        assert sha(src/name)==prior['hashes'][name]
        mux(src/name,tag,work,work/name,prior['frames'],spans[tag],TEMP/e/'mix.m4a')
        r.ff('-threads',2,'-ss','66','-i',work/name,'-an','-t','3.5','-f','null','-')
    for lang in ('ko','en'):shutil.copyfile(src/f'{e}.{lang}.srt',work/f'{e}.{lang}.srt')
    hashes={name:sha(work/name) for name in prior['hashes']}
    audit=check(dict(RECEIPTS[3],hashes=hashes),work)
    assert audit['maxOffsetMs']<=40 and audit['minimumCorrelation']>.75
    before=check_pictures(e,work/'DS04.captioned.mp4',work,cuts,prior['frames'])
    new=dict(prior,hashes=hashes,audio=audit,shots=before,boundaryRepair=spans)
    r.save(work/'checks.json',new)
    for name in ('DS04.clean.mp4','DS04.captioned.mp4','checks.json'):
        if not (prev/name).exists():os.link(src/name,prev/name)
        os.replace(work/name,src/name)
    os.replace(work/'qa/shots.jpg',TEMP/e/'qa/shots.jpg')
    print('D04 corrected and checked through 67.56 s')
if __name__=='__main__':finish()
