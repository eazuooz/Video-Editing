"""Finite 6.1 edit. CPU-only, reuses native footage and existing narration. No publishing."""
from pathlib import Path
import time, json, os, shutil, msvcrt, traceback, sys, subprocess, re, html
from PIL import Image
import edit61 as e
from timeline61 import DEST, build, _meter
from voice import HERE, BASE, plan
from datetime import datetime

ROOT=DEST/'reels'
OUT=BASE/'review/6.1-assembly'
def text(p):return p.read_text(encoding='utf8',errors='replace')
def status(message,done=False):
    now=datetime.now().astimezone().isoformat(timespec='seconds')
    print(now,message,flush=True)
    links=' '.join(f'<p><a href="6.1-assembly/6.1.{ext}">{label} ↗</a></p>'
        for ext,label in [('captioned.mp4','한국어 자막 영상'),('clean.mp4','무자막 영상'),
                          ('ko.srt','한국어 자막'),('en.srt','영어 자막')]) if done else ''
    doc=f"""<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>6.1 강의 편집</title><style>body{{background:#f7f7f3;color:#172626;font:17px/1.7 'Malgun Gothic',sans-serif;word-break:keep-all;max-width:740px;margin:5vh auto;padding:0 5%}}a{{color:#0c6155;font-weight:bold}}h1{{line-height:1.3}}small{{color:#4b615d}}</style>
<a href="../index.html">← 강의 대조표</a><h1>{html.escape(json.loads(text(HERE/'episodes'/'6.1.json'))['title'])}</h1><p>{html.escape(message)}</p>{links}
<p><a href="6.1-opening.mp4">도입부 시안</a>　<a href="6.1-placement/6.1.captioned.mp4">카메라와 공 배치</a>　<a href="capture-progress.html">실습 촬영 현황</a></p>
<small>마지막 기록 {now} · 새로고침하면 최근 상태가 보입니다. 이전 시안은 편집 비교용입니다. <a href="../index.html#ep-6.1">장면을 선택해 검수본 재생</a></small></html>"""
    p=BASE/'review/assembly-status.tmp'
    p.write_text(doc,encoding='utf8')
    p.replace(p.with_suffix('.html'))

def wait_for(condition,msg):
    announced=False
    while not condition():
        if time.monotonic()>until:raise RuntimeError(msg+' timeout')
        if not announced:status(msg);announced=True
        time.sleep(18)

def emitted(n):
    lines=text(BASE/'work/qwen6.1.log')
    return all(wav.is_file() and ('Rendered '+wav.stem+' ') in lines for _,wav in plan('6.1')[:n])

def native():
    if e.NATIVE.exists() and e.NATIVE.with_suffix('.json').is_file():
        time.sleep(1)
        e.check_clip()
        return True
    info=e.read(BASE/'review/capture-progress.json')
    if not info['active'] or info['takes']['c61']=='error':
        raise RuntimeError('Missing 6.1 proof. See review/c61-capture.log')
    return False

def make_piece(rows,workspace,region):
    key='%02d-%02d'%(rows[0]['scene'],rows[-1]['scene'])
    token=json.dumps([rows,region,[e.digest(HERE/x) for x in (
         'opening.py','visual61.py','edit61.py','episodes/6.1-focus.json','episodes/6.1.json')],
         e.digest(e.NATIVE) if region else None],sort_keys=True)
    d=ROOT/(key+'-'+e.hashlib.sha256(token.encode('utf8')).hexdigest()[:12])
    if d.exists():
        for name,a in e.read(d/'verification.json')['files'].items():
            assert a['sha256']==e.digest(d/name)
        return d
    status(key.replace('-','~')+'번 장면 편집 중 · 자막본과 무자막본')
    e.render(rows,workspace,d,region,piece=True)
    return d

def main():
    if OUT.exists():
        assert (OUT/'verification.json').is_file()
        status('가편집 생성 완료 · 최종 검수 전',True)
        return
    assert shutil.disk_usage(BASE).free>8*2**30
    pieces={}
    reuse='--resume-checked-reels' in sys.argv
    if reuse:
        from paper61 import teaching_reels
        rows=e.read(DEST/'timeline.json')
        pieces=teaching_reels(rows)
    for lo,hi in ([] if reuse else [(2,19),(20,23),(25,30)]):
        wait_for(lambda:emitted(hi),f'{hi}번까지 내레이션 생성 대기')
        rows=build(hi)
        workspace=DEST if hi==30 else DEST/'test'
        selection=rows[lo-1:hi]
        pieces[lo]=(selection,make_piece(selection,workspace,None))
    wait_for(native,'도입과 비교 실습에 필요한 원본 1080p60 촬영 대기')
    status('실습 원본에서 안내 문구의 위치와 표시 시간 검사 중')
    region=e.locate()
    for n in (1,24):
        sel=rows[n-1:n]
        pieces[n]=(sel,make_piece(sel,DEST,region))
    status('30장면 연결과 두 영상 전체 재생 검사 중')
    dest=mux(rows,pieces,region,DEST,e.NATIVE,True)
    dest.rename(OUT)
    status('30장면 가편집 완료 · 자막 타이밍과 문장 끝 청취 검수 전',True)
    subprocess.run([sys.executable,'-B','-X','utf8',HERE/'review.py'],check=True,creationflags=e.CREATE)

def mux(rows,pieces,region,job,origin,native):
    assert [r for k in sorted(pieces) for r in pieces[k][0]]==rows

    count=sum(r['frames'] for r in rows)
    dest=job/('deliver-'+str(time.time_ns()))
    dest.mkdir()
    files={}
    for kind in ('captioned','clean'):
        name='6.1.'+kind+'.mp4'
        manifest=job/('concat-'+kind+'.txt')
        lines=['ffconcat version 1.0']
        for k in sorted(pieces):
            group,d=pieces[k]
            lines.extend(["file '"+(d/name).as_posix()+"'",'duration %.9f'%(sum(r['frames'] for r in group)/60)])
        manifest.write_text('\n'.join(lines)+'\n',encoding='utf8')
        e.run(['ffmpeg','-v','error','-nostdin','-n','-copyts','-f','concat','-safe','0','-i',manifest,'-i',DEST/'mix.wav',
               '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',dest/name])
        files[name]=e.inspect(dest/name,count)
        files[name]['meter']=_meter(dest/name)
        timestamps=e.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',dest/name]).decode()
        points=sorted(map(float,timestamps.split()))
        assert len(points)==count and all(abs(t-i/60)<.0001 for i,t in enumerate(points))
    for lang in ['ko','en']:
        p=dest/f'6.1.{lang}.srt'
        shutil.copyfile(DEST/(lang+'.srt'),p)
        assert text(p).count('-->')==150
        files[p.name]=dict(sha256=e.digest(p))
    for name in ['timeline.json','audio-qa.json']:shutil.copyfile(DEST/name,dest/name)
    sheet=Image.new('RGB',(1920,2160))
    for k in sorted(pieces):
        group,d=pieces[k]
        with Image.open(d/'sample.jpg') as src:
            for i,r in enumerate(group):
                a=i%4*480;b=i//4*270;j=r['scene']-1
                sheet.paste(src.crop((a,b,a+480,b+270)),(j%4*480,j//4*270))
    sheet.save(dest/'sample.jpg',quality=92)
    evidence=dict(episode='6.1',files=files,frames=count,allTimestamps=True,
             region=region,sourceSHA256=e.digest(origin),isNative=native,status='rough cut, listening and visual QA pending')
    (dest/'verification.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
    return dest

if __name__=='__main__':
    assert 'D:'==os.environ['TEMP'][:2].upper()
    ROOT.mkdir(parents=True,exist_ok=True)
    until=time.monotonic()+3*3600
    with (DEST/'assembly.lock').open('a+b') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:main()
        except Exception:
            (BASE/'review/assembly-failure.txt').write_text(traceback.format_exc(),encoding='utf8')
            status('편집 보류 · 촬영 기록과 편집 오류 확인 필요')
            raise
