"""Build an honest local script/storyboard review, not a final-video receipt."""
from pathlib import Path
import hashlib, html, json
R=Path(__file__).resolve().parents[3]
P=R/'projects/ai-clones-real-risk'; L=P/'production/local'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
esc=html.escape
script=read(P/'script/narration.ko.json')
manifest=read(P/'project.json')
cards=[]
for s in script['scenes']:
    poster=L/f"graphics/ai-clones-poster-v2-{s['id']}.jpg"
    assert poster.is_file(), poster
    lines=''.join('<p>'+esc(line)+'</p>' for line in s['lines'])
    cards.append(f'''<article id="s{s['id']}"><h2><span>{s['id']}</span> {esc(s['title'])}</h2>
<img src="local/graphics/{poster.name}" alt="{esc(s['title'])} 설명 화면" loading="lazy" width="1920" height="1080">
<div class="speech">{lines}</div></article>''')
nav=''.join(f'<a href="#s{s["id"]}">{s["id"]} {esc(s["title"])}</a>' for s in script['scenes'])
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 복제와 인디게임 · 대본 및 장면 구성</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#080e0b;color:#eef3ec;font-family:"Malgun Gothic",sans-serif;line-height:1.8}main{max-width:1180px;margin:auto;padding:28px 20px 90px}h1{font-size:32px;line-height:1.4;color:#efcf79}h2{font-size:24px;margin:0 0 16px}h2 span{color:#7bcdc1;margin-right:12px}a{color:#7bcdc1}p{margin:0 0 18px}.notice{border-left:4px solid #efcf79;padding:16px 22px;background:#111d15;margin:25px 0}nav{display:grid;grid-template-columns:repeat(2,1fr);gap:6px 22px;margin:25px 0}nav a{text-decoration:none}article{padding:32px 0;border-top:1px solid #46564b}img{display:block;width:100%;height:auto;border:1px solid #46564b}.speech{max-width:920px;margin:24px auto 0;font-size:18px}.meta{color:#afbcb3}@media(max-width:650px){h1{font-size:25px}h2{font-size:21px}main{padding:20px 12px}.speech{font-size:17px}nav{grid-template-columns:1fr}}
</style><main>'''
page+=f'<p class="meta">얌얌코딩 · 2026-12-01 · 제작 중</p><h1>{esc(manifest["titles"]["ko"])}</h1>'
page+='''<div class="notice"><strong>대본·장면 구성 확인용</strong><br>16개 장면의 대본과 설명 화면입니다. 최종 영상 검수본은 아직 아닙니다. 음성 생성·음성에 맞춘 편집·자막·최종 음량 및 재생 검사가 남아 있습니다. 현재 화면의 단계별 표시 시간은 예상치입니다.</div>
<p>실제 게임 예시: Way Too Many Fish! · Desktop Cat Cafe · 모여봐요 동물의 숲. 도입과 해당 설명에는 실제 움직이는 1080p 영상을 배치하고, 아래 그림은 그 뒤에 이어질 분석 화면입니다.</p>
<p><a href="../planning/outline.md">전체 대본 문서</a> · <a href="https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124">동반 위키 글</a></p>'''
page+='<nav>'+nav+'</nav>'+''.join(cards)+'</main></html>'
target=P/'production/storyboard-review.html';target.write_text(page,encoding='utf-8')
receipt={'stage':'preproduction-storyboard-only','sceneCount':len(cards),'scriptSha256':hashlib.sha256((P/'script/narration.ko.json').read_bytes()).hexdigest(),'pageSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'finalVideoAvailable':False,'ttsGenerated':False,'humanApproval':False}
(L/'storyboard-review.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(target)
