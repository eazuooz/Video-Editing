"""Refresh metadata from this revision's measured timeline; preserve credits/footer."""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
m=read(P/'project.json');jobs=read(L/'visual-jobs.json');assert jobs['measured']
rows=read(P/'planning/production-plan.json')['chapters'];titles={r['id']:r['title'] for r in rows}
en={
'01':'Is a publishing deal necessarily good news?', '02':'The gap between sales and what developers retain',
'12':'Northend Games: where USD 560,000 went','13':'Rise of Industry: debt after commercial success',
'13a':'DragonSword: payment and termination','13b':'The dispute over releasing the game again',
'03a':'NEOWIZ: the released-game count','03b':'Three major sales milestones','03c':'Sales versus developer operating profit',
'21':'Why a small team still chooses a publishing deal','25':'A first contract versus repeated negotiating experience',
'03':'Distinguishing publishers and support programs','04':'Why experienced professionals choose publishing',
'03d':'NEOWIZ combines internal development and publishing','05':'Reusable expertise and commercial rights',
'20':'Slotbound and alternatives to a full publishing deal','06':'Publisher recoupment versus developer survival',
'07':'MG, revenue share and recoupment','08':'Following KRW 1 billion in sales','09':'Fifty-fifty, but only KRW 150 million?',
'10':'Additional settlement versus total cash received','11':'Who controls recoupable spending?',
'14':'Turn marketing promises into obligations','15':'Ownership versus exclusive licensing','16':'Who pays while launch is delayed?',
'17':'Platforms and cross-collateralization','18':'The right to verify settlement statements','19':'Termination and an operational exit',
'22':'Compare offers on one page','23':'Protect the team, not just the deal','24':'Three points to remember before signing'}
intro={
'ko':'퍼블리싱 계약을 맺었다는 소식, 정말 좋은 일일까요? 실제 정산과 손실·분쟁 사례에서 출발해, 개발팀이 계약을 선택하는 이유와 첫 계약의 협상 문제를 살펴봅니다. 이어 매출이 공제·회수·배분되는 순서를 계산하고, 개발사가 지켜야 할 돈과 권리를 정리합니다.',
'en':'Is a publishing deal necessarily good news for an indie team? Starting with disclosed settlements, losses and disputes, we examine why teams still choose publishing, how unequal contract experience affects negotiation, how revenue is deducted and recouped, and which financial and rights terms developers need to protect.'}
for lang in ['ko','en']:
 f=P/f'publishing/upload-description.{lang}.txt';s=f.read_text(encoding='utf-8')
 s=intro[lang]+s[s.index('\n\n'):]
 chapters=[]
 for j in jobs['jobs']:
  t=0 if j['id']=='01' else int(2+j['startFrame']/60)
  chapters.append(f'{t//60:02}:{t%60:02} '+(titles[j['id']] if lang=='ko' else en[j['id']]))
 s,n=re.subn(r'(?m)^00:00 .*?(?=\n\n)',lambda _:'\n'.join(chapters),s,count=1,flags=re.S)
 assert n==1 and len(s)<5000,(lang,len(s));f.write_text(s,encoding='utf-8')
meta=read(P/'publishing/metadata.json');meta['title']=m['titles'];meta['titleBasis']='Critical developer perspective: financial outcomes, first-contract negotiation, recoupment and protective terms. No unsupported targeting-prevalence claim.';save(P/'publishing/metadata.json',meta)
print('Updated31measuredchapters; descriptions preserve existing footer and final sources')
