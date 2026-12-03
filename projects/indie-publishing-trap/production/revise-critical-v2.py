"""User-selected critical editorial reorder; retain the prior review and exact takes."""
from pathlib import Path
import json, shutil
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';A=L/'revisions/before-critical-v2'
read=lambda p:json.loads(p.read_text('utf-8'))
def save(rel,v):(P/rel).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf-8')
plan=read(A/'inputs/planning/production-plan.json');old={x['id']:x for x in plan['chapters']};rows=json.loads(json.dumps(old))
def change(i,n,ko,en): rows[i]['lines'][n]=ko;rows[i]['english'][n]=en
def meta(i,**kw): rows[i].update(kw)

change('01',0,'퍼블리싱 계약을 맺으면, 게임을 잘 팔고 개발팀도 안정될까요? 화면의 노스엔드 타워 디펜스를 만든 팀은 퍼블리셔와 게임을 출시했지만, 총매출에서 실제 개인에게 남은 돈까지 큰 차이가 있었다고 공개했습니다. 퍼블리싱은 지원을 받는 대신, 수익과 사업의 통제권 일부를 내주는 계약입니다.',
 'Does a publishing deal make your game successful and your team secure? The team behind Northend Tower Defense, shown here, released games with publishing support but reported a large gap between gross sales and personal proceeds. Publishing exchanges support for a share of revenue and some commercial control.')
change('01',1,'오늘은 퍼블리싱이 개발팀에 불리해지는 순간부터 보겠습니다. 실제 정산과 분쟁 사례를 보고, 그럼에도 작은 팀이 왜 계약을 선택하는지 짚겠습니다. 그다음 매출이 누구에게 어떤 순서로 돌아가는지 계산하고, 계약에서 반드시 지켜야 할 돈과 권리를 정리하겠습니다.',
 'We will start with where publishing can work against a developer: real financial outcomes and disputes. Then we will examine why small teams still sign, follow the order in which revenue is paid out, and identify the money terms and rights they need to protect.')
meta('01',title='퍼블리싱 계약, 정말 좋은 소식일까?',moving=['northend',4.5,8],sources=['northend-developer','business-analysis'],labels=['실제 손실·분쟁','계약을 선택하는 이유','정산 순서와 방어 조건'],notes=['무엇이 남았는가','자금·경험·협상력','돈과 권리를 지키는 계약'],bottom='퍼블리싱 계약 자체가 개발팀의 안전망일까?',visualMarkers=[None,'그럼에도 작은 팀이','그다음 매출이','계약에서 반드시'])
change('02',1,'이 이야기를 들을 때 제가 궁금했던 건, 게임이 팔렸는데도 왜 다음 개발을 걱정해야 하느냐였습니다. 회사에 들어온 돈, 이미 받은 선급금, 비용을 지출한 뒤 남은 돈은 서로 다릅니다. 공개된 정산과 분쟁 사례를 보면, 계약을 맺었다는 사실만으로 안심할 수 없는 이유가 드러납니다.',
 'What concerned me was why a team might still worry about its next project after selling a game. Company receipts, an advance already received, and money left after expenses are different. Public accounts and disputes show why signing a deal alone is no reason to feel secure.')
meta('02',visualMarkers=[None,'회사에 들어온 돈','비용을 지출한 뒤','공개된 정산과'])
change('12',0,'먼저 앞에서 본 게임의 개발사, 노스엔드 게임즈입니다. 공동창업자는 두 게임의 오 년간 총매출이 오십육만 달러였다고 공개했습니다. 환불과 플랫폼 수수료, 원천징수와 지역 퍼블리셔 배분을 거쳐, 현지 세금 전에는 약 십칠만 이천 달러가 남았다고 설명했죠.',
 'First, Northend Games, the developer we saw at the opening. A co-founder reported roughly 560,000 dollars in gross revenue from two games over five years. After refunds, platform fees, withholding and regional publishing shares, about 172,000 dollars remained before local taxes.')
change('12',1,'현지 세금과 공동창업자 배분까지 거친 개인 몫은 약 칠만 삼천 달러였습니다. 그는 퍼블리셔의 아시아 판매와 불법 복제 대응 기여도 인정했습니다. 그 지원을 받았어도, 개발자의 생활을 결정하는 건 총매출이 아니라 공제와 배분 뒤 실제 남은 돈이었습니다.',
 'After local taxes and the co-founder split, his personal portion was about 73,000 dollars. He acknowledged the publisher’s contribution to Asian sales and anti-piracy efforts. Even with that support, what paid for his life was the money left after deductions and splits, not the gross sales figure.')
meta('12',moving=None,visualMarkers=['총매출이','현지 세금 전에는','개인 몫은','실제 남은 돈'])
change('13',0,'돈을 받았는데도 회사가 버티지 못한 사례도 있습니다. 라이즈 오브 인더스트리 개발사는 공개 회고에서 회사가 약 백오십만 달러를 받았지만, 수년간의 인건비와 운영비 뒤 결국 십사만 달러 부채를 안았다고 밝혔습니다. 버티기 위해 게임의 지식재산권을 오천 달러에 퍼블리셔에게 팔았다는 설명도 있습니다.',
 'There are also cases where a company received money and still could not sustain itself. In a public account, the Rise of Industry developer said the company received about 1.5 million dollars but ended up 140,000 dollars in debt after years of wages and operating costs. It said it sold the IP to the publisher for 5,000 dollars to survive.')
meta('13',visualMarkers=['회사가 약','결국 십사만','지식재산권을','매출, 회사 수입'])
change('13a',0,'국내의 드래곤소드는, 약속한 돈을 언제 받고 게임을 누가 서비스할지를 두고 충돌했습니다. 하운드13이 개발하고 웹젠이 서비스한 게임은 이천이십육년 일월 이십일일 출시됐습니다. 한 달도 지나지 않아 개발사는 최소보장금의 육십 퍼센트가 지급되지 않았다며 이월 십삼일 계약 해지를 통보했다고 밝혔습니다.',
 'In Korea, DragonSword became a dispute over when promised money would be paid and who could operate the game. Developed by Hound13 and serviced by Webzen, it launched on January 21, 2026. The developer said it gave notice of termination on February 13 because sixty percent of the minimum guarantee remained unpaid.')
change('03a',0,'그렇다면 유명 퍼블리셔의 성공작 목록을 보면 안심할 수 있을까요? 네오위즈를 살펴보겠습니다. 이천이십육년 십이월 현재, 스팀에서 네오위즈가 배급사로 표시된 출시 본편을 열네 편 확인했습니다. 피의 거짓과 디제이맥스처럼 개발사도 네오위즈인 네 편, 개발사 이름이 다르게 표시된 열 편입니다.',
 'Can a famous publisher’s list of hits provide that assurance? Consider NEOWIZ. As of December 2026, we verified fourteen released base games on Steam listing NEOWIZ as publisher: four also listing NEOWIZ as developer, such as Lies of P and DJMAX, and ten carrying other developer names.')
change('03b',1,'계약할 팀에게 필요한 건 그 다음 숫자입니다. 많이 팔린 뒤에도 개발비와 정산 조건에 따라 회사에 남는 돈이 달라집니다. 작은 팀은 백만 장보다 적게 팔고도 운영할 수 있습니다. 판매량만으로 생계를 유지한 팀의 수를 정할 수 없으니, 공개된 개발사 재무자료까지 보겠습니다.',
 'A team considering a deal needs the next number: what remains after development costs and settlement terms. A small team can operate on fewer than a million sales. Sales alone cannot establish how many teams can make a living, so let us examine the available developer financials.')
meta('03b',visualMarkers=['스컬은','산나비는','셰이프 오브 드림즈는','판매량만으로'])
change('03c',1,'영업이익은 인건비 같은 비용을 빼고 남은 금액입니다. 천백만 원이 직원들 월급의 총액이라는 뜻은 아닙니다. 회사 전체의 연간 실적이어서 한 게임의 정산금과도 다르죠. 공개 자료만으로 모든 팀의 생계 유지 여부를 셀 수는 없습니다. 중요한 건 성공작 이름을 믿고 계약하는 대신, 다음 작품을 만들 돈이 어떻게 남는지 확인하는 겁니다.',
 'Operating profit remains after expenses such as payroll; 11.13 million won is not the staff’s total pay. These are annual company results, not one game’s settlement. Public information does not establish every team’s ability to sustain itself. The practical question is how money for the next project remains, rather than simply trusting the names of hit games.')
meta('03c',visualMarkers=['리자드스무디는','사우스포게임즈는','영업이익은','중요한 건'])

change('21',0,'이런 위험을 보고도 개발팀은 왜 퍼블리싱을 선택할까요? 게임을 끝낼 자금이 먼저 필요하기 때문입니다. 출시 전까지 매달 월급과 외주비는 나가는데, 판매 수입은 아직 없습니다. 콘솔 이식과 인증, 번역과 품질 검수, 해외 홍보까지 작은 팀이 모두 맡기도 어렵습니다.',
 'Why would a developer still choose publishing after seeing these risks? It may need the money to finish. Wages and outsourcing bills arrive every month before sales begin. A small team also has to contend with console porting, certification, translation, quality assurance and overseas promotion.')
change('21',1,'그래서 먼저 돈을 주고 출시 업무를 맡아 주겠다는 제안은 강하게 다가옵니다. 하지만 지금 개발을 계속할 수 있다는 안도감 때문에, 출시 뒤 가져갈 몫과 통제권의 가격을 낮게 평가하면 안 됩니다. 급한 자금을 받는 결정이 몇 년 동안의 조건을 정할 수 있기 때문입니다.',
 'An offer to advance money and handle release work is therefore powerful. Relief at being able to keep developing can make a team undervalue its future share and control. Solving an immediate funding problem may set the terms for years.')
meta('21',title='그럼에도 개발팀이 계약을 선택하는 이유',labels=['출시 전 자금 부족','사업 업무의 부담','장기간 묶이는 조건'],notes=['월급·외주비는 계속 발생','포팅·번역·검수·해외 홍보','수익·통제권의 대가'],bottom='지금의 자금난을 해결하는 대가가 무엇인가',visualMarkers=[None,'콘솔 이식과','출시 뒤 가져갈 몫','몇 년 동안의 조건'])
rows['25']={'id':'25','title':'첫 계약의 팀과 반복해서 계약하는 회사','kind':'negotiation-gap','lines':[
 '이때 계약 경험의 차이가 드러납니다. 처음 창업한 인디팀은 게임을 만들어 봤어도, 수익 배분과 독점권을 놓고 협상한 경험은 적을 수 있습니다. 상대는 여러 게임의 계약과 정산을 반복해 본 회사입니다. 같은 계약서를 읽어도 어느 문장이 나중에 돈과 권리를 묶는지 알아보는 힘이 다릅니다.',
 '위험한 건 경험 부족에 급한 자금 사정이 겹칠 때입니다. 상대가 제시한 계약서를 기본값으로 받아들이고, 수정하면 제안이 사라질까 걱정하면 불리한 조건을 협상하기 어려워집니다. 사회초년생이나 첫 창업팀이 특히 주의할 지점입니다. 친절한 설명이나 유명한 이름이 내 편의 계약 검토를 대신해 주지는 않습니다.'
 ],'english':[
 'This is where contract experience matters. A first-time indie founder may have made games but negotiated little over revenue sharing and exclusivity. The other side may have repeated experience with contracts and settlements. The same text does not give both parties equal ability to recognize future financial or rights constraints.',
 'The vulnerability grows when inexperience meets urgent funding needs. Treating the offered contract as the default, or fearing that asking for changes will cost the deal, makes unfavorable terms harder to negotiate. New graduates and first-time founders should pay particular attention. Friendly explanations and a famous name cannot replace review on your own behalf.'
 ],'sources':['user-transcript','wipo','contract-analysis'],'labels':['처음 계약하는 팀','반복 계약하는 회사','경험 차이 + 자금 압박'],'notes':['개발 경험 ≠ 계약 경험','조건과 정산 사례 축적','수정·비교를 포기하지 않기'],'bottom':'검토·협상할 여유까지 개발 자금에 포함한다','markers':['계약 경험의','상대는','위험한 건'],'visualMarkers':['처음 창업한','상대는','급한 자금 사정','내 편의 계약 검토'],'moving':None}
change('03',0,'그 제안의 실체부터 구분해야 합니다. 레드브릭하우스는 인디게임 전문 퍼블리셔이고, 경영진 인터뷰에서 설립 한 달 만에 백억 원을 유치했다고 밝혔습니다. 인디케이터는 앤더스의 개발사 지원 레이블로, 홍보와 커뮤니티, 출시와 자금 지원을 안내합니다.',
 'Start by identifying what is actually being offered. Redbrickhouse is an indie publisher whose management said it raised KRW 10 billion within a month of incorporation. INDIECATER is NDUS’s developer-support label, offering publicity, community, release and funding support.')
change('04',0,'퍼블리셔 쪽에서는 이 제안이 사업의 기회입니다. 레드브릭하우스 경영진은 네오위즈에서 인디게임 발굴과 퍼블리싱을 경험했습니다. 독립 이유로는 큰 조직에서 늦어지는 의사결정 대신 빠르게 사업을 추진하고 싶었다고 설명했습니다. 이미 쌓은 개발사 발굴과 사업화 경험을 독립 사업으로 가져온 겁니다.',
 'For the publisher, that offer is a business opportunity. Redbrickhouse management had experience discovering and publishing indie games at NEOWIZ. They described wanting faster decisions than a large organization allowed, bringing their developer-discovery and commercialization experience into an independent business.')
change('03d',0,'이 구조는 네오위즈의 사업에서도 볼 수 있습니다. 이천이십육년 삼분기 투자자 자료의 신작 목록에는 자체 개발 여섯 프로젝트와 퍼블리싱 세 프로젝트가 함께 나옵니다. 앞에서 센 출시 게임 수와는 다른 신작 목록입니다. 직접 개발하면서 외부 게임의 사업 권리도 확보하는 겁니다.',
 'NEOWIZ’s business illustrates this structure. Its third-quarter 2026 investor presentation lists six internal projects and three publishing projects. This is its pipeline, separate from the released-game count. It develops games while also acquiring commercial rights to external projects.')
change('05',1,'개발사는 자기 게임을 완성하지만, 퍼블리셔는 여러 게임에 적용할 수 있는 사업 기반을 쌓습니다. 개발사의 성과가 퍼블리셔의 다음 투자와 판매망을 키우는 구조이기도 합니다. 그러니 내가 넘기는 수익과 권리를 단순히 도움을 받는 대가로만 보지 말고, 상대 사업에 제공하는 자산의 가격으로 봐야 합니다.',
 'The developer completes its own game; the publisher builds a commercial platform applicable to many games. A developer’s results can strengthen the publisher’s next investment and distribution network. Treat the revenue and rights you grant as valuable assets contributed to that business, not merely payment for receiving help.')
meta('05',visualMarkers=[None,'다음 게임에도','잘 팔리는','자산의 가격'])
change('20',0,'그 가격이 맞지 않으면 계약하지 않는 선택도 있습니다. 슬롯바운드 개발자는 인터뷰에서 퍼블리셔 제안을 받았지만, 자신이 넘겨야 할 몫에 비해 제안이 매력적이지 않아 직접 출시했다고 설명했습니다. 스팀에서도 개발사와 배급사가 모두 옵티마 아치로 표시됩니다.',
 'If the price is wrong, declining the deal is also an option. Slotbound’s developer said publishing offers did not justify the share requested, so he released the game himself. Steam lists Optima Arch as both developer and publisher.')
meta('20',visualMarkers=[None,'직접 할 수 있는 부분','전체 수익 배분','구입하는 선택도'])
change('06',0,'그래도 퍼블리싱을 택한다면, 상대의 사업이 잘되는 것과 우리 팀이 살아남는 것을 분리해서 봐야 합니다. 퍼블리셔는 여러 게임을 다뤄도, 작은 개발팀은 지금 만드는 한 작품에 생활비와 시간을 걸어 놓았을 수 있습니다. 같은 계약에 앉아 있어도 실패를 견딜 여력이 다릅니다.',
 'If you still choose publishing, separate the publisher’s business success from your team’s survival. A publisher may manage several games while a small developer has committed its time and living expenses to one. Their ability to withstand failure differs.')
change('14',0,'이렇게 정산 순서를 따라가 보면, 계약에서 무엇을 바꿔야 하는지 보입니다. 먼저 마케팅입니다. 이억 원 상당의 홍보라는 표현만으로는 실제 광고비인지 내부 인력의 평가 금액인지 알기 어렵습니다. 집행 채널과 기간, 현금 예산, 외주비와 내부 비용의 구분을 적어야 합니다.',
 'Following that settlement order reveals what needs to change in the contract. Start with marketing. Promotion “worth KRW 200 million” does not tell you whether it means paid advertising or the valuation of staff time. Specify channels, timing, cash budgets, external costs and internal charges.')
change('23',0,'처음 질문으로 돌아가겠습니다. 퍼블리싱 계약은 그 자체로 좋은 소식일까요? 백억 원의 투자금은 퍼블리셔의 사업 자금이지, 내 게임의 흥행이나 정산을 보장하는 돈이 아닙니다. 상대가 우리를 찾는 이유는 우리 게임이 그 사업의 자산이기 때문입니다. 개발팀도 자신이 넘기는 가치에 맞는 조건을 요구해야 합니다.',
 'Return to the opening question: is a publishing deal good news in itself? A publisher’s KRW 10 billion investment funds its business; it does not guarantee your success or settlement. It approaches you because your game is an asset to that business. Your team should demand terms appropriate to what it contributes.')
change('23',1,'지원 약속은 흐릿한데 회수 비용과 독점권만 분명하다면, 서두를 이유가 없습니다. 퍼블리싱은 성공의 필수 통과 의례가 아닙니다. 잘 팔리는 것만큼, 팔린 뒤에도 내가 다음 게임을 만들 돈과 권리를 남기는 게 중요합니다. 그 답이 없는 계약이라면 거절하는 것도 개발팀을 지키는 선택입니다.',
 'If promised support is vague but recoupable costs and exclusive rights are clear, there is no reason to rush. Publishing is not a mandatory route to success. Keeping enough money and rights to make the next game matters alongside sales. Declining a deal that cannot provide that answer can protect your team.')
meta('23',title='계약을 맺는 것보다 개발팀을 지키는 것',visualMarkers=['퍼블리셔의 사업 자금','우리 게임이','다음 게임을','거절하는 것도'])

groups=[('퍼블리싱은 꼭 좋은 선택인가?',['01','02','12','13','13a','13b','03a','03b','03c']),('그럼에도 왜 퍼블리싱을 선택하는가?',['21','25','03','04','03d','05','20','06']),('매출이 정산되는 순서',['07','08','09','10','11']),('계약에서 지켜야 할 것',['14','15','16','17','18','19','22','23','24'])]
ordered=[rows[i] for _,ids in groups for i in ids]
assert len(ordered)==31 and len({x['id'] for x in ordered})==31
plan.update(chapters=ordered,editorialStructure=[{'title':t,'scenes':ids} for t,ids in groups],state='critical-v2-script-ready')
plan['thesis']='퍼블리싱 계약 자체를 성공으로 받아들이지 않는다. 실제 손실·분쟁을 출발점으로 자금 압박과 계약 경험 차이, 정산 우선순위와 통제권의 위험을 비판하고 개발팀이 조건을 협상하거나 거절할 기준을 제시한다.'
plan['approvals']['videoSelection']['userRevision']='2026-12-03: 단점·문제 사례 → 선택 이유와 계약 경험 차이 → 정산 순서 → 계약 방어; 비판적인 시선으로 재구성'
plan['evidenceBoundary']['firstTimeTeams']='Contract experience and funding asymmetry are structural analysis. No measured majority/age target, no unsupported claim that named publishers intentionally prey on young teams.'
plan['sourceCorrections'].append({'claim':'Most publishers target inexperienced young indie founders','correction':'No verified population share or intent evidence. Explain unequal contract experience and urgent funding as concrete vulnerabilities, not a measured targeting pattern.','status':'necessary-evidence-boundary'})
plan['chapterHandoffs']=[{'from':a['id'],'to':b['id'],'previousResult':a['bottom'],'nextNeed':b['title']} for a,b in zip(ordered,ordered[1:])]
save('planning/production-plan.json',plan)
for fn,key in [('narration.ko.json','lines'),('narration.spoken-ko.json','lines'),('narration.en.json','english')]:save('script/'+fn,{'scenes':[{'id':r['id'],'title':r['title'],'lines':r[key]} for r in ordered]})
for lang,key in [('ko','lines'),('en','english')]: (P/f'script/readthrough.{lang}.txt').write_text('\n\n'.join(s for r in ordered for s in r[key])+'\n','utf-8')
title='퍼블리싱 계약, 정말 좋은 소식일까? | 인디게임 개발자가 놓치는 함정'
out=['# '+title,'','전체 대본 · 비판적 관점 수정본 · 2026-12-03','']
for t,ids in groups:
 out+=['## '+t,'']
 for i in ids:
  r=rows[i];out+=['### '+i+' · '+r['title'],'','\n\n'.join(r['lines']),'','화면: '+' → '.join(r['labels']),'강조: '+r['bottom'],'근거: '+', '.join(r['sources']),'']
(P/'planning/outline.md').write_text('\n'.join(out),'utf-8')
changed=[];retained=[];cacheArchive=A/'copied-stale-cache';cacheArchive.mkdir(exist_ok=True)
for r in ordered:
 for n,line in enumerate(r['lines'],1):
  key=f"{r['id']}-{n:02d}";same=r['id'] in old and n<=len(old[r['id']]['lines']) and old[r['id']]['lines'][n-1]==line
  (retained if same else changed).append(key)
  wav=L/'narration/chunks'/f'{key}-scene.wav'
  if not same and wav.exists(): shutil.move(str(wav),str(cacheArchive/wav.name))
save('production/critical-v2-revision.json',{'preservedInputs':'production/local/revisions/before-critical-v2/inputs','previousReview':'production/local/final-delivery/output/indie-publishing-trap/index.html','structure':plan['editorialStructure'],'changedParagraphs':changed,'unchangedParagraphs':retained,'oldSelectedTextFilesSuperseded':['production/prepare-script.py','production/extend-cases.py'],'canonicalInput':'planning/production-plan.json','humanApproval':False,'youtubeAuthorized':False})
m=read(P/'project.json');m.update(status='critical-v2-production',publishReady=False);m['titles'].update(ko=title,en='Is a Publishing Deal Really Good News? The Risks Indie Developers Miss');m['tts']['status']='changed-paragraph-regeneration';m['delivery']['localStorageRoot']='projects/indie-publishing-trap/production/local/critical-v2-delivery';save('project.json',m)
save('publishing/title-plan.json',{'candidates':[{'title':title,'support':['01','12','13','13a','25','23']},{'title':'게임은 팔렸는데 돈이 없다? 퍼블리싱 계약의 함정','support':['12','13','08','09']},{'title':'퍼블리셔가 연락했다고 좋아하면 안 되는 이유 | 인디게임 계약','support':['25','03','04','22']}],'selected':0,'thumbnailConcept':'Retain verified original money-flow thumbnail: headline split versus remaining proceeds','publicationAuthorized':False})
cp=read(P/'production/checkpoint.json');cp.update(stage='critical-v2-narration',humanReview='pending-new-revision',completed=['Previous review preserved','31scenes61paragraphs rewritten/reordered with four critical sections','Confirmed facts retained; targeting prevalence not invented','Exact unchanged paragraph takes retained'],pending=['Changed paragraph TTS','Whole ASR and final encode/QA','Updated wiki and local review']);save('production/checkpoint.json',cp)
scope=read(P/'production/worklist-scope.json');scope.update(status=cp['stage'],latestUserAddition=plan['approvals']['videoSelection']['userRevision']);save('production/worklist-scope.json',scope)
wr=read(P/'production/worklist-row.json');wr.update(title=title,productionStatus='비판적 관점 4부 구성으로 재제작 중',executionStatus=cp['stage'],reviewStatus='이전본 보존 / 새 대본·음성·화면 검수 중',humanApproval=False);save('production/worklist-row.json',wr)
print(json.dumps({'scenes':len(ordered),'paragraphs':len(changed)+len(retained),'regenerate':len(changed),'preserve':len(retained)},ensure_ascii=False))
