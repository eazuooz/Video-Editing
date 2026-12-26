"""Versioned continuous lessons with individually checked narration pickups."""
from course_scope import *
import course_render as r, course_check as qc,course_sound as sound
import walk_frames as frames,walk_voice as repair
import shutil,traceback
from course_titles import catalog,titled
from walk_control import boundary
HOME=WORK/'continuous'
r.TAKES['6.1']=['6.1-24']
def current(key):
    import late_mix
    return late_mix.current(key) if late_mix.extended(key) else as_drawn(key,lesson(key))
def as_drawn(key,script):
    obj=titled(key,script,catalog())
    if key=='6.2':obj['scenes'][13].update(ko=repair.KO,en=repair.EN)
    if key=='5.4':
        for n in frames.anim.CLIPS:
            scene=obj['scenes'][n-1]
            scene.update(guideAsset=scene['asset'],asset=56)
            if n in frames.anim.BLEND:scene['diagram']=37
    if key=='7.3':
        # The original setup references remain in the guide. In the film,
        # follow the same UE encounter through Hit, Begin and End Overlap.
        for n in (9,12,18,19):
            scene=obj['scenes'][n-1]
            scene.update(guideAsset=scene['asset'],asset=17)
    if key=='7.4':
        for n,take in frames.rounds.CLIPS.items():
            scene=obj['scenes'][n-1]
            scene.update(guideAsset=scene['asset'],asset=take)
    return obj
def voice_items(key):
    import late_mix
    if late_mix.extended(key):return late_mix.voice_items(key)
    takes=plan(key)
    if key=='6.2':
        assert repair.complete()
        takes[13]=(repair.SPOKEN,repair.TAKE)
    if key=='2.3':
        folder=HOME/key/'new-voice'
        marker=folder/'checked.json'
        if marker.is_file():
            reviewed=read(marker)
            assert set(reviewed)=={'20','34'}
            for num,entry in reviewed.items():
                i=int(num)-1
                spoken,old=takes[i]
                new=folder/old.name
                assert spoken==entry['spoken'] and sha(old)==entry['original']
                assert wav_ok(new) and sha(new)==entry['sha256']
                takes[i]=(spoken,new)
    return takes
def lines(key):
    import late_mix
    if late_mix.extended(key):return late_mix.lines(key)
    if key=='6.1':return list(read(HERE/'episodes'/'6.1-cues.json').values())
    pairs=sound.cues(key)
    if key=='6.2':pairs[13]=sound.aligned(key,repair.KO,repair.EN)
    return pairs
def get_rows(key,job):
    if key=='6.1':
        src=dest(key)
        for f in ['6.1.ko.srt','6.1.en.srt','timeline.json','audio-qa.json']:shutil.copyfile(src/f,job/f)
        shutil.copyfile(BASE/'work/lesson61/mix.wav',job/'mix.wav')
        return read(job/'timeline.json')
    assert ready_audio(key)
    return sound.build(key,job,voice_items(key),lines(key))
def update(key,msg):
    note(key,'walk','working',msg)
    if key=='6.2':note(key,'asr','working',msg)
    if key in NEW[1:]:note(key,'edit','working',msg)
    print(now(),key,msg,flush=True)
def code_of(key):
    code=[sha(HERE/(x+'.py')) for x in ['walk_frames','walk_traces','course_render','visuals6','visuals7','visuals_gap','visual61','opening']]
    if key=='7.4':code.append(sha(HERE/'walk_round.py'))
    if key=='5.4':code.extend([sha(HERE/'walk_anim.py'),sha(BASE/'captures'/'5.4-37.png')])
    if key=='2.3':
        code.append(sha(HERE/'walk_room.py'))
        code.extend(sha(BASE/'captures'/f'2.3-{a:02}.png') for a in frames.props.EXTRA)
    return code
def make_reels(key,job,rows,scenes,prefix=False,baseline=None):
    import late_mix
    if late_mix.extended(key):return late_mix.reels(key,job,rows,scenes)
    pieces=[];code=code_of(key)
    for row,scene in zip(rows,scenes,strict=True):
        boundary()
        if prefix and (repair.complete() or room()<2.6 or storage()<4):break
        n=row['scene']
        if prefix:
            note(key,'asr','working',f"재녹음 앞부분 편집 {n} / 13 · {scene['label']}")
            print(now(),key,n,'before correction',flush=True)
        else:update(key,f"따라하기 편집 {n} / {len(rows)} · {scene['label']}")
        last=pieces[-1] if pieces else None
        frames.begin(key,row,last)
        dependency=sha(last/'carry.png') if last else None
        renderer=frames
        revision=[]
        if (key,n)==('2.3',16):
            import walk_chair
            renderer=walk_chair
            revision=[sha(HERE/'walk_chair.py')]
        # Room shots use scene-local times. Reuse a shot after a shorter
        # preceding take only if every local cue, frame and input still matches.
        local=row
        if key=='2.3' and baseline is not None:
            prior=baseline[n-1]
            if dict(row,start=prior['start'])==prior:local=prior
        pieces.append(r.piece(key,local,scene,renderer,code+[dependency]+revision,job))
    return pieces
def prefix62():
    # Only the first thirteen scenes have the same time base before and
    # after the take. The final pass still looks up each content hash.
    key='6.2'
    with hold('render-'+key):
        assert ready_audio(key) and not repair.complete()
        rows=read(dest(key)/'timeline.json')[:13]
        assert all([cue[1:] for cue in row['cues']]==pair for row,pair in zip(rows,lines(key)[:13],strict=True))
        job=HOME/key;job.mkdir(exist_ok=True,parents=True)
        pieces=make_reels(key,job,rows,current(key)['scenes'][:13],True)
        note(key,'asr','waiting',f'{len(pieces)}장면 편집 · 14번 재녹음 대기')
def produce_walk(key):
    assert key in ALL
    rework=key in ('6.1','6.2')
    job=HOME/key;job.mkdir(exist_ok=True,parents=True)
    output=job/'candidate' if rework else dest(key)
    if output.is_dir():
        proof=read(output/'verification.json')
        if proof.get('followAlong'):return output
        raise RuntimeError('Existing independent version retained')
    boundary()
    rows=get_rows(key,job);script=current(key)
    pieces=make_reels(key,job,rows,script['scenes'])
    boundary()
    update(key,'두 영상과 한영 자막 연결')
    staged=job/('complete-'+str(time.time_ns()))
    r.mux(key,rows,pieces,job,staged)
    proof=read(staged/'verification.json')
    proof.update(title=script['title'],videoTitle=script['videoTitle'],followAlong=True,opening='5.3 / W1s_Om_5FU4',shots=len(rows),carryLinks=len(rows)-1,
      framing='Editor captures with guided pointer, reconstructed pin gestures and UE demo playback. Not a continuous raw recording.')
    if key=='6.1':proof.update(nativeInset=[30,92,196,119],measuredNativeMessage=[40,102,184,115],region=dict(rect=[29,93,197,119],until=121,starts=1))
    save(staged/'verification.json',proof)
    save(staged/'script.json',script)
    staged.rename(output)
    return output
def rework(key):
    with hold('render-'+key):
        old=dest(key)
        if read(old/'verification.json').get('followAlong'):return
        try:out=produce_walk(key)
        except BaseException:
            if key=='6.2':note(key,'asr','failed','수정본 편집 기록 확인 필요')
            raise
        update(key,'음성과 자막 및 영상 전수 검사')
        if not (out/'decoded-qa.json').exists():qc.check(key,out)
        before=read(old/'decoded-qa.json')
        new=read(out/'decoded-qa.json')
        if key=='6.1':
            assert before['audio']['identicalAacSha256']==new['audio']['identicalAacSha256']
            proof=read(old/'asr.json')
            assert len(proof['items'])==30 and proof['sourceSha256']==before['sha256']
            proof.update(originalSourceSha256=before['sha256'],verifiedIdenticalAudio=new['audio']['identicalAacSha256'],sourceSha256=new['sha256'])
            save(out/'asr.json',proof)
        else:
            while room()<8:
                update(key,'전사 검사 메모리 대기');time.sleep(40)
            update(key,'재녹음과 대본 대조')
            try:qc.finish(key,out)
            except BaseException:
                note(key,'asr','failed','재녹음 대조 기록 확인 필요')
                raise
        boundary()
        archive=HOME/(key+'-first-edit')
        assert not archive.exists()
        for retry in range(90):
            try:old.rename(archive);break
            except PermissionError:time.sleep(20)
        else:raise RuntimeError('original still in use')
        try:out.rename(old)
        except BaseException:
            archive.rename(old)
            raise
        note(key,'walk','ready','따라하기 편집 검수 대기')
        if key=='6.2':note(key,'asr','ready','재녹음 검사 통과')
        print(now(),key,'ready',flush=True)
def run():
    with hold('walk-cut'):
        for key in ('6.1','6.2'):
            if key=='6.2':
                while not repair.complete():
                    note(key,'walk','waiting','14번 재녹음 대기');time.sleep(25)
            for i in range(3):
                while room()<3.0 or storage()<4:time.sleep(25)
                log=HOME/(key+'-edit.log')
                rc=invoke('walk_cut.py',[key],log,dict(OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1'))
                if rc==0:break
                note(key,'walk','retry','편집 검사 재시도',log=str(log))
                time.sleep(20)
            else:note(key,'walk','failed','편집 기록 확인 필요',log=str(log))
if __name__=='__main__':
    rootcheck();HOME.mkdir(exist_ok=True,parents=True)
    if sys.argv[1:]==['--run']:run()
    elif sys.argv[1:]==['--prefix62']:prefix62()
    elif sys.argv[1:] in (['6.1'],['6.2']):rework(sys.argv[1])
