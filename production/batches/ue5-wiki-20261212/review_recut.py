"""Rebuild the 4.3 handoff only. Keep 49 checked reels and the original masters."""
from course_scope import *
import early_pass as ep
import early
import second_pass as sp
import course_render as r
import course_check as qc

def move_local(src,dst):
    assert src.resolve().is_relative_to(BASE.resolve()) and dst.resolve().is_relative_to(BASE.resolve())
    assert not dst.exists()
    src.rename(dst)

def replace_ending():
    k='4.3'
    folder=sp.HOME/k
    archive=folder/'before-review-20261229'
    backup=archive/'assembly'
    before=dest(k)
    if read(before/'script.json')['scenes'][-1]['ko']==lesson(k)['scenes'][-1]['ko']:
        if read(sp.DELIVERY/k/'delivery.json')['lessonSource'][k+'.captioned.mp4']!=sha(before/(k+'.captioned.mp4')):
            sp.deliver(k)
        sp.phone(k)
        return
    assert not (folder/'body').exists() and not backup.exists()
    while not ready_audio(k):
        print(now(),'Waiting for approved voice take',flush=True)
        time.sleep(30)
    sp._quiet_controls()
    r.source=ep.source
    ep.check(k)
    proof=read(before/'verification.json')
    old=read(before/'timeline.json')
    obj=ep.current(k)
    assert obj['scenes'][:-1]==read(before/'script.json')['scenes'][:-1]
    parts=sp.second_parts(k)[:-1]
    for part,row in zip(parts,proof['scenes'][:-1],strict=True):
        assert all(sha(part/(kind+'.mp4'))==row[kind] for kind in r.KINDS)
    archive.mkdir(exist_ok=True)
    for f in [*folder.glob('*.*'),*(REVIEW/'phone').glob(k+'.second-pass.phone.*')]:
        if f.is_file() and not (archive/f.name).exists():shutil.copy2(f,archive/f.name)
    work=folder/('review-mix-'+str(time.time_ns()))
    rows=sp.narration(k,work)
    assert json.loads(json.dumps(rows[:-1]))==old[:-1]
    row=rows[-1]
    assert row['scene']==50 and len(row['cues'])==3
    print(now(),'New cue sheet',row,flush=True)
    early.begin(k,row,parts[-1])
    code=[sha(HERE/x) for x in ['early.py','early_4_3.py','course_render.py','opening.py']]+[sha(parts[-1]/'carry.png')]
    parts.append(r.piece(k,row,obj['scenes'][-1],early,code,folder))
    out=work/'body'
    r.mux(k,rows,parts,work,out)
    record=read(out/'verification.json')
    for name in ['title','videoTitle','followAlong','opening','shots','carryLinks','framing']:
        record[name]=proof[name]
    record['secondPass']=dict(proof['secondPass'],retakenScenes=[50],mixSha256=sha(work/'mix.wav'),picture='49 retained pairs, new fountain, cube and camera handoff')
    assert record['scenes'][:-1]==proof['scenes'][:-1]
    save(out/'verification.json',record)
    save(out/'script.json',obj)
    qc.check(k,out)
    while room()<7.8:time.sleep(10)
    qc.finish(k,out)
    assert not list(sp.DELIVERY.glob(k+'.building-*'))
    for f in work.iterdir():
        if f.is_file():shutil.copy2(f,folder/f.name)
    move_local(before,backup)
    try:move_local(out,before)
    except Exception:
        move_local(backup,before)
        raise
    print(now(),sp.deliver(k),flush=True)
    print(now(),sp.phone(k),flush=True)
def opening(k):
    from review_sound import aac
    import timeline61 as timing
    assert k in ('5.1','5.2','5.3')
    timing.use(take_rate(k))
    sp._quiet_controls()
    r.source=ep.source
    folder=sp.HOME/k
    archive=folder/'before-review-20261229'
    before=dest(k)
    backup=archive/'assembly'
    prior=read(before/'verification.json')
    if prior.get('reviewIntro'):
        if read(sp.DELIVERY/k/'delivery.json')['lessonSource'][k+'.captioned.mp4']!=sha(before/(k+'.captioned.mp4')):
            sp.deliver(k)
        sp.phone(k)
        return
    assert not backup.exists() and not (folder/'body').exists()
    script=ep.current(k)
    assert script['scenes']==read(before/'script.json')['scenes']
    rows=read(before/'timeline.json')
    assert rows==read(folder/'timeline.json') and sha(folder/'mix.wav')==prior['secondPass']['mixSha256']
    row=rows[1]
    archive.mkdir(exist_ok=True)
    for f in [*folder.glob('*.ffconcat'),*(REVIEW/'phone').glob(k+'.second-pass.phone.*')]:
        if f.is_file() and not (archive/f.name).exists():shutil.copy2(f,archive/f.name)
    parts=sp.second_parts(k)
    for part,receipt in zip(parts,prior['scenes'],strict=True):
        assert all(sha(part/(kind+'.mp4'))==receipt[kind] for kind in r.KINDS)
    early.begin(k,row,parts[0])
    code=[sha(HERE/x) for x in {'early.py','early_5_1.py','early_'+k.replace('.','_')+'.py','course_render.py','opening.py'}]
    pair=r.piece(k,row,script['scenes'][1],early,sorted(code)+[sha(parts[0]/'carry.png')],folder)
    for name in ('carry.png','carry.json'):
        assert sha(pair/name)==sha(parts[1]/name),(k,'end frame',name)
    parts[1]=pair
    matches=[f.parent for f in folder.glob('intro-review-*/verification.json')
             if read(f)['scenes'][1]==read(pair/'receipt.json') and read(f).get('reviewIntro')]
    work=matches[0] if matches else folder/('intro-review-'+str(time.time_ns()))
    print(now(),k,'repaired intro, checking mux',pair.name,flush=True)
    if not matches:r.mux(k,rows,parts,folder,work)
    record=read(work/'verification.json')
    for name in ['title','videoTitle','followAlong','opening','shots','carryLinks','framing','secondPass']:
        record[name]=prior[name]
    assert [i+1 for i,(a,b) in enumerate(zip(record['scenes'],prior['scenes'],strict=True)) if a!=b]==[2]
    record['reviewIntro']='Second scene shows the three exercises at the greeting. Same final frame, narration and timeline.'
    save(work/'verification.json',record)
    save(work/'script.json',script)
    qc.check(k,work)
    name=k+'.captioned.mp4'
    speech=read(before/'asr.json')
    assert speech['sourceSha256']==sha(before/name)
    payload=aac(before/name)
    assert aac(work/name)==payload
    save(work/'asr.json',dict(speech,sourceSha256=sha(work/name),carriedFrom=speech['sourceSha256'],identicalAacPayload=payload))
    qc.finish(k,work)
    assert not list(sp.DELIVERY.glob(k+'.building-*'))
    move_local(before,backup)
    try:move_local(work,before)
    except Exception:
        move_local(backup,before)
        raise
    print(now(),sp.deliver(k),flush=True)
    sp.phone(k)

if __name__=='__main__':
    for key in sys.argv[1:] or ['4.3']:
        with hold('second-'+key):
            if key=='4.3':replace_ending()
            else:opening(key)
