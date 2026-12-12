from notes3 import *
from collections import Counter
from difflib import SequenceMatcher
import re,csv,io
from html import escape as e
def norm(s):return re.sub('[^가-힣a-z0-9]','',s.lower())
def grams(s):return Counter(s[i:i+3] for i in range(len(s)-2))
def overlap(a,b):
 u,v=grams(a),grams(b)
 return round(200*(u&v).total()/(u.total()+v.total()),1)
def compare():
 out={};table={};pieces=[];buf=io.StringIO();z=csv.writer(buf)
 z.writerow('번호 원본번호 제목 원본주소 원본분량(초) 기존길이(초) 수정길이(초) 2차겹침(%) 3차겹침(%) 최장연속일치(글자) 참고순서 수정순서 공통점 차이'.split())
 for k,r in ref.items():
  old=read(X/f'timeline-{k}.json');new=read(Z/f'timeline-{k}.json')
  def script(t):return norm(''.join(c['ko'] for c in t['cues']))
  cached=V/'review'/f'ref-asr/asr/{k}.json'
  obj=read(cached);assert obj['audio_sha256']==sha(V/'review'/f'ref-asr/chunks/{k}-scene.wav')
  a=norm(obj['text']);b=script(old);c=script(new)
  assert len(a)>70 and min(len(c),len(b))>70
  m=SequenceMatcher(None,a,c,autojunk=False).find_longest_match()
  notes,maps=features(k)
  src=refs/(r['code']+'.analysis.mp4')
  assert sha(src)==r['sourceSha']
  table[k]=dict(title=new['top']+' '+new['bot'],src=src.as_uri(),points=[dict(**q,text=next(c['ko'] for c in new['cues'] if round(c['start']/60,2)==q['sec'])) for q in maps])
  pairs=''.join(f"""<li><button class="point" type="button" onclick="match('{k}',{i})">나란히 보기</button> 원본 약 {q["ref"]}초 → <a href="review.html#{r["code"]}@{q["sec"]}">수정 {q["sec"]}초</a>　{e(q["why"])}</li>""" for i,q in enumerate(maps))
  title=new['top']+' '+new['bot']
  row=out[k]=dict(mapping=maps,code=r['code'],title=title,url=r['url'],v2=overlap(a,b),v3=overlap(a,c),longest=m.size,chars=[len(a),len(b),len(c)],sourceSha=r['sourceSha'],transcriptSha=sha(cached),scriptSha=sha(Z/f'timeline-{k}.json'),**notes)
  z.writerow([k,r['code'],title,r['url'],r['duration'],round(old['frames']/60,3),round(new['frames']/60,3),row['v2'],row['v3'],m.size,*[notes[key] for key in ['before','after','same','diff']]])
  print(k,row['v2'],row['v3'],m.size,c[m.b:m.b+min(m.size,20)],row['chars'])
  pieces.append(f"""<article id="ep{k}"><div class="head"><h2>{k}　{e(title)}</h2><a href="review.html#{r['code']}">수정본 재생 ↗</a></div>
<div class="grid"><div><b>참고　<a href="{r['url']}">{r['code']} ↗</a>　{r['duration']:.1f}초</b><p>{e(notes['before'])}</p></div><div><b>수정　{old['frames']/60:.1f}초 → {new['frames']/60:.1f}초</b><p>{e(notes['after'])}</p></div></div>
<p><b>공통점　</b>{e(notes['same'])}</p><p><b>차이　</b>{e(notes['diff'])}</p><ul>{pairs}</ul><footer>글자 조합 겹침　기존 {row['v2']}%　→　수정 {row['v3']}%　　 가장 길게 이어진 동일 표현　{m.size}자</footer></article>""")
 save(Z/'comparison.json',out)
 (O/'대본비교.csv').write_bytes(buf.getvalue().encode('utf-8-sig'))
 page="""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>게임 개발 실험실 · 대본 비교</title><style>
body{margin:20px auto;max-width:1050px;background:#eef3f9;color:#182436;font:16px/1.65 'Malgun Gothic',sans-serif;word-break:keep-all;padding:0 14px}header,article{border-radius:14px;background:white;padding:20px 28px;margin:16px auto}header{background:#0e2740;color:#fff}a,b{color:#12695d}header a{color:#96ecd1}a{text-decoration:none;font-weight:bold}h1,h2,p{margin:6px 0}h2{font-size:21px}.head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between}.grid{display:grid;grid-template-columns:1fr 1fr;gap:15px;margin:10px auto}.grid div{background:#f1f5fa;padding:14px;border-radius:9px}.grid div+div{background:#e7f5ee}footer{border-top:1px solid #dae3ea;padding-top:9px;margin-top:14px;font-size:14px;color:#465675}article:target{outline:2px solid #169781}nav{display:flex;gap:16px;flex-wrap:wrap}@media(max-width:720px){.grid{grid-template-columns:1fr}article,header{padding:16px}}</style>
<header><nav><a href="review.html">← PC 검수표</a><a href="대본비교.csv">비교 CSV</a></nav><h1>어디까지 같은 설명일까?</h1><p>게임 개발 실험실　/　대표 참고 영상 12편과 2차·3차 대본 비교</p><p>아래에서 나란히 보기를 누르면 두 영상을 해당 지점부터 번갈아 볼 수 있습니다. 각 시각은 설명의 시작을 찾기 위한 근삿값입니다.</p><details><summary style="cursor:pointer">표현 겹침은 어떻게 계산했나요?</summary><p>수치는 원본 자동 전사문과 각 제작 대본에서 한글·영문·숫자만 남긴 뒤, 세 글자씩 한 칸 간격으로 읽어 두 문서가 공유한 조합의 수를 셌습니다. 중복은 적게 등장한 쪽의 횟수만 세고, 그 합의 두 배를 양쪽 전체 조합 수로 나눴습니다.</p><p>인식 오류와 대본 길이의 영향을 받습니다. 주제 일치율이나 법적 판단을 뜻하지 않습니다. 최장 일치는 같은 조건에서 연속으로 일치한 글자 수입니다.</p></details><nav>"""+''.join(f'<a href="#ep{k}">{k}</a>' for k in out)+'</nav></header>'+''.join(pieces)+'</html>'
 side=(Z/'side.html').read_text('utf8').replace('/*PAIRS*/',json.dumps(table,ensure_ascii=False).replace('<',r'\u003c'))
 page=page.replace('</html>',side+'</html>')
 (O/'compare.html').write_bytes(page.encode())
if __name__=='__main__':compare()
