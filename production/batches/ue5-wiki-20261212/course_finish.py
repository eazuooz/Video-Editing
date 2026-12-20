"""Run the selected nine lessons to local review with no scheduler or platform API."""
from course_scope import *
from course_titles import catalog
import traceback
def active(name):
    try:
        with hold(name):return False
    except OSError:return True
def sealed(k):
    path=dest(k)
    return (path/'decoded-qa.json').is_file() and (path/'verification.json').is_file() and (k=='6.1' or (path/'review-ready.json').is_file())
def snapshot():
    book=catalog();rows=[]
    for k,section in book['sections'].items():
        out=dest(k);tag='사용자 검수 대기' if sealed(k) else '제작 중'
        rows.append(f"| {section['chapter']} | {section['title']} | {tag} | "+(' · '.join('['+s+']('+(out/f'{k}.{e}').as_uri()+')' for s,e in [('자막','captioned.mp4'),('무자막','clean.mp4'),('KO','ko.srt'),('EN','en.srt')]) if sealed(k) else '진행 중')+' |')
    save(BASE/'REVIEW.md','# '+book['bookTitle']+'\n\n[검수표 열기](course.html) · '+now()+'\n\n| 장 | 강의 | 단계 | 로컬 파일 |\n| --- | --- | --- | --- |\n'+'\n'.join(rows)+'\n')
def has_source(k):
    return all((CLIPS/(f+'.json')).is_file() and (CLIPS/(f+'.mp4')).is_file() for f in TAKES.get(k,()))
def action(k):
    out=dest(k)
    if sealed(k):return None
    if (out/'decoded-qa.json').is_file():return 'asr'
    if (out/'verification.json').is_file():return 'check'
    if not has_source(k):return 'missing'
    return 'render' if ready_audio(k) else 'wait'
def run():
    failures={};voice_restarts=0;cycles=0
    with hold('pipeline'):
        assert (WORK/'smoke-ok.json').is_file()
        assert all(has_source(k) for k in NEW)
        assert sealed('6.1')
        snapshot()
        while True:
            queue=[];pending=[]
            for k in NEW:
                step=action(k)
                if step is None:continue
                pending.append(k)
                if step=='missing':
                    note(k,'edit','failed','실습 촬영 원본 확인 필요');continue
                if step=='wait' or failures.get((k,step),0)>=3:continue
                queue.append((k,step))
            if not pending:break
            if not active('voice') and any(action(k)=='wait' for k in pending) and voice_restarts<2:
                voice_restarts+=1
                print(now(),'restarting voice worker after unexpected exit',flush=True)
                with (WORK/'voice-restart.log').open('ab') as log:
                    subprocess.Popen([sys.executable,'-B','-u','-X','utf8',str(HERE/'course_voice.py'),'--run'],
                      cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,creationflags=CREATE)
                time.sleep(15);continue
            if not queue and not active('voice'):
                snapshot()
                note('batch','pipeline','failed','제작 로그 확인 필요',remaining=pending)
                raise RuntimeError(('Review pending errors:',pending))
            candidates=[(k,s) for k,s in queue if room()>dict(asr=7.8,check=2.1,render=3)[s] and storage()>(4 if s=='render' else 1.5)]
            if not candidates:
                message='메모리 및 디스크 확보 대기' if queue else '음성 준비를 기다리는 중'
                note('batch','pipeline','waiting',message,remaining=pending,checked=now(),freeGiB=round(room(),2))
                cycles+=1
                if not cycles%12:snapshot()
                time.sleep(18);continue
            k,step=min(candidates,key=lambda item:(failures.get(item,0),NEW.index(item[0])))
            tag='asr' if step=='asr' else 'edit'
            message={'render':'장면 합성 준비','check':'자막과 무자막 전체 디코딩 검사','asr':'자막본 종합 음성 인식 및 대본 대조'}[step]
            note('batch','pipeline','working',k+' '+message,remaining=pending)
            note(k,tag,'working',message)
            print(now(),k,step,'started',flush=True)
            log=WORK/(k+'-'+step+'.log')
            rc=invoke('course_render.py' if step=='render' else 'course_check.py',[k] if step=='render' else [k,step],log,
                      dict(OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1'))
            if rc!=0 or action(k)==step:
                attempts=failures.get((k,step),0)+1;failures[k,step]=attempts
                problem=log.read_text(encoding='utf-8',errors='replace')[-1200:]
                if (dest(k)/'asr-concerns.json').exists():failures[k,step]=3
                if failures[k,step]>=3:note(k,tag,'failed','음성과 대본 확인 필요' if step=='asr' else '편집 검사 보류',log=log.name,error=problem)
                else:note(k,tag,'retry','검사 재시도 대기',log=log.name,error=problem)
                print(now(),k,step,'failed',rc,problem,flush=True);time.sleep(21)
            else:
                note(k,tag,'ready',{'render':'편집 및 두 영상 인코딩 완료','check':'자막·디코딩 통과','asr':'검수 대기'}[step])
                print(now(),k,step,'complete',flush=True)
                if sealed(k):snapshot()
        receipts={}
        for k in ALL:
            out=dest(k)
            proof=read(out/'verification.json')
            assert proof['frames']>0 and proof['allTimestamps']
            assert len(proof['files'])==4
            for file,entry in proof['files'].items():
                assert sha(out/file)==entry['sha256']
            receipts[k]=dict(path=out.as_uri(),stage='pending local user review',frames=proof['frames'],files=proof['files'])
        save(BASE/'course-complete.json',dict(lessons=receipts,completed=now(),published=False))
        note('batch','pipeline','complete','10편 로컬 검수 대기')
        snapshot();print('Local queue finished. No upload.',flush=True)
if __name__=='__main__':
    rootcheck()
    if sys.argv[1:]==['--run']:run()
    else:print('Voice worker',active('voice'),'render worker',active('pipeline'),[(k,action(k)) for k in NEW])
