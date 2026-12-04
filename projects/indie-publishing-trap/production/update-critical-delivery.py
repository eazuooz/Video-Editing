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
'03a':'NEOWIZ: teams and publishing relationships','03b':'Development years and team sizes','03c':'Recovering the value of the team’s work',
'21':'Why a small team still chooses a publishing deal','25':'A first contract versus repeated negotiating experience',
'03':'How proven are a new publisher’s promises?','04':'Why experienced professionals choose publishing',
'03d':'Your game contributes to the publisher’s business','05':'Reusable expertise and commercial rights',
'20':'Slotbound and alternatives to a full publishing deal','06':'Publisher recoupment versus developer survival',
'07':'MG, revenue share and recoupment','08':'Following KRW 1 billion in sales','09':'Fifty-fifty, but only KRW 150 million?',
'10':'What remains after three years of labour?','11':'Who controls recoupable spending?',
'14':'Turn marketing promises into obligations','15':'Ownership versus exclusive licensing','16':'Who pays while launch is delayed?',
'17':'Platforms and cross-collateralization','18':'The right to verify settlement statements','19':'Termination and an operational exit',
'22':'Compare offers on one page','23':'Protect the team, not just the deal','24':'Three points to remember before signing'}
intro={
'ko':'게임이 팔린 뒤에도 개발자가 생활비와 다음 작품을 걱정하는 이유. 실제 정산·IP 매각·재출시 분쟁 사례를 통해 퍼블리싱 계약의 위험을 개발자 관점에서 비판합니다. 네오위즈 개발팀의 기간·인원 조사와 가상 정산 계산을 연결하고, 지원 약속보다 먼저 지켜야 할 노동값·현금 흐름·권리를 정리했습니다.',
'en':'Why can developers still struggle after their games sell? We take a developer-centred critical look at publishing contracts through disclosed settlements, an IP sale and a re-release dispute. We connect research into development periods and team sizes with an illustrative settlement and wage-cost calculation, focusing on income, cash flow and rights.'}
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
