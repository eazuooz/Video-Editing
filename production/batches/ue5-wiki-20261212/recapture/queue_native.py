"""One finite local queue. Never preempt another render, publish, or start TTS."""
from pathlib import Path
import argparse, html, json, msvcrt, os, re, shutil, subprocess, sys, time
from datetime import datetime
import psutil
from capture import CLIPS, OUTPUT, CREATE, commit_free
from stage import BASE, MEDIA, HERE, REPO, job_env, digest
from audit import audit, stage

review=MEDIA/'review'
topics=['시작 안내와 이동','로컬 X축 회전','화면 위젯','세 경계의 카운트','점프와 착지','낙하와 추적','충돌과 겹침','게임 오버','아이템 네 개 수집']
def busy():
    if (REPO/'shared/output/GPU_HANDOFF.json').exists():return '다른 GPU 작업 종료 대기'
    if any((p.info['name'] or '').lower().startswith(('unrealeditor','shadercompileworker'))
           for p in psutil.process_iter(['name'])):return '다른 언리얼 작업 종료 대기'
    if shutil.disk_usage(MEDIA).free<8*2**30:return '저장 공간 대기'
    if commit_free()<6*2**30:return '메모리 여유 대기'
    data=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,utilization.gpu',
              '--format=csv,noheader,nounits'],creationflags=CREATE).decode().splitlines()
    free,util=map(int,data[0].split(','))
    if free<8192 or util>=15:return 'GPU 여유 대기'
    return ''

def write(path,content):
    draft=path.with_suffix('.tmp')
    draft.write_text(content,encoding='utf8')
    draft.replace(path)

def checked(key):
    stem=CLIPS[key][1]
    path=OUTPUT/(stem+'.json')
    if not path.exists():return False
    proof=json.loads(path.read_text(encoding='utf8'))
    return (proof['clip']==key and proof['sha256']==digest(OUTPUT/(stem+'.mp4'))
            and proof['encoded']['fullPtsVerified'] and proof['nativeSize']==[1920,1080]
            and proof['requestedFPS']==60 and proof['encoded']['decodedFrames']==proof['sourceFrames'])

def report(rows,status,active):
    now=datetime.now().astimezone().isoformat(timespec='seconds')
    speech=MEDIA/'work/qwen6.1.log'
    log=speech.read_text(encoding='utf-8',errors='replace') if speech.exists() else ''
    items=sorted({x for x in re.findall(r'^Rendered (\d+-[a-f0-9]+) ',log,re.M)
                  if (MEDIA/'audio/6.1'/(x+'.wav')).is_file()})
    info=dict(updated=now,active=active,status=status,takes=rows,voice=items)
    write(review/'capture-progress.json',json.dumps(info,ensure_ascii=False,indent=2))
    table=''
    for no,(k,v) in enumerate(rows.items()):
        stem=CLIPS[k][1]
        if v=='verified':
            result=f'<a href="../work/ue-native-v1/clips/{stem}.mp4">재생 ↗</a> · 육안 검수 전'
        elif v=='error':
            result=f'<a href="{k}-capture.log">검사 보류 · 기록 ↗</a>'
        else: result=v
        table+=f'<tr><td>{stem}</td><td>{topics[no]}</td><td>{result}</td></tr>'
    count=list(rows.values()).count('verified')
    refresh='<meta http-equiv="refresh" content="45">' if active else ''
    doc=f"""<!doctype html><html lang="ko"><meta charset="utf-8">{refresh}
<meta name="viewport" content="width=device-width, initial-scale=1"><title>6·7장 실습 촬영 현황</title>
<style>body{{font:16px/1.65 'Malgun Gothic',sans-serif;max-width:850px;margin:4vh auto;padding:0 4%;color:#182628;background:#f7f7f3;word-break:keep-all}}
a{{color:#11605a;font-weight:bold}}table{{border-collapse:collapse;text-align:left;width:100%;background:white}}td,th{{padding:12px;border-bottom:1px solid #ccd3d1}}th{{background:#193d3b;color:white}}small{{color:#425654}}h1{{line-height:1.3}}@media(max-width:560px){{td,th{{padding:7px}}body{{font-size:14px}}}}</style>
<a href="../index.html">← 강의 검수표로</a><h1>6·7장 실습 촬영 현황</h1>
<p><b>{html.escape(status)}</b><br>6.1 음성 초벌 {len(items)} / 30장면 · 실습 촬영 자동 검사 통과 {count} / 9개</p>
<table><thead><tr><th>자료</th><th>동작</th><th>실습 원본</th></tr></thead><tbody>{table}</tbody></table>
<p>무음 실습 원본은 언리얼 5.8에서 C++로 동작을 재현합니다. 게임 동작과 해상도, 프레임 간격을 검사한 다음 재생 링크를 표시합니다. 강의 편집과 최종 검수는 별도입니다.</p>
<small>마지막 기록 {now} · 이 화면은 촬영 작업 중 45초마다 갱신됩니다. 음성 수는 마지막 기록 시점까지 생성된 초벌 기준입니다.</small></html>"""
    write(review/'capture-progress.html',doc)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--render',action='store_true')
    ap.add_argument('--minutes',type=int,default=180)
    args=ap.parse_args()
    env=job_env()
    with (BASE/'batch.lock').open('a+b') as handle:
        handle.seek(0)
        msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        proof=audit(stage.ORIGINAL,True)
        write(review/'native-plan.json',json.dumps(proof,ensure_ascii=False,indent=2))
        rows={k:'verified' if checked(k) else '대기' for k in CLIPS}
        if not args.render:
            print('Dry run',rows,busy(),flush=True)
            return
        stop=time.monotonic()+args.minutes*60
        for key in CLIPS:
            if rows[key]=='verified':continue
            while True:
                if time.monotonic()>=stop:
                    report(rows,'자원 대기 종료 · 미촬영분 재개 필요',False)
                    return 2
                reason=busy()
                if not reason:break
                report(rows,reason,True)
                time.sleep(30)
            rows[key]='촬영 및 자동 검사'
            report(rows,'실습 원본 촬영 중',True)
            print('Starting',key,flush=True)
            with (review/(key+'-capture.log')).open('ab') as log:
                rc=subprocess.run([sys.executable,'-B','-X','utf8',HERE/'capture.py',key,'--render'],
                     cwd=REPO,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=CREATE).returncode
            rows[key]='verified' if rc==0 and checked(key) else 'error'
            print(key,rows[key],flush=True)
        failed='error' in rows.values()
        report(rows,'검사 보류 장면 확인 필요' if failed else '실습 원본 촬영과 자동 검사 완료',False)
        return int(failed)

if __name__=='__main__':
    sys.exit(main())
