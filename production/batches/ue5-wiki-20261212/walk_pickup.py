"""Repair the native text inset in the two demonstration shots without changing the other shots."""
from walk_cut import *
from PIL import Image,ImageChops
PATH=HOME/'6.1'
FIXED=HOME/'message-inset'
NATIVE=(1,24)
def part(n):
    candidates=[p for p in (PATH/'reels').glob('%02d-*'%n) if (p/'receipt.json').exists() and '.invalid-' not in p.name]
    assert len(candidates)==1,(n,candidates)
    return candidates[0]
def pickup(n):
    assert n in NATIVE
    row=read(PATH/'timeline.json')[n-1]
    obj=current('6.1')['scenes'][n-1]
    prev=part(n-1) if n>1 else None
    frames.begin('6.1',row,prev)
    where=r.piece('6.1',row,obj,frames,[sha(HERE/'walk_frames.py'),sha(prev/'carry.png') if prev else None],FIXED)
    # The head changes while the message is visible. The next shot must receive
    # the same final editor frame and cursor as in the first pass.
    with Image.open(where/'carry.png') as p,Image.open(part(n)/'carry.png') as q:
        assert ImageChops.difference(p,q).getbbox() is None
    assert read(where/'carry.json')==read(part(n)/'carry.json')
    return where
def sample(lo,hi,name):
    rows=read(PATH/'timeline.json')[lo-1:hi]
    assert 1<=lo<=hi<=30 and len(rows)==hi-lo+1
    parts=[pickup(i) if i in NATIVE else part(i) for i in range(lo,hi+1)]
    manifest=FIXED/(name+'.ffconcat')
    save(manifest,'ffconcat version 1.0\n'+''.join("file '"+(p/'captioned.mp4').as_posix()+"'\nduration %.10f\n"%(row['frames']/60) for row,p in zip(rows,parts)))
    count=sum(row['frames'] for row in rows)
    out=REVIEW/'course-preflight'/(name+'.mp4')
    tmp=FIXED/(name+'.tmp.mp4')
    r.edit61.run(['ffmpeg','-nostdin','-v','error','-y','-copyts','-f','concat','-safe','0','-i',manifest,
        '-i',PATH/'mix.wav','-filter:a',f"atrim=start_sample={rows[0]['start']*800}:end_sample={(rows[0]['start']+count)*800},asetpts=PTS-STARTPTS",
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp])
    assert r.inspect_piece(tmp,count)
    report=r.edit61.inspect(tmp,count)
    tmp.replace(out)
    save(FIXED/(name+'.json'),dict(inspection=report,first=lo,last=hi,frames=count))
    print(now(),name,count/60,flush=True)
def bridge():
    # Exact last shot of 6.1 and the first three untouched shots of 6.2.
    # Use each recorded mix up to the frame boundary, without AAC padding.
    first=read(PATH/'timeline.json')[-1]
    head=read(WORK/'6.2/timeline.json')[:3]
    rows=[first,*head];parts=[part(30)]
    assert read(parts[0]/'receipt.json')==read(dest('6.1')/'verification.json')['scenes'][-1]
    for row in head:
        found=[p for p in (HOME/'6.2/reels').glob('%02d-*'%row['scene']) if (p/'receipt.json').exists()]
        assert len(found)==1
        parts.extend(found)
    manifest=FIXED/'bridge.ffconcat'
    for p,row in zip(parts,rows,strict=True):
        proof=read(p/'receipt.json')
        assert proof['frames']==row['frames'] and proof['captioned']==sha(p/'captioned.mp4')
    save(manifest,'ffconcat version 1.0\n'+''.join("file '"+(p/'captioned.mp4').as_posix()+"'\nduration %.10f\n"%(row['frames']/60) for row,p in zip(rows,parts)))
    count=sum(r['frames'] for r in rows)
    tmp=FIXED/'bridge.tmp.mp4';out=REVIEW/'course-preflight/bridge.mp4'
    graph=(f"[1:a]atrim=start_sample={first['start']*800}:end_sample={(first['start']+first['frames'])*800},asetpts=PTS-STARTPTS[a];"
           f"[2:a]atrim=end_sample={(count-first['frames'])*800},asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[audio]")
    r.edit61.run(['ffmpeg','-nostdin','-v','error','-y','-copyts','-f','concat','-safe','0','-i',manifest,
        '-i',PATH/'mix.wav','-i',WORK/'6.2/mix.wav','-filter_complex',graph,'-map','0:v','-map','[audio]',
        '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp])
    assert r.inspect_piece(tmp,count)
    data=r.edit61.inspect(tmp,count)
    tmp.replace(out)
    save(FIXED/'bridge.json',dict(inspection=data,joinFrame=first['frames'],frames=count))
    print(now(),'bridge',count/60,first['frames']/60,flush=True)
def finalize():
    old=dest('6.1')
    if (old/'verification.json').exists() and read(old/'verification.json').get('nativeInset'):return
    while not (old/'verification.json').exists() or not read(old/'verification.json').get('followAlong'):
        if read(WORK/'6.1-walk.json').get('state')=='failed':raise RuntimeError('Check first cut before pickup')
        time.sleep(12)
    with hold('render-6.1'):
        src=read(old/'verification.json')
        assert src['followAlong'] and len(src['scenes'])==30
        rows=read(old/'timeline.json')
        assert rows==read(PATH/'timeline.json')
        parts=[]
        for n,ref in enumerate(src['scenes'],1):
            clip=part(n)
            assert read(clip/'receipt.json')==ref
            if n in NATIVE:clip=pickup(n)
            for kind in r.KINDS:assert sha(clip/(kind+'.mp4'))==read(clip/'receipt.json')[kind]
            parts.append(clip)
        staged=FIXED/('reel-'+str(time.time_ns()))
        print(now(),'mux',flush=True)
        r.mux('6.1',rows,parts,PATH,staged)
        proof=read(staged/'verification.json')
        for field in ('followAlong','opening','shots','carryLinks','framing'):proof[field]=src[field]
        proof.update(nativeInset=[30,92,196,119],measuredNativeMessage=[40,102,184,115],region=dict(rect=[29,93,197,119],until=121,starts=1))
        save(staged/'verification.json',proof)
        save(staged/'script.json',current('6.1'))
        print(now(),'QA',flush=True)
        qc.check('6.1',staged)
        oldqa=read(old/'decoded-qa.json')
        newqa=read(staged/'decoded-qa.json')
        assert oldqa['audio']['identicalAacSha256']==newqa['audio']['identicalAacSha256']
        trans=read(old/'asr.json')
        assert trans['sourceSha256']==oldqa['sha256'] and len(trans['items'])==len(rows)
        trans.update(sourceSha256=newqa['sha256'],verifiedIdenticalAudio=newqa['audio']['identicalAacSha256'])
        save(staged/'asr.json',trans)
        for lang in ('ko','en'):
            assert sha(staged/f'6.1.{lang}.srt')==sha(old/f'6.1.{lang}.srt')
        archive=FIXED/'pre-inset'
        assert not archive.exists()
        for i in range(120):
            try:old.rename(archive);break
            except PermissionError:time.sleep(10)
        else:raise RuntimeError('Playing the first cut')
        try:staged.rename(old)
        except BaseException:archive.rename(old);raise
        note('6.1','walk','ready','따라하기 편집과 메시지 확대 검수 대기')
        print(now(),'passed',flush=True)
if __name__=='__main__':
    rootcheck();FIXED.mkdir(exist_ok=True)
    with hold('native-inset'):
        if sys.argv[1:]==['--run']:finalize()
        elif sys.argv[1:]==['--nodes']:sample(15,19,'walk-61')
        elif sys.argv[1:]==['--bridge']:bridge()
        elif sys.argv[1:]==['--intro']:sample(1,4,'intro-61')
        else:raise ValueError(sys.argv[1:])
