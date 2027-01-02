"""Loopback-only video player and companion notes. Only the final four files are served."""
import http.server,json,pathlib,re,html,sys
from urllib.parse import urlsplit
import chapters as guide
p=pathlib.Path(__file__).resolve().parent
proj=p.parent
model='model' in sys.argv
lesson='lesson' in sys.argv or model
episode=p/'local'/('model-v3' if model else 'lesson-v2' if lesson else 'tutorial')
out=(episode/'delivery/output' if lesson else p.parents[2]/'output')/proj.name
timing=episode/'edit/timing.json'

def compare(ts):
 if not lesson:return ''
 row=next(r for r in ts if r['key']=='35')
 # The source captures start on 7 in this quarter-speed segment. The first visible
 # bursts are 18 and 37. Seek to an interior frame of each four-frame hold.
 first=row['first']+(18-7)*4+1
 assert first+24*4<row['first']+151
 return f'''<div id="comparison" data-frame="{first}">
 <div class="seektitle"><strong>무릎과 꿀을 한 프레임씩 비교하기</strong><output id="readout" for="scrub">0 / 24</output></div>
 <div class="controls"><button id="prev" aria-label="이전 프레임">−1</button>
 <input type="range" min="0" max="24" value="0" step="1" id="scrub" aria-label="왼쪽 꿀이 나타난 뒤 경과한 캡처 프레임">
 <button id="next" aria-label="다음 프레임">+1</button></div>
 <div class="controls"><button data-step="0">왼쪽 시작</button><button data-step="18">오른쪽 직전</button><button data-step="19">오른쪽 시작</button></div>
 <p id="moment" aria-live="polite">버튼을 누르면 비교 장면에서 멈춰요. 60fps로 촬영한 한 프레임은 약 0.017초예요.</p></div>'''
def page():
 ts=json.loads(timing.read_text(encoding='utf8'))['rows']
 chapters=[(1,'같은 공격의 두 가지 타이밍'),(7,'GitHub와 가이드 열기'),(9,'시트에서 3D 모델로'),(13,'장갑의 빈 공간 고치기'),(16,'셀 셰이딩과 색상'),(19,'리깅과 발바닥 고정'),(23,'꿀이 터지는 이펙트'),(29,'설치와 연습 모드'),(33,'Burst 코드 수정'),(35,'0초와 0.32초 비교'),(37,'오늘의 세 가지 기준')]
 if lesson:chapters=[(i,ko) for i,ko,_ in guide.chapters(ts)]
 buttons=''
 for i,name in chapters:
  start=ts[i-1]['first']/60; t=int(start)
  key=html.escape(str(ts[i-1]['key']),quote=True)
  buttons+=f'<button data-at="{start:.6f}" data-part="{key}"><time>{t//60:02}:{t%60:02}</time>{name}</button>'
 text=(p/'practical.md').read_text(encoding='utf8')
 if model:
  intro,rest=text.split('## 먼저 3번 기술을 직접 써 보기',1)
  text=intro+(p/'model_practical.md').read_text(encoding='utf8').strip()+'\n\n## 먼저 3번 기술을 직접 써 보기'+rest
 def mark(t):
  s=html.escape(t)
  s=re.sub(r'\[([^]]+)\]\((https://[^)]+)\)',r'<a href="\2" target="_blank" rel="noopener">\1 ↗</a>',s)
  s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
  return re.sub(r'\x60([^\x60]+)\x60',r'<code>\1</code>',s)
 blocks=''
 for a in text.split('\n\n')[1:]:
  if a.startswith('##'):blocks+='<h3>'+mark(a.lstrip('# '))+'</h3>'
  elif a.startswith(chr(96)*3) or a.startswith('>'):
   code=a.startswith(chr(96)); txt='\n'.join(a.splitlines()[1:-1]) if code else a[2:]
   blocks+='<section><pre>'+html.escape(txt)+'</pre><button class="copy">복사</button></section>'
  elif a.startswith('|'):
   blocks+='<table>'+''.join('<tr>'+''.join('<td>'+mark(s.strip())+'</td>' for s in row[1:-1].split('|'))+'</tr>' for row in a.splitlines() if '---' not in row)+'</table>'
  elif a.strip():blocks+='<p>'+mark(a)+'</p>'
 lab=(p/('model_lab.html' if model else 'helmet.html')).read_text(encoding='utf8')
 title=html.escape(json.loads((proj/'project.json').read_text(encoding='utf8'))['title'])
 return ('''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>얌얌코딩 · Honey Greenhouse</title><style>
*{box-sizing:border-box}body{background:#0b1414;color:#eef7f2;font:16px/1.75 "Malgun Gothic",sans-serif;margin:0 auto;padding:3vw 4vw 10vw;max-width:1560px;word-break:keep-all;overflow-wrap:anywhere}
a,time{color:#89e2cb}h1,h2,h3{line-height:1.35}h1{font-size:clamp(24px,3.5vw,43px);letter-spacing:-.04em;margin:.5em 0 .8em}
b,h3{color:#ffd166}main{display:grid;grid-template-columns:minmax(0,1fr) 312px;gap:24px}video{display:block;width:100%;aspect-ratio:16/9;background:#172321}nav{display:flex;flex-direction:column;justify-content:flex-start}
button{background:transparent;border:0;border-bottom:1px solid #304440;color:inherit;font:inherit;cursor:pointer;text-align:left;padding:8px 10px}button:hover,button.on{background:#203632}button.on{color:#ffd166}time{margin-right:15px;font:15px monospace}
aside{margin:12px 0;display:flex;flex-wrap:wrap;gap:20px}article{max-width:915px;margin-top:50px}article p{color:#d3e0dd}h3{margin:34px 0 12px;font-size:22px}code{color:#ffd166}section{padding:20px;background:#172928;border-left:4px solid #78ddc8}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;margin:0 0 6px}button.copy{color:#89e2cb;padding:3px 0}td{padding:10px 14px;border-bottom:1px solid #36534f}tr:first-child{color:#ffd166}table{border-collapse:collapse}@media(max-width:950px){main{display:block}nav{margin-top:12px}td{padding:7px 4px}body{font-size:15px}}
</style><b>얌얌코딩　/　Honey Greenhouse 실습</b><h1>'''+title+'''</h1><main><div>
<style>
h1{font-size:clamp(21px,2.82vw,38px);text-wrap:balance}
#comparison{margin:16px 0 22px;border-block:1px solid #405856;padding:12px 0}
.seektitle,.controls{display:flex;gap:12px;align-items:center}
.seektitle{justify-content:space-between;font-size:17px;color:#ffd166}
#readout{font:16px monospace;white-space:nowrap}
.controls input{flex:1;min-width:0;accent-color:#ffd166;cursor:pointer}
.controls button{color:#89e2cb;padding:5px 10px;min-height:42px;text-align:center;font-weight:700}
.controls button:disabled{color:#78938b;cursor:default}
#moment{margin:9px 0 0;color:#ecf4ef;font-size:15px;min-height:1.75em}
nav button{padding-block:6px;font-size:15px}nav time{margin-right:10px}
@media(max-width:520px){.seektitle,.controls{gap:5px}.controls button{padding-inline:6px}.seektitle{font-size:15px}}
</style>
<video controls playsinline preload="metadata" src="captioned.mp4"></video>'''+compare(ts)+'''
<aside><a href="captioned.mp4">자막 영상</a><a href="clean.mp4">무자막 영상</a><a download href="ko.srt">한국어 SRT</a><a download href="en.srt">English SRT</a><a href="#helmet">헬멧 실습 ↓</a>'''+('<a href="#portrait">입 비율 실습 ↓</a>' if model else '')+'''<a href="#tips">프롬프트 ↓</a></aside></div>
<nav aria-label="강의 목차">'''+buttons+'''</nav></main><article>'''+lab+'''<h2 id="tips">설치 명령과 한국어 프롬프트</h2>'''+blocks+'''</article>
<script>
let v=document.querySelector('video'),list=Array.from(document.querySelectorAll('[data-at]'));
const panel=document.getElementById('comparison');
if(panel){
 const first=Number(panel.dataset.frame),scrub=panel.querySelector('#scrub');
 const prev=panel.querySelector('#prev'),next=panel.querySelector('#next');
 const moment=panel.querySelector('#moment'),initial=moment.textContent;
 const jumps=Array.from(panel.querySelectorAll('[data-step]'));
 const readout=document.getElementById('readout');
 function step(value){
  const j=Math.min(24,Math.max(0,value));
  v.pause();
  v.currentTime=(first+4*j+.5)/60;
  scrub.value=j;
  prev.disabled=j===0;next.disabled=j===24;
  readout.textContent=j+' / 24';
  for(const btn of jumps)btn.classList.toggle('on',Number(btn.dataset.step)===j);
  moment.textContent=j===0?'맨 왼쪽에서 꿀이 올라오기 시작해요. 양쪽 무릎은 같은 자세예요.':
    j<19?'왼쪽 효과가 나온 지 '+j+'프레임. 오른쪽은 자세가 먼저 낮아져요.':
    j===19?'19프레임 뒤에 오른쪽 꿀이 처음 보여요. 왼쪽 시작 버튼을 눌러 무릎의 높이를 비교해 보세요.':
    '이제 양쪽에 꿀이 보여요. 양쪽 효과의 높이가 얼마나 다른가요?';
 }
 scrub.oninput=()=>step(Number(scrub.value));
 prev.onclick=()=>step(Number(scrub.value)-1);next.onclick=()=>step(Number(scrub.value)+1);
 for(const btn of jumps)btn.onclick=()=>step(Number(btn.dataset.step));
 v.addEventListener('play',()=>{moment.textContent=initial;for(const btn of jumps)btn.classList.remove('on')});
}
for(let b of list)b.onclick=()=>{v.currentTime=Number(b.dataset.at);v.play();v.scrollIntoView({block:'nearest'})};
const requested=new URLSearchParams(location.search).get('part');
const selected=list.find(el=>el.dataset.part===requested);
if(selected){
 const jump=()=>{v.currentTime=Number(selected.dataset.at)+.04};
 if(v.readyState>=1)jump();else v.addEventListener('loadedmetadata',jump,{once:true});
}
if(location.hash==='#portrait' && document.querySelector('#portrait'))document.querySelector('#portrait').open=true;
v.ontimeupdate=()=>{let cur=list.filter(b=>+b.dataset.at<=v.currentTime+.01).pop();for(let b of list)b.classList.toggle('on',cur===b)};
for(let b of document.querySelectorAll('button.copy'))b.onclick=async()=>{
 let name=b.textContent,txt=b.previousElementSibling;
 try{await navigator.clipboard.writeText(txt.textContent);b.textContent='복사 완료'}
 catch{let range=document.createRange();range.selectNodeContents(txt);getSelection().removeAllRanges();getSelection().addRange(range);b.textContent='선택한 내용을 복사해 주세요'}
 setTimeout(()=>b.textContent=name,1800)
};
</script></html>''').encode()
class Serve(http.server.BaseHTTPRequestHandler):
 def do_HEAD(self):self.do_GET()
 def do_GET(self):
  k=urlsplit(self.path).path[1:]
  if k in ('','index.html'):
   b=page();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers()
   if self.command=='GET':self.wfile.write(b)
   return
  if k not in ('clean.mp4','captioned.mp4','ko.srt','en.srt'):return self.send_error(404)
  f=out/(proj.name+'.'+k)
  size=f.stat().st_size;start,end=0,size-1
  m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
  if m:
   start=int(m[1]);end=min(end,int(m[2] or end))
   if end<start:return self.send_error(416)
  self.send_response(206 if m else 200)
  if m:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
  self.send_header('Accept-Ranges','bytes')
  self.send_header('Content-Type','video/mp4' if k.endswith('.mp4') else 'text/plain; charset=utf-8')
  self.send_header('Content-Length',str(end+1-start));self.end_headers()
  if self.command=='HEAD':return
  with f.open('rb') as fp:
   fp.seek(start);left=end-start+1
   try:
    while left:
     chunk=fp.read(min(left,512*1024))
     if not chunk:break
     self.wfile.write(chunk);left-=len(chunk)
   except (ConnectionError,OSError):pass
if __name__=='__main__':
 if 'offline' in sys.argv:
  data=page().decode('utf8')
  for key in ('captioned.mp4','clean.mp4','ko.srt','en.srt'):
   assert (out/(proj.name+'.'+key)).is_file()
   data=data.replace('"'+key+'"','"'+proj.name+'.'+key+'"')
  (out/'practice.html').write_text(data,encoding='utf8')
 else:http.server.ThreadingHTTPServer(('127.0.0.1',9390 if model else 9387 if lesson else 9386),Serve).serve_forever()
