"""Serve the new version independently of the preserved baseline review."""
import sys,json,re,html,argparse,shutil
from pathlib import Path
from http.server import ThreadingHTTPServer
from prepare import ROOT,WORK,save
from assemble_revision import BASE,D,E,read,sha,ff
sys.path.insert(0,str(ROOT/'projects/reference-video-20261210/production'))
import review
review.W=WORK;review.D=D

def page():
    review.documents();manifest=read(D/'delivery.json');timing=read(BASE/'edit/timing.json')
    script=read(ROOT/'projects/reference-video-20261210/script/narration.ko.json')['segments']
    chapters=[];seen=set()
    for row,spoken in zip(timing['scenes'],script,strict=True):
        name=spoken['chapter']
        if name in seen:continue
        seen.add(name);t=row['start'];chapters.append(f'<button onclick="const v=document.querySelector(\'video\');v.currentTime={t};v.play()">{int(t)//60}:{int(t)%60:02} {html.escape(name)}</button>')
    for lang in ['ko','en']:
        srt=(D/f'shader-journey.{lang}.srt').read_text('utf8');(D/f'shader-journey.{lang}.vtt').write_text('WEBVTT\n\n'+re.sub(r'(\d{2}:\d{2}:\d{2}),(\d{3})',r'\1.\2',srt),encoding='utf8')
    for name,source in [('before',BASE/'delivery/shader-journey.captioned.mp4'),('after',D/'shader-journey.captioned.mp4')]:
        ff(['-ss',2,'-i',source,'-t',30,'-vn','-c:a','pcm_s16le',D/(name+'-audio.wav')],'preview-'+name)
    complete=manifest.get('completeFinalQA',False);status='기술 검사 완료 · 시청 검수 대기' if complete else '영상 완성 · 최종 검사 진행 중'
    doc='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>셰이더 · 언리얼 수정본 검수</title>
<style>:root{color-scheme:dark;background:#080e0d;color:#f1f3ec;font:18px/1.65 "Malgun Gothic",sans-serif}body{max-width:1180px;margin:32px auto;padding:0 24px}h1{font-size:clamp(26px,4vw,42px);line-height:1.4}h2,.brand{color:#e8cf83}h2{font-size:23px}video{display:block;width:100%;background:#000}audio{max-width:100%}nav{display:flex;gap:16px;flex-wrap:wrap;margin:20px 0}a{color:#73c7c2}button{font:inherit;background:#14201e;color:#f1f3ec;border:1px solid #53645e;padding:8px 12px;cursor:pointer}table{width:100%;border-collapse:collapse}td,th{padding:12px;border-bottom:1px solid #384942;text-align:left}.muted,footer{color:#adbbb5}footer{font-size:15px;margin:36px 0}a:focus-visible,button:focus-visible{outline:2px solid #e8cf83}</style>
<body><p class="brand">얌얌코딩 · 언리얼 수정본</p><h1>게임은 설치했는데,<br>셰이더는 왜 내 PC에서 또 만들까?</h1><p class="muted">10분 01초 · 1080p · 60fps · __STATUS__</p>
<video controls playsinline preload="metadata" src="shader-journey.captioned.mp4"><track kind="subtitles" srclang="en" label="English" src="shader-journey.en.vtt"></video>
<nav><a href="shader-journey.captioned.mp4">한글 자막 영상</a><a href="shader-journey.clean.mp4">무자막 영상</a><a download href="shader-journey.ko.srt">한글 자막</a><a download href="shader-journey.en.srt">영어 자막</a><a href="script.html">전체 대본</a><a href="qa.json">검사 결과</a></nav>
<nav>__CHAPTERS__</nav><h2>바뀐 부분</h2><table><thead><tr><th>항목</th><th>확인할 내용</th></tr></thead><tbody>
<tr><td>언리얼 화면</td><td>같은 캐릭터의 표면·정점·뼈·삼각형과, 골목의 색·깊이가 이어지는지</td></tr>
<tr><td>실제 데이터</td><td>뼈의 가중치, UV 위치, 물결 높이표가 결과 화면과 연결되는지</td></tr>
<tr><td>목소리</td><td>문단이 바뀌어도 목소리가 지나치게 커지거나 작아지지 않는지</td></tr>
<tr><td>배경 소리</td><td>게임 소리를 기존보다 5dB 낮추고, 말할 때 추가로 줄여 설명이 잘 들리는지</td></tr></tbody></table>
<h2>같은 30초 음성 비교</h2><p>같은 기기 음량으로 비교해 주세요. 위 플레이어를 멈추고 하나씩 재생하면 됩니다.</p><p>이전 <audio controls preload="none" src="before-audio.wav"></audio></p><p>수정 <audio controls preload="none" src="after-audio.wav"></audio></p>
<p class="muted">원래 대본·설명 순서·한영 자막을 유지했습니다. 그리기 순서 비교 두 컷은 검증된 Unity 시연을 보존했습니다. 물결은 GPU 컴퓨트 계산값을 언리얼에서 재생하며, 블룸·피사계 심도 도식은 원리를 보여 주는 합성입니다. 아직 YouTube에 업로드하지 않았습니다.</p>
<footer>자료: <a href="https://www.youtube.com/watch?v=VJwc2hDdOkA">The Last of Us Part I 준비 화면 · JustChill</a> · 기존 MC Sample 캐릭터/애니메이션 · <a href="https://polyhaven.com/license">Powered by Poly Haven · CC0</a><br><a href="sources.json">세부 출처</a> · <a href="https://www.yamyamcoding.com/4320b1ff-a61e-81e3-aaa1-cf271a90cca1">얌얌코딩 위키</a></footer></body></html>'''
    (D/'index.html').write_text(doc.replace('__STATUS__',status).replace('__CHAPTERS__',''.join(chapters)),encoding='utf8')
    if (WORK/'final-qa/report.json').exists():shutil.copy2(WORK/'final-qa/report.json',D/'qa.json')
    save(D/'sources.json',{'baselineSources':read(ROOT/'projects/reference-video-20261210/research/sources.json'),'textures':read(Path(__file__).parent/'texture-sources.json'),'tree':read(Path(__file__).parent/'tree-source.json'),'hdr':read(WORK/'textures/hdr-source.json'),'compute':read(WORK/'wave-compute.json'),'nativeCharacter':'Existing licensed MC Sample, assets remain in GameAnimationSample project','footageNotes':manifest['notes']})
    print('http://127.0.0.1:9348/',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--serve',action='store_true');a=ap.parse_args();page()
    if a.serve:ThreadingHTTPServer(('127.0.0.1',9348),review.RangeHandler).serve_forever()
