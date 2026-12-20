"""Single GPU voice queue, serialized with the channel's own resource guard."""
from course_scope import *
import psutil, traceback
from walk_control import boundary

def before_take():
    boundary(voice=True)

def busy():
    if storage()<5:return 'D 드라이브 공간 대기'
    if (ROOT/'shared/output/GPU_HANDOFF.json').exists():return '기존 GPU 작업 종료 대기'
    for p in psutil.process_iter(['name','cmdline']):
        if (p.info['name'] or '').lower().startswith(('unrealeditor','shadercompileworker')):return '언리얼 촬영 종료 대기'
        if any('render_narration.py' in a for a in (p.info['cmdline'] or [])):return '기존 내레이션 작업 종료 대기'
    if room()<10:return '시스템 메모리 확보 대기'
    return ''
def worker(key):
    assert key in NEW
    before_take()
    # The short correction has its own GPU guard. Give it the first idle
    # window after a lesson, without blocking any later work if it exited.
    if (WORK/'continuous'/'enable.json').is_file():
        from walk_voice import complete
        if not complete():
            try:
                with hold('repair-62'):pass
            except OSError:
                print('Waiting for the 6.2 correction recording',flush=True)
                sys.exit(75)
    sys.path.insert(0,str(ROOT/'qwen3-tts'))
    import render_narration as q
    from gpu_handoff_guard import schedule_gpu_handoff
    q.CHUNK_DIR=BASE/'audio'/key
    prev=rendered(key)
    jobs=[q.RenderItem(f.stem,text,f) for text,f in plan(key) if not (f.stem in prev and wav_ok(f))]
    if not jobs:return
    try:schedule_gpu_handoff('ue5-wiki-'+key,'cuda:0',minimum_free_mib=8192)
    except SystemExit as ex:
        if str(ex).startswith(('GPU capacity','Unregistered GPU activity')):
            print(str(ex),flush=True);sys.exit(75)
        raise
    if room()<8:sys.exit(75)
    before_take()
    q.load_tts_dependencies()
    q.render_chunks(jobs,batch_size=1,before_batch=before_take,
                    force_scenes={it.key.split('-')[0] for it in jobs if it.path.exists()})
def main():
    with hold('voice'):
        failures={key:0 for key in NEW}
        while True:
            todo=[k for k in NEW if not ready_audio(k) and failures[k]<3]
            if not todo:break
            key=min(todo,key=lambda k: failures[k])
            try:
                reason=busy()
                if reason:
                    note(key,'voice','waiting',reason,freeCommitGiB=round(room(),2));time.sleep(24);continue
                note(key,'voice','working','Qwen3 음성 생성 중')
                log=WORK/(key+'-voice.log')
                rc=invoke('course_voice.py',['--single',key],log)
                if rc==75:
                    note(key,'voice','waiting','GPU 사용률 및 여유 메모리 확인 중');time.sleep(17);continue
                if rc or done_takes(key)!=len(plan(key)):
                    raise RuntimeError(f'voice exit {rc}, check {log}')
                save(WORK/(key+'-voice-ready.json'),dict(wav={f.name:sha(f) for _,f in plan(key)},checked=now()))
                note(key,'voice','ready','내레이션 생성 완료')
                print(now(),key,'voice ready',flush=True)
            except Exception as error:
                traceback.print_exc();failures[key]+=1
                note(key,'voice','failed' if failures[key]>=3 else 'retry',str(error))
                time.sleep(15)
        if not all(ready_audio(k) for k in NEW):sys.exit(1)
if __name__=='__main__':
    rootcheck()
    if sys.argv[1:]==['--run']:main()
    elif sys.argv[1:2]==['--single']:worker(sys.argv[2])
    else:print('voice preflight',room(),busy(),[(k,len(plan(k)),done_takes(k)) for k in NEW])
