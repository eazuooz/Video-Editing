"""Write a restrained local review page and serve seekable native MP4 assets."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import argparse,html,json,re
W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');D=W/'delivery';P=Path(__file__).resolve().parents[1]

def documents():
 style='body{font:18px/1.75 "Malgun Gothic",sans-serif;max-width:1120px;margin:24px auto;padding:0 24px;background:#000;color:#f5f5f5}h1,h2,h3{color:#e8cf83}a{color:#73c7c2}table{border-collapse:collapse;width:100%;font-size:16px}td,th{border:1px solid #6b7280;padding:10px;text-align:left}code{color:#e8cf83}blockquote{border-left:3px solid #73c7c2;padding-left:20px;color:#b8b8b8}nav{margin:24px 0}p{overflow-wrap:anywhere}'
 mapping={'../script/full-script.ko.md':'script.html','scene-plan.json':'scene-plan.json','unity-assets.json':'unity-assets.json','../research/fact-checks.json':'fact-checks.json','rules-comparison.md':'rules.html'}
 def inline(value):
  value=html.escape(value);value=re.sub(r'`([^`]+)`',r'<code>\1</code>',value);value=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',value)
  return re.sub(r'\[([^]]+)\]\(([^)]+)\)',lambda m:f'<a href="{html.escape(mapping.get(html.unescape(m[2]),html.unescape(m[2])),quote=True)}">{m[1]}</a>',value)
 for name,source in [('script',P/'script/full-script.ko.md'),('correspondence',P/'planning/correspondence.md'),('rules',P/'planning/rules-comparison.md')]:
  lines=source.read_text('utf8').splitlines();body=[];table=False;ul=False
  for line in lines:
   if not line.startswith('|') and table:body.append('</tbody></table>');table=False
   if not line.startswith('- ') and ul:body.append('</ul>');ul=False
   if not line.strip():continue
   if line.startswith('|'):
    if re.fullmatch(r'[| :\-]+',line):continue
    cells=[inline(x.strip()) for x in line.strip('|').split('|')]
    if not table:body.append('<table><thead><tr>'+''.join('<th>'+x+'</th>'for x in cells)+'</tr></thead><tbody>');table=True
    else:body.append('<tr>'+''.join('<td>'+x+'</td>'for x in cells)+'</tr>')
   elif line.startswith('#'):
    m=re.match(r'^(#{1,6})\s+(.*)',line)
    if m:body.append(f'<h{len(m[1])}>{inline(m[2])}</h{len(m[1])}>')
   elif line.startswith('- '):
    if not ul:body.append('<ul>');ul=True
    body.append('<li>'+inline(line[2:])+'</li>')
   elif line.startswith('> '):body.append('<blockquote>'+inline(line[2:])+'</blockquote>')
   else:body.append('<p>'+inline(line)+'</p>')
  if table:body.append('</tbody></table>')
  if ul:body.append('</ul>')
  (D/(name+'.html')).write_text('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>얌얌코딩 검수 자료</title><style>'+style+'</style><body><nav><a href="index.html">← 영상 검수</a> · <a href="script.html">전체 대본</a> · <a href="correspondence.html">참고 대응표</a> · <a href="rules.html">규칙 비교</a></nav>'+''.join(body)+'</body></html>',encoding='utf8')
 for source in [P/'planning/scene-plan.json',P/'planning/unity-assets.json',P/'research/fact-checks.json',P/'research/sources.json']:(D/source.name).write_bytes(source.read_bytes())

def page():
 manifest=json.loads((D/'delivery.json').read_text('utf8'));duration=round(manifest['duration']);minutes,seconds=divmod(duration,60)
 checks=json.loads((W/'final-qa/report.json').read_text('utf8')) if (W/'final-qa/report.json').exists() else {}
 status='기술 검수 완료 · 시청 검수 대기' if manifest.get('completeFinalQA') else '최종 검사 진행 중'
 source='<a href="https://www.youtube.com/watch?v=VJwc2hDdOkA" target="_blank" rel="noopener">The Last of Us Part I 셰이더 준비 화면 · JustChill</a>'
 doc='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>셰이더 이야기 · 얌얌코딩 검수</title>
<style>:root{color-scheme:dark;font:18px/1.65 "Malgun Gothic",sans-serif;color:#f5f5f5;background:#000}*{box-sizing:border-box}body{margin:0 auto;max-width:1180px;padding:32px 24px}h1{font-size:clamp(26px,4vw,40px);line-height:1.4;margin:16px 0}h2{font-size:22px;margin:28px 0 12px;color:#e8cf83}.brand{color:#e8cf83;font-weight:700}.meta{color:#b8b8b8;margin:8px 0 24px}video{display:block;width:100%;background:#162026;border:1px solid #6b7280}a{color:#73c7c2;text-underline-offset:4px}.links{display:flex;gap:24px;flex-wrap:wrap;margin:18px 0}ol{padding-left:24px}p{max-width:950px}.hint{border-top:1px solid #6b7280;padding-top:20px;color:#b8b8b8}footer{margin:40px 0 12px;font-size:15px;color:#b8b8b8}button{font:inherit;color:#f5f5f5;background:#162026;border:1px solid #6b7280;padding:10px 18px;cursor:pointer}button:focus-visible,a:focus-visible{outline:2px solid #e8cf83;outline-offset:4px}</style>
<body><div class="brand">얌얌코딩 · 영상 검수</div><h1>게임은 설치했는데,<br>셰이더는 왜 내 PC에서 또 만들까?</h1><p class="meta">__DURATION__ · 1920×1080 · 60fps<br>__STATUS__</p>
<video id="player" controls preload="metadata" playsinline src="shader-journey.captioned.mp4"><track kind="subtitles" srclang="en" label="English" src="shader-journey.en.vtt"></video>
<nav class="links"><a href="shader-journey.captioned.mp4">한글 자막 영상</a><a href="shader-journey.clean.mp4">무자막 영상</a><a href="shader-journey.ko.srt" download>한국어 자막</a><a href="shader-journey.en.srt" download>영어 자막</a></nav><nav class="links"><a href="script.html">전체 대본</a><a href="correspondence.html">참고 영상 ↔ 새 구성</a><a href="rules.html">제작 규칙 비교·보완</a><a href="sources.json">출처 목록</a></nav>
<h2>이번 편의 흐름</h2><p>게임 시작 전 기다림에서 출발해, 같은 캐릭터와 골목이 점·삼각형·색·깊이를 거쳐 한 장면이 되는 과정을 따라갑니다. 물결과 후처리까지 확인한 뒤, 셰이더 컴파일과 캐시가 필요한 이유로 돌아옵니다.</p>
<h2>확인할 부분</h2><ol><li>점과 뼈대의 움직임이 캐릭터 표면으로 이어지는 관계가 자연스럽게 이해되는지</li><li>깊이 검사 전후와 물결의 높이표가 실제 결과와 연결되어 보이는지</li><li>나레이션·자막·화면 변화의 속도가 읽고 이해하기에 편한지</li><li>마지막 컴파일 설명이 처음의 대기 화면 질문에 답하는지</li></ol>
<p class="hint">자료의 측정값과 설명용 도식은 구분했습니다. 실제 게임 화면은 독립적으로 확보한 FHD 자료이며, 시연은 이번 편을 위해 구성한 Unity 장면입니다.</p><footer>영상 자료: __SOURCE__<br>새 검수본이며 아직 YouTube에 업로드하지 않았습니다.</footer></body></html>'''
 doc=doc.replace('<a href="sources.json">출처 목록</a>','<a href="sources.json">출처 목록</a><a href="https://www.yamyamcoding.com/4320b1ff-a61e-81e3-aaa1-cf271a90cca1" target="_blank" rel="noopener">얌얌코딩 위키</a>')
 (D/'index.html').write_text(doc.replace('__DURATION__',f'{minutes}분 {seconds:02d}초').replace('__STATUS__',html.escape(status)).replace('__SOURCE__',source),encoding='utf8')
 for language in ['ko','en']:
  srt=(D/f'shader-journey.{language}.srt').read_text('utf8');vtt='WEBVTT\n\n'+re.sub(r'(\d{2}:\d{2}:\d{2}),(\d{3})',r'\1.\2',srt)
  (D/f'shader-journey.{language}.vtt').write_text(vtt,encoding='utf8')
 documents();print(D/'index.html',flush=True)

class RangeHandler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(D),**kwargs)
 def send_head(self):
  path=Path(self.translate_path(self.path));self.range=None
  if not path.is_file() or 'Range' not in self.headers:return super().send_head()
  size=path.stat().st_size;m=re.fullmatch(r'bytes=(\d*)-(\d*)',self.headers['Range'].strip())
  if not m:return super().send_head()
  lo=int(m[1]) if m[1] else max(0,size-int(m[2]));hi=min(size-1,int(m[2]) if m[1] and m[2] else size-1)
  if lo>hi or lo>=size:self.send_error(416);return None
  f=path.open('rb');f.seek(lo);self.range=(lo,hi);self.send_response(206);self.send_header('Content-Type',self.guess_type(path));self.send_header('Content-Length',str(hi-lo+1));self.send_header('Content-Range',f'bytes {lo}-{hi}/{size}');self.send_header('Accept-Ranges','bytes');self.end_headers();return f
 def copyfile(self,source,output):
  try:
   if self.range is None:return super().copyfile(source,output)
   remain=self.range[1]-self.range[0]+1
   while remain:
    data=source.read(min(262144,remain))
    if not data:break
    output.write(data);remain-=len(data)
  except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
 def log_message(self,format,*args):pass

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--serve',action='store_true');ap.add_argument('--port',type=int,default=9347);a=ap.parse_args();page()
 if a.serve:print(f'http://127.0.0.1:{a.port}/',flush=True);ThreadingHTTPServer(('127.0.0.1',a.port),RangeHandler).serve_forever()
