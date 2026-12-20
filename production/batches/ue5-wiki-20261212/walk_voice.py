"""One targeted replacement take for 6.2. Keep the original take and receipts."""
from course_scope import *
from course_voice import busy,before_take
from pronounce import speech

KO="방금 연결한 칸 바로 아래에 10을 입력해 보세요. 이건 공이 1초 동안 갈 거리예요. 그럼 한 프레임마다 10센티미터씩 움직이는 걸까요?"
EN="Type 10 just below the pin we connected. This is the distance in one second. Will the ball move ten centimeters every frame?"
SPOKEN=speech('6.2',KO)
FIX=WORK/'continuous'/'voice'
TAKE=FIX/('14-'+hashlib.sha256(SPOKEN.encode()).hexdigest()[:12]+'.wav')
PROOF=TAKE.with_suffix('.json')
def complete():
    return wav_ok(TAKE) and PROOF.is_file() and read(PROOF).get('sha256')==sha(TAKE)
def once():
    before_take()
    sys.path.insert(0,str(ROOT/'qwen3-tts'))
    import render_narration as q
    from gpu_handoff_guard import schedule_gpu_handoff
    try:schedule_gpu_handoff('ue5-wiki-6.2-repair','cuda:0',minimum_free_mib=8192)
    except SystemExit as e:
        if str(e).startswith(('GPU capacity','Unregistered GPU activity')):sys.exit(75)
        raise
    if room()<8:sys.exit(75)
    q.CHUNK_DIR=FIX
    q.load_tts_dependencies()
    q.render_chunks([q.RenderItem(TAKE.stem,SPOKEN,TAKE)],batch_size=1,force_scenes={'14'},before_batch=before_take)
    assert wav_ok(TAKE)
    save(PROOF,dict(scene=14,sha256=sha(TAKE),spoken=SPOKEN,at=now()))
def run():
    with hold('repair-62'):
        FIX.mkdir(parents=True,exist_ok=True)
        errors=0
        while not complete():
            reason=busy()
            if reason:
                note('6.2','retake','waiting',reason);time.sleep(11);continue
            note('6.2','retake','working','14번 설명 재녹음')
            rc=invoke('walk_voice.py',['--take'],FIX/'rec.log')
            if rc and rc!=75:
                errors+=1
                if errors>=3:raise RuntimeError('Check replacement speech log')
            if rc:time.sleep(17)
        note('6.2','retake','ready','14번 녹음 완료')
if __name__=='__main__':
    rootcheck()
    if sys.argv[1:]==['--run']:run()
    elif sys.argv[1:]==['--take']:once()
    else:print(SPOKEN,TAKE,complete())
