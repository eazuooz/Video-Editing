"""Add topic navigation to the generated four-output review page."""
from pathlib import Path
import html,json,re
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
delivery=read(P/'production/delivery-output.json');page=R/delivery['directory']/'index.html';jobs=read(L/'visual-jobs.json')['jobs'];title={s['id']:s['title'] for s in read(P/'script/narration.ko.json')['scenes']}
items=[];by_id={}
for j in jobs:
 t=2+j['startFrame']/60;stamp=f'{int(t)//60:02}:{int(t)%60:02}';button=f'<button type="button" data-seek="{t:.4f}">{stamp} · {html.escape(title[j["id"]])}</button>';items.append(button);by_id[j['id']]=button
groups=read(P/'production/critical-v2-revision.json')['structure']
navigation=''.join('<details open><summary>'+html.escape(g['title'])+'</summary><div class="chapters">'+''.join(by_id[i] for i in g['scenes'])+'</div></details>' for g in groups)
section='''<!-- TOPIC-NAV-START --><section aria-label="주제별 바로 보기"><h2>주제별 바로 보기</h2><p>전체 검수본입니다. 원하는 부분을 누르면 해당 장면부터 재생합니다.</p><div class="chapters">'''+''.join(items)+'''</div></section><style>.chapters{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:8px}.chapters button{text-align:left;padding:12px;border:1px solid #a7b9b0;border-radius:4px;background:#f2f6f3;color:#132c20;font:inherit;cursor:pointer}.chapters button:hover{background:#dceae2}</style><script>document.querySelectorAll('[data-seek]').forEach(button=>button.addEventListener('click',()=>{const v=document.querySelector('video');v.currentTime=Number(button.dataset.seek);v.play();v.scrollIntoView({behavior:'smooth',block:'center'});}));</script><!-- TOPIC-NAV-END -->'''
s=page.read_text(encoding='utf-8');s=re.sub(r'<!-- TOPIC-NAV-START -->.*?<!-- TOPIC-NAV-END -->','',s,flags=re.S)
section=section.replace('<div class="chapters">'+''.join(items)+'</div>',navigation).replace('<style>','<style>details{margin:16px 0}summary{font-weight:700;cursor:pointer;padding:8px 0}')
s=s.replace('<section><h2>자막 없는 영상</h2>',section+'<section><h2>자막 없는 영상</h2>');page.write_text(s,encoding='utf-8')
print(page)
