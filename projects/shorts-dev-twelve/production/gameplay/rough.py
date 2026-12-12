from edit import *
from compare import norm,overlap
from html import escape as e
def rough():
 frames=[]
 notes=read(X/'notes.json')
 for k,(cuts,ends,shots) in plans.items():
  r=ref[k];tl=read(H/f'timeline-{k}.json')
  old=norm(''.join(c['ko'] for c in tl['cues']))
  a=norm(read(Q/f'ref-asr/asr/{k}.json')['text'])
  links=[];labels=[];guesses=[]
  for j,(src,start,stop) in enumerate(shots):
   md=read(G/(src+'.json'));file=G/md['name']
   links.append(f'<a target="_blank" href="{file.as_uri()}#t={start},{stop}">실제 화면 {j+1} ↗</a>')
   labels.append(e(extra[k]['tags'][j]))
  for sec,idx,t in read(X/'mapping.json')[k]:
   if type(idx)==int:
    t0=tl['cues'][idx]['start']/60
    target=f'<a target="_blank" href="{(B/"output"/k/"captioned.mp4").as_uri()}#t={t0:.2f}">시연 {t0:.1f}초</a>'
   else:target=links[int(idx[1])]
   guesses.append(f'<li>참고 {sec}초 → {target}　{e(t)}</li>')
  n=notes[k]
  frames.append(f"""<article id="ep{k}"><h2>{k}　{e(tl['top']+' '+tl['bot'])}</h2>
<a target="_blank" href="{r['url']}">참고 {r['code']} ↗</a>　<a target="_blank" href="{(B/'output'/k/'captioned.mp4').as_uri()}">기존 검수본 ↗</a>　기존 대본의 글자 조합 겹침 {overlap(a,old)}%
<p><b>참고</b>　{e(n['before'])}</p><p><b>수정 설계</b>　{e(n['after'])}</p><p>{e(n['same'])} {e(n['diff'])}</p>
<ul>{''.join(guesses)}</ul><div>{'　'.join(links)}</div><p>{' → '.join(labels)}</p></article>""")
 page="""<!doctype html><html lang="ko"><meta charset="utf-8"><title>12편 참고 대본과 게임 장면 대조</title>
<style>body{margin:auto;max-width:980px;background:#eef3f8;color:#14283a;font:16px/1.7 Malgun Gothic,sans-serif;padding:18px;word-break:keep-all}header,article{border-radius:14px;padding:18px 28px;background:white;margin:14px auto}h2,h1,p{margin:8px auto}a,b{color:#147264;font-weight:bold}a{text-decoration:none}header{background:#123050;color:white}nav a{color:#8fedd0}div{border-top:1px solid #d7e0ed;padding-top:12px}article:target{outline:2px solid #147264}</style><header><h1>참고 대본과 게임 장면 대조</h1><p>12편 편집 설계　/　시각은 참고 영상과 기존 시연 기준입니다. 실제 게임 화면은 소리가 없는 별도 소스입니다. 수정본의 최종 시각은 렌더 후 검수표에서 확인합니다.</p><p>글자 조합 겹침은 참고 음성의 자동 전사문과 기존 대본에서 공백·기호를 제외하고 연속 세 글자의 공통 출현 횟수를 두 배 한 뒤 전체 출현 횟수의 합으로 나눈 값입니다. 인식 오류의 영향을 받습니다.</p><nav>"""+'　'.join(f'<a href="#ep{k}">{k}</a>' for k in episodes)+'</nav></header>'+''.join(frames)+'</html>'
 (Q/'source-comparison.html').write_bytes(page.encode())
 print('12 previews',len(frames),sha(Q/'source-comparison.html'))
if __name__=='__main__':rough()
