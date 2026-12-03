"""Apply the user's NEOWIZ / DragonSword expansion after the original voice batch.
Existing scene IDs and all 47 approved paragraphs remain unchanged for exact reuse.
"""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap'
read=lambda p:json.loads(p.read_text('utf8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
rows=[]
def scene(id,title,kind,ko,en,sources,labels,notes,bottom,markers,moving=None):
 assert len(ko)==len(en)
 rows.append(dict(id=id,title=title,kind=kind,lines=ko,english=en,sources=sources,labels=labels,notes=notes,bottom=bottom,markers=markers,moving=moving))
scene('03a','네오위즈는 실제로 몇 편을 냈을까?','neowiz-catalog',[
 '그럼 실제 퍼블리싱 실적을 네오위즈에서 확인해 보겠습니다. 이천이십육년 십이월 기준, 스팀에서 네오위즈가 배급사로 표시된 출시 본편은 열네 편을 확인했습니다. 피의 거짓과 리듬게임처럼 개발사도 네오위즈인 네 편, 개발사 이름이 다르게 표시된 열 편입니다.',
 '그 열 편에는 스컬과 산나비뿐 아니라 메탈유닛, 댄디 에이스, 사망여각, 블레이드 어썰트, 언소울드, 아카, 플레비 퀘스트, 셰이프 오브 드림즈가 있습니다. 출시 예정작과 추가 콘텐츠를 빼고 세어도, 우리가 기억하는 대표 흥행작보다 목록이 훨씬 길죠.'
],[
 'Let us examine NEOWIZ’s actual publishing record. In December 2026, we verified fourteen released base games on Steam naming NEOWIZ as publisher. Four also name NEOWIZ as developer, including Lies of P and rhythm games. Ten list other developer names.',
 'Those ten include Skul, SANABI, Metal Unit, Dandy Ace, 8Doors, Blade Assault, Unsouled, Aka, Plebby Quest and Shape of Dreams. Even after excluding upcoming releases and downloadable content, the list extends well beyond the flagship hits most people remember.'
],['neowiz-steam-catalog'],['출시 본편 14편','NEOWIZ 개발 표기 4편','다른 개발사명 표기 10편'],['현재 Steam 검색·상점 확인','P의 거짓 / 리듬게임 3편','회사 소유관계·독립성 판정 아님'],'2026.12.03 · 현재 Steam 표기 기준 · 역대 전체 누적 아님',['열네 편','네 편','대표 흥행작'])
scene('03b','백만 장 넘긴 대표 사례','neowiz-hits',[
 '이 중 큰 판매 성과가 공개된 사례로는 세 개발팀을 확인할 수 있습니다. 사우스포게임즈의 스컬은 누적 이백만 장, 원더포션의 산나비는 백만 장, 리자드스무디의 셰이프 오브 드림즈는 백오십만 장을 넘겼습니다. 판매 성공은 분명히 있습니다.',
 '그런데 백만 장을 못 팔아도 작은 팀은 충분히 운영될 수 있고, 많이 팔아도 개발비와 정산 조건에 따라 남는 돈은 달라집니다. 세 팀이라는 숫자는 공개된 대형 판매 사례의 수입니다. 나머지 팀이 생계 유지에 실패했다는 숫자가 아닙니다. 그래서 이번에는 개발사 자체의 재무자료까지 내려가 보겠습니다.'
],[
 'We can identify three development teams with publicly reported large sales milestones: SouthPAW’s Skul exceeded two million copies, Wonder Potion’s SANABI one million, and Lizard Smoothie’s Shape of Dreams 1.5 million. There are clear commercial successes.',
 'A small team may sustain itself without selling a million copies, while high sales leave different amounts after development costs and contract terms. Three is a count of documented major sales cases, not evidence that all other teams failed to earn a living. We should therefore examine the developers’ own financial information.'
],['skul-2m','sanabi-1m','shape-1_5m'],['스컬 · 200만+','산나비 · 100만+','셰이프 오브 드림즈 · 150만+'],['사우스포게임즈 · 2023.12 발표','원더포션 · 2026.08 인터뷰 보도','리자드스무디 · 2026.09 공식 발표'],'공개된 대형 판매 사례 3팀 ≠ 생계 유지 성공률',['스컬은','산나비는','숫자가 아닙니다'])
scene('03c','판매량 다음에 봐야 할 개발사 이익','developer-finance',[
 '사람인에 공개된 나이스평가정보의 이천이십오년 자료에서, 리자드스무디는 매출 약 오십이억 원, 영업이익 약 사십육억 원입니다. 사우스포게임즈는 매출 약 십억 원, 영업이익 약 천백만 원입니다. 공개 자료로 영업흑자를 확인한 두 회사도 남은 이익의 규모는 크게 다릅니다.',
 '영업이익은 인건비 같은 비용을 빼고 남은 금액입니다. 천백만 원이 직원들 월급의 총액이라는 뜻이 아니죠. 회사 전체의 연간 실적이므로 한 게임의 정산금과도 다릅니다. 생계가 유지된 회사의 정확한 수를 내려면 다른 팀들의 급여, 현금 잔고와 계약까지 필요합니다. 계약할 때는 성공작 목록에 더해, 다음 작품을 만들 자금이 어떻게 남았는지를 물어야 합니다.'
],[
 'NICE financial information published by Saramin reports Lizard Smoothie’s 2025 company revenue at approximately KRW 5.24 billion and operating profit at KRW 4.65 billion. SouthPAW reports roughly KRW 1.04 billion in revenue and KRW 11.13 million in operating profit. These two companies have publicly documented positive operating results, but very different profit amounts.',
 'Operating profit is what remains after expenses such as payroll. KRW 11.13 million is not the total pay received by the staff. These are annual company results, not a single game’s settlement. An exact livelihood count would also require the other teams’ pay, cash balances and contracts. Ask how funds for the next project remained, as well as which games succeeded.'
],['lizard-2025-finance','southpaw-2025-finance'],['리자드스무디','사우스포게임즈','2025년 회사 전체 실적'],['매출 52.4억 / 영업이익 46.5억','매출 10.44억 / 영업이익 0.1113억','NICE평가정보 → 사람인 공개자료'],'영업이익은 급여 등 비용을 뺀 금액 · 개인 수령액이 아님',['리자드스무디는','사우스포게임즈는','영업이익은'])
scene('03d','네오위즈는 개발과 퍼블리싱을 함께 한다','neowiz-business',[
 '네오위즈 자신도 직접 개발을 버리고 퍼블리싱만 선택한 회사는 아닙니다. 이천이십육년 삼분기 투자자 자료의 신작 목록에는 자체 개발 여섯 프로젝트와 퍼블리싱 세 프로젝트가 함께 나옵니다. 앞에서 센 출시 게임 수와는 다른, 앞으로 만들 신작 목록입니다.',
 '자카자네의 신작에는 전 세계 퍼블리싱 권리를 확보하는 팔백만 달러 규모의 계약도 발표했습니다. 외부 팀의 창작 역량에 자본과 판매망을 결합해, 오래 팔 수 있는 게임과 팬층을 확보하려는 사업입니다. 이런 발굴과 사업화 경험이 독립 퍼블리셔의 자산도 됩니다.'
],[
 'NEOWIZ has not abandoned development to do publishing alone. Its third-quarter 2026 investor presentation lists six in-house projects and three publishing projects in its pipeline. These are upcoming projects, separate from the released-game count we just examined.',
 'It also announced an eight-million-dollar agreement securing worldwide publishing rights to Zakazane’s new game. This combines external creative teams with capital and distribution to build lasting games and audiences. The experience of finding and commercializing projects can also become an independent publisher’s asset.'
],['neowiz-3q26-ir','neowiz-zakazane'],['자체 개발 6','퍼블리싱 3','ZAKAZANE · $800만'],['2026.11 IR 신작 파이프라인','출시 누적 수와 구분','신작 글로벌 퍼블리싱 계약 발표'],'개발 역량 + 외부 창작팀 + 글로벌 판매망',['자체 개발 여섯','퍼블리싱 세','팔백만 달러'])
scene('13a','국내 사례: 드래곤소드의 지급 분쟁','dragon-dispute',[
 '국내에서는 드래곤소드가 돈의 지급 시점과 서비스 권한이 충돌한 사례입니다. 하운드13이 개발하고 웹젠이 서비스한 게임은 이천이십육년 일월 이십일일 출시됐습니다. 한 달도 지나지 않아 개발사는 최소보장금의 육십 퍼센트가 지급되지 않았다며 이월 십삼일 계약 해지를 통보했다고 밝혔습니다.',
 '웹젠은 개발 일정 연기를 수용했고 추가 투자와 서비스 정상화를 협의하던 중이었다고 반박했습니다. 이후 웹젠은 이월 이십칠일 잔금을 전액 지급했다고 발표했습니다. 이용자 결제액 환불도 진행됐습니다. 돈을 나중에 지급한 뒤에도 계약이 여전히 유효한지, 누가 게임을 다시 출시할 수 있는지는 해결되지 않았습니다.'
],[
 'In Korea, DragonSword illustrates a dispute over payment timing and service rights. Developed by Hound13 and serviced by Webzen, it launched on January 21, 2026. Less than a month later, the developer said it had notified Webzen of termination on February 13 because sixty percent of the minimum guarantee remained unpaid.',
 'Webzen countered that it had accepted development delays and was negotiating further investment and service recovery. It later announced payment of the full balance on February 27. Player-payment refunds were also processed. Paying later did not settle whether the contract remained valid or who could release the game again.'
],['dragon-feb-dispute','dragon-march-payment'],['1월 21일 · 출시','2월 13일 · 해지 통보','2월 27일 · 잔금 지급'],['개발 하운드13 / 서비스 웹젠','하운드13: MG 60% 미지급 주장','웹젠 3월 3일 발표 · 계약 유효 주장'],'지급 지연 → 해지 효력 분쟁 → 출시 권한 문제',['일월 이십일일','육십 퍼센트','이월 이십칠일'])
scene('13b','지급 문제는 다시 출시할 권리로 번졌다','dragon-exit',[
 '지금 화면은 하운드13이 이후 자체 출시한 드래곤소드 어웨이크닝입니다. 이 게임을 스팀에 내는 과정에서도 웹젠은 퍼블리싱 권한을 주장하며 출시를 막아 달라는 가처분을 신청했습니다. 칠월 이십이일 법원이 그 신청을 기각했고, 어웨이크닝은 한국 시간으로 다음 날 스팀에 출시됐습니다.',
 '웹젠은 항고하겠다는 입장을 밝혔습니다. 여기서 확인된 결정은 출시 금지 가처분의 기각입니다. 개발사 입장에서는 지급일이 밀리는 문제에서 시작해, 자기가 만든 게임을 다른 방식으로 출시할 수 있는지까지 다퉈야 했던 겁니다. 그래서 금액만 약속받을 게 아니라, 지급 기한과 미지급 때의 해지 절차, 종료 뒤 서비스 권한까지 계약에 연결해 둬야 합니다.'
],[
 'This is DragonSword: Awakening, which Hound13 subsequently self-published. While it prepared the Steam release, Webzen asserted publishing rights and sought an injunction to stop it. The court denied that application on July 22, and Awakening launched on Steam the next day in Korean time.',
 'Webzen stated that it would appeal. The verified decision is the denial of the release-blocking injunction. For the developer, a payment-timing dispute had expanded into whether it could release its own game in a different form. Connect the agreed amount to payment deadlines, termination procedures for non-payment, and service rights after termination.'
],['dragon-july-injunction','dragon-steam'],['4월 · 출시 금지 신청','7월 22일 · 가처분 기각','7월 23일 · 자체 출시'],['웹젠이 퍼블리싱 권한 주장','출시 금지 신청을 받아들이지 않음','Steam / 하운드13 개발·배급'],'지급 기한 · 해지 절차 · 종료 뒤 권리를 함께 정한다',['가처분을 신청','칠월 이십이일','계약에 연결'],['dragon',4,10])

if __name__=='__main__':
 state=read(P/'production/local/edit/tts-gpu-coordination.json');assert state['state']=='finished','Preserve active original voice input'
 plan=read(P/'planning/production-plan.json');original=[r for r in plan['chapters'] if r['id'] not in {x['id'] for x in rows}]
 assert len(original)==24
 lookup={r['id']:r for r in rows};merged=[]
 for r in original:
  merged.append(r)
  if r['id']=='03':merged.extend(lookup[i] for i in ['03a','03b','03c','03d'])
  if r['id']=='13':merged.extend(lookup[i] for i in ['13a','13b'])
 for name,key in [('narration.ko.json','lines'),('narration.spoken-ko.json','lines'),('narration.en.json','english')]:
  save(P/'script'/name,{'scenes':[{'id':r['id'],'title':r['title'],'lines':r[key]} for r in merged]})
 plan['chapters']=merged
 plan['chapterHandoffs']=[{'from':a['id'],'to':b['id'],'previousResult':a['bottom'],'nextNeed':b['title']} for a,b in zip(merged,merged[1:])]
 plan['evidenceBoundary'].update(neowizCount='Current Steam publisher search + individual app records, released base games only; 14 total, 4 NEOWIZ developer strings, 10 distinct other developer names. Not lifetime global catalog or proof of corporate independence.',neowizSustainability='Three documented >=1m sales cases; positive 2025 company operating results verified for two companies via NICE data on Saramin. Neither count is a livelihood or contract success rate. No failure assigned to missing data.',dragonSword='Both parties attributed, Feb27 subsequent payment retained, July injunction denial not final merits judgment. Current Steam publisher Hound13. No claim of 10억 sales/1억 profit or generic publisher wrongdoing.')
 plan['state']='expanded-script-preflight';save(P/'planning/production-plan.json',plan)
 for lang,key in [('ko','lines'),('en','english')]:
  (P/f'script/readthrough.{lang}.txt').write_text('\n\n'.join(l for r in merged for l in r[key])+'\n','utf8')
 out=['# 인디 퍼블리싱의 돈과 권리 — 전체 대본','', '2026-12-03 · 네오위즈 출시 목록·개발사 재무·드래곤소드 경과 추가','']
 for r in merged:out+=['## '+r['id']+'. '+r['title'],'','\n\n'.join(r['lines']),'','화면: '+r['kind']+' — '+' → '.join(r['labels']),'강조: '+r['bottom'],'근거: '+', '.join(r['sources']),'']
 (P/'planning/outline.md').write_text('\n'.join(out),'utf8')
 print('Expanded',len(merged),'scenes;',sum(len(r['lines']) for r in merged),'paragraphs; original 47 preserved')
