"""Selected critical revision. Preserve v2 and never invent developer survival rates."""
from pathlib import Path
import datetime, hashlib, json, shutil
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';A=L/'revisions/before-critical-v3'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf-8')
def move_owned(src,dst):
 assert src.resolve().is_relative_to(P.resolve()) and dst.resolve().is_relative_to(P.resolve()),(src,dst)
 shutil.move(str(src),str(dst))
assert not A.exists(),'Revision already initialized; do not replay'
A.mkdir(parents=True)
for folder in ['planning','script','publishing']:
 shutil.copytree(P/folder,A/'inputs'/folder)
for f in ['project.json','production/checkpoint.json','production/final-review.json','production/review-ledger.json','production/delivery-output.json']:
 if (P/f).exists():(A/'inputs'/f).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(P/f,A/'inputs'/f)
for folder in ['narration','qa','edit']:
 # Keep all prior measured audio, alignment and QA; large final masters already live in immutable v2 delivery.
 for f in (L/folder).glob('*'):
  if f.is_file() and (f.suffix.lower() not in ['.mp4','.m4a','.wav'] or folder=='narration'):
   dest=A/folder/f.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
plan=read(P/'planning/production-plan.json');old={r['id']:r for r in plan['chapters']};rows=json.loads(json.dumps(old))
def change(i,n,ko,en):rows[i]['lines'][n]=ko;rows[i]['english'][n]=en
def meta(i,**kw):rows[i].update(kw)
change('01',0,'게임이 팔렸는데, 개발자는 다음 달 생활비를 걱정합니다. 몇 년 동안 만든 게임의 권리를 헐값에 넘기고, 자기 게임을 다시 출시하려고 법정까지 갑니다. 퍼블리싱 계약에서 지원 약속만 보고 사인하면, 이런 위험까지 떠안을 수 있습니다. 오늘은 개발자의 돈과 권리를 줄이는 계약의 함정을 비판적으로 보겠습니다.',
 'A game sells, yet its developer worries about next month’s living costs. Years of work can end in a cheap IP sale or a legal fight over releasing the game again. Signing on the strength of promised publishing support can expose a team to those risks. Today we take a critical look at contract terms that erode developers’ income and control.')
change('01',1,'저는 계약의 성과를 개발팀에 남는 돈과 다음 작품을 만들 권리로 판단해야 한다고 생각합니다. 앞에 보이는 노스엔드 타워 디펜스의 정산부터, 국내 웹젠의 드래곤소드 분쟁까지 살펴보죠. 왜 이런 계약을 선택하게 되는지, 매출은 어떤 순서로 빠져나가는지, 마지막으로 어떤 조건을 지켜야 하는지 이어서 보겠습니다.',
 'I believe a deal should be judged by the money left with the team and its freedom to make another game. We will start with the accounts behind Northend Tower Defense and the Webzen–Dragon Sword dispute in Korea, then examine why teams sign, the order of deductions, and the terms worth defending.')
meta('01',title='게임은 팔렸는데, 개발자는 왜 버티기 힘들까?',bottom='지원의 대가로 내주는 돈과 권리부터 보자',visualMarkers=[None,'국내 웹젠의','매출은 어떤 순서로','어떤 조건을'])
change('02',1,'개발자는 몇 년의 시간과 생활비를 게임에 먼저 투자합니다. 그런데 계약서에는 퍼블리셔가 회수할 돈이 먼저 적히고, 개발자의 몫은 비용을 뺀 뒤로 밀릴 수 있습니다. 저는 바로 이 순서를 문제 삼고 싶습니다. 실제 공개된 사례로, 게임이 팔린 뒤에도 개발팀이 위험해지는 과정을 보겠습니다.',
 'Developers invest years of work and living costs before release. A contract can put the publisher’s recovery first and leave the developer’s share behind the deductions. That priority is what I want to challenge. Public accounts show how a team can remain exposed even after its games sell.')
meta('02',visualMarkers=[None,'퍼블리셔가 회수할','개발자의 몫은','바로 이 순서'],bottom='개발자의 시간과 생활비도 먼저 들어간 투자다')
change('12',1,'현지 세금과 공동창업자 배분까지 거친 개인 몫은 약 칠만 삼천 달러였습니다. 오 년으로 나누면 한 해 약 만 사천육백 달러입니다. 퍼블리셔의 아시아 판매 지원을 받았다는 이 팀도, 총매출과 창업자의 생활비 사이에는 큰 간격이 있었습니다. 계약을 검토할 때는 이 마지막 숫자를 개발에 쓴 시간과 함께 봐야 합니다.',
 'After local taxes and the co-founder split, his personal share was about 73,000 dollars, or roughly 14,600 dollars per year across five years. This team acknowledged help with Asian sales, yet there was a wide gap between gross revenue and the founder’s living income. A prospective deal needs to be judged against that final amount and the time invested.')
meta('12',visualMarkers=['총매출이','현지 세금 전에는','개인 몫은','개발에 쓴 시간'],bottom='개인 몫 약 $73,000 ÷ 5년 ≈ 연 $14,600 · 개발자 자체 보고')
change('13',1,'개발자는 재무 관리 실수와 기대에 못 미친 퍼블리셔 지원을 함께 원인으로 꼽았습니다. 여기서 보이는 위험은 분명합니다. 자금이 바닥나면, 오랫동안 만든 게임의 권리까지 급하게 현금으로 바꿔야 합니다. 지원받고 출시한 뒤에도 그 권리를 지킬 수 있었는지, 계약의 성과를 거기까지 물어야 합니다.',
 'The developer cited both its own financial mistakes and disappointing publisher support. The danger is clear: once cash runs out, years of work and the rights behind it may have to be sold in a hurry. A publishing deal deserves to be judged by whether the team can keep its rights after release, too.')
meta('13',visualMarkers=['회사가 약','결국 십사만','지식재산권을','그 권리를 지킬'],bottom='현금이 부족해질수록, 내 게임의 권리도 싸게 넘어갈 수 있다')
change('03a',0,'국내에서는 네오위즈의 스컬과 산나비 같은 성공작이 자주 등장합니다. 그래서 현재 스팀 목록에 과거 계약 발표와 투자자 자료까지 더해 봤습니다. 메탈유닛, 댄디 에이스, 사망여각, 블레이드 어썰트, 언소울드, 아카, 셰이프 오브 드림즈까지, 외부 개발팀의 출시작 아홉 편을 확인했습니다.',
 'In Korea, success stories such as NEOWIZ’s Skul and SANABI are frequently cited. I checked current Steam listings alongside past contract announcements and investor materials. The released external-developer group contains nine titles, including Metal Unit, Dandy Ace, 8Doors, Blade Assault, Unsouled, Aka and Shape of Dreams.')
change('03a',1,'조사에서는 게임별 계약 시점과 개발사 관계도 나눴습니다. 플레비 퀘스트 팀은 개발 도중 네오위즈에 입사했고, 킬 더 섀도는 네오위즈 계약 발표 뒤 현재 스팀 배급사가 피닉스 게임으로 표시됩니다. 모바일과 온라인 게임, 출시 예정 계약도 별도 목록에 담았습니다. 개발자 생계를 따지려면, 이렇게 누구와 어떤 계약으로 출시했는지부터 맞춰야 합니다.',
 'The audit also separates contract dates and developer relationships. The Plebby Quest team joined NEOWIZ during development. Kill the Shadow announced a NEOWIZ deal, while its current Steam publisher is Phoenix Game. Mobile, online and upcoming projects have separate records. Judging livelihoods starts with matching each game to the actual team and contract.')
meta('03a',kind='catalog-v3',title='성공작 뒤에 있는 개발팀까지 확인하기',labels=['출시 외부 개발 9편','관계 변경 별도 검토','모바일·온라인·예정작'],notes=['현재 Steam에서 확인한 대상','플레비 퀘스트 / 킬 더 섀도','역대 전체 모집단은 미확정'],bottom='판매량과 함께 계약 상대·개발 기간·팀 규모를 봐야 한다',visualMarkers=[None,'출시작 아홉 편','플레비 퀘스트','모바일과 온라인'],sources=['neowiz-catalog-audit-v3','plebby-team','kill-shadow-official'])
change('03b',0,'그다음은 개발 기간과 사람 수입니다. 산나비 팀은 다섯 명이 약 사 년을 개발했다고 설명했습니다. 언소울드는 일 인 개발자가 약 육 년을 들였고, 셰이프 오브 드림즈는 두 명이 시작해 네 명 규모가 된 팀이 이 년 구 개월을 개발했다고 밝혔습니다. 출시 매출 한 줄 안에 이 시간이 전부 들어 있습니다.',
 'Next come the years and people invested. SANABI’s team described roughly four years with five members. Unsouled was a solo project lasting about six years. Shape of Dreams began with two people, grew to a four-person team and took two years and nine months. A single sales headline contains all those years of work.')
change('03b',1,'그래서 저는 몇 장 팔렸는지 다음에, 그 돈으로 몇 명이 몇 년을 버텼는지 묻겠습니다. 중간에 합류한 사람, 외주 작업, 퇴근 후 개발한 시간까지 따져야 합니다. 출시 때 인원에 달력의 연수를 곱해서 모든 사람이 그 기간 내내 일했다고 계산하면, 개발자의 실제 노동값을 잘못 평가하게 됩니다.',
 'After the number of copies sold, I want to know how many people that money supported, and for how long. Joining dates, contractors and after-work development all matter. Multiplying the launch headcount by calendar years can misstate the work people actually contributed.')
meta('03b',kind='team-years-v3',title='출시 매출에는 몇 년의 노동이 들어 있을까?',labels=['산나비','언소울드','셰이프 오브 드림즈'],notes=['약 4년 · 5명','약 6년 · 1인 개발','2년 9개월 · 시작 2명 → 팀 4명'],bottom='개발자 인터뷰 기준 · 참여 시점과 실제 노동시간은 별도 확인',visualMarkers=['산나비 팀은','언소울드는','셰이프 오브 드림즈는','실제 노동값'],sources=['sanabi-team-years','unsouled-team-years','shape-team-years'])
change('03c',0,'기준을 숫자로 잡아 보죠. 이천이십육년 최저임금의 월 환산액은 이백십오만 육천팔백팔십 원입니다. 세 사람이 삼 년 동안 이 수준의 급여를 받는다고 가정하면, 임금만 약 이억 삼천삼백만 원입니다. 사업주 부담 보험료와 퇴직금, 외주비와 장비값은 여기에 더 들어갑니다. 개발을 오래 할수록, 먼저 회수해야 할 우리 노동의 값도 커집니다.',
 'Here is a concrete benchmark. The 2026 Korean minimum wage converts to 2,156,880 won per month. Assuming three people receive that monthly pay for three years, wages alone come to about 233 million won. Employer insurance contributions, retirement allowances, outsourcing and equipment add further costs. A longer project increases the value of the team’s own work that needs recovering.')
change('03c',1,'요청하신 백 팀 중 몇 팀이 최저임금 이상의 수익을 얻었는지도 조사했습니다. 공개 자료에는 게임별 실제 정산금과 참여 기간별 보수가 충분히 나와 있지 않아, 그 비율은 산출할 수 없었습니다. 계약할 팀이라면 성공작 홍보와 함께 정산 사례를 요구해야 합니다. 직원 급여와 창업자가 실제 받은 돈, 다음 개발비까지 이어지는 계산표를 받아 보세요.',
 'I also investigated how many teams out of one hundred earned at least a minimum-wage-equivalent return. Public records lack sufficient game-specific settlements and compensation by participation period, so that rate cannot be calculated. A prospective partner should provide settlement examples alongside its success stories: employee pay, founders’ actual compensation and funds left for the next project.')
meta('03c',kind='labor-budget-v3',title='우리의 노동값은 얼마나 회수했을까?',labels=['월 2,156,880원','3명 × 36개월','임금만 232,943,040원'],notes=['2026년 · 월 209시간 환산','동일 급여를 받는 가상 팀','보험·퇴직금·외주·장비 추가'],bottom='최저임금 이상 수익 비율: 실제 정산·투입시간 자료 부족으로 산출 불가',visualMarkers=['월 환산액은','세 사람이 삼 년','이억 삼천삼백만','그 비율은 산출'],sources=['moel-minimum-wage-2026','neowiz-catalog-audit-v3'])
change('03',0,'이 질문을 신생 퍼블리셔에도 똑같이 해야 합니다. 레드브릭하우스 경영진은 설립 한 달 만에 백억 원을 유치했다고 밝혔고, 지스타에서는 국내 인디게임 여덟 편을 선보였습니다. 투자금과 출품작이 늘어날수록, 개발팀에는 누가 얼마를 투입하고 어떤 업무를 끝낼지 더 구체적인 약속이 필요합니다.',
 'New publishers deserve the same questions. Redbrick House executives said they raised ten billion won within a month of founding, and the company exhibited eight Korean indie games at G-Star. As funding and the portfolio grow, each development team needs clearer commitments on who will invest what and which tasks will actually be delivered.')
change('03',1,'인디케이터는 홍보와 커뮤니티, 출시와 자금 지원을 내세웁니다. 공식 목록에는 이천이십칠년 예정작이 여러 편 있습니다. 이제 실적을 쌓는 레이블의 약속을 믿고 장기 수익 배분부터 확정하면, 지원의 결과를 보기 전에 대가가 정해집니다. 테스트 지원은 프로그램의 조건을 보고 신청하고, 돈과 독점권을 나누는 계약은 실행 의무와 정산 조건까지 따로 따져야 합니다.',
 'INDIECATER offers PR, community operations, release support and funding assistance. Several titles on its official list are scheduled for 2027. Fixing a long-term revenue share with a new label prices the support before the team can see its results. Assess a testing programme under its programme terms, and examine enforceable delivery and settlement terms separately when revenue or exclusivity is involved.')
meta('03',kind='new-labels-v3',title='새 퍼블리셔의 약속은 얼마나 검증됐을까?',labels=['레드브릭하우스','INDIECATER','계약에 남길 질문'],notes=['100억 유치 인터뷰 · 지스타 8종','공식 목록에 2027년 예정작 다수','담당자 · 투입 예산 · 완료 기한'],bottom='지원 결과가 확인되기 전에 장기 배분·독점의 대가부터 고정된다',visualMarkers=['레드브릭하우스','인디케이터는','실행 의무와','정산 조건'],sources=['redbrick-interview','redbrick-gstar-2026','indiecater-official','business-analysis'])
change('04',1,'돈의 관점에서 보면 차이가 더 분명합니다. 직접 개발팀은 수년의 시간을 한 작품에 걸지만, 퍼블리셔는 여러 팀의 작품을 선별해 수익을 나눠 갖습니다. 홍보와 유통 조직도 여러 게임에 반복해서 쓸 수 있죠. 개발사가 한 게임에 쌓아 올린 가치를, 퍼블리셔는 여러 계약으로 모아 사업을 키울 수 있습니다.',
 'The commercial difference is clear. A development team commits years to one project; a publisher selects projects from several teams and earns a share across them. Its marketing and distribution operation can be reused. Value built by individual developers can therefore accumulate across the publisher’s portfolio of contracts.')
meta('04',visualMarkers=[None,'여러 팀의 작품','여러 게임에 반복','여러 계약으로'],bottom='개발사는 한 작품에 집중하고, 퍼블리셔는 여러 계약을 쌓는다')
change('03d',0,'네오위즈의 투자자 자료에도 외부 게임의 글로벌 판권을 확보하고, 오래 이어 갈 게임과 팬층을 넓히는 전략이 나옵니다. 직접 개발에 더해 외부 개발팀의 성과에도 참여하는 구조입니다. 자금과 판매망을 가진 회사가 왜 유망한 개발팀을 계속 찾는지 이해할 수 있죠.',
 'NEOWIZ’s investor materials describe securing global publishing rights and expanding enduring games and audiences. Alongside in-house development, the company participates in the output of external teams. This helps explain why a company with capital and distribution keeps seeking promising developers.')
meta('03d',kind='publisher-value-v3',title='개발팀의 작품이 퍼블리셔의 자산이 된다',labels=['외부 게임 발굴','글로벌 판권 확보','다음 계약으로 확장'],notes=['창작 역량을 선별','ZAKAZANE · $800만 계약','판매망과 팬층을 축적'],bottom='우리 게임이 상대 사업에 주는 가치도 계약 가격에 반영해야 한다',visualMarkers=['외부 게임의','자카자네의','팔백만 달러','독립 퍼블리셔의'])
change('05',1,'개발사는 자기 게임을 완성하고, 퍼블리셔는 여러 게임에 적용할 사업 기반을 쌓습니다. 개발팀이 만든 성과가 상대의 다음 투자와 판매망을 키우기도 합니다. 도움을 받는다는 이유로 낮은 조건을 받아들이기 전에, 내 게임이 그 사업에 보태는 자산의 가격부터 계산해야 합니다.',
 'The developer completes its game while the publisher builds an operation that serves many games. A team’s results can strengthen the partner’s next investments and distribution network. Before accepting weak terms in exchange for help, price the asset your game contributes to that business.')
meta('05',notes=['매체 · 번역 · 스토어','성공작과 실패작의 조합','내 게임이 더하는 자산의 가치'])
change('20',1,'이 개발자도 데모 피드백을 반영하고, 출시 뒤 오류와 이용자 문의를 직접 처리했습니다. 직접 할 수 있는 부분과 돈을 주고 맡길 부분을 나누는 겁니다. 번역이나 홍보처럼 필요한 서비스만 구입하는 선택도 있습니다. 이런 견적과 전체 수익 배분 계약의 가격을 비교하면, 계약을 거절할 기준도 생깁니다.',
 'The developer handled demo feedback, bugs and player support directly. The decision is which work to do and which services to buy. Translation or PR can be purchased separately. Comparing those quotes with the cost of an overall revenue-share deal gives a team a basis for declining an offer.')
meta('20',visualMarkers=[None,'직접 할 수 있는 부분','전체 수익 배분','거절할 기준'])
meta('07',title='먼저 받은 돈, 먼저 회수되는 돈')
change('08',1,'이 단계에서 십억 원이 육억 삼천만 원으로 줄었습니다. 환불과 플랫폼 비용은 직접 출시할 때도 부담하는 기본 비용입니다. 퍼블리싱 계약을 맺으면, 여기에 계약으로 정한 회수 비용과 상대의 배분 몫이 추가됩니다. 이제 그 추가 비용이 우리 몫을 얼마나 줄이는지 보겠습니다.',
 'Our one-billion-won example has already fallen to 630 million won. Refunds and platform charges are basic costs of direct publishing as well. A publishing deal adds contractual recoupment and the partner’s revenue share. Let us see what those additional terms leave for the developer.')
meta('08',visualMarkers=['소비자 결제액이','환불과','플랫폼 수수료를','그 추가 비용'])
change('09',1,'그 삼억 원을 오 대 오로 나누면 개발사의 출시 후 추가 정산은 일억 오천만 원입니다. 총매출 십억 원 가운데 이번에 추가로 받는 돈이 이만큼으로 줄었습니다. 오 대 오라는 보기 좋은 숫자 뒤에, 내 몫보다 먼저 빠지는 돈이 얼마나 긴 줄을 서 있는지 봐야 합니다.',
 'Split that remaining 300 million won equally and the developer receives an additional 150 million after release. That is the extra payment left from one billion won in consumer spending. Behind an attractive fifty-fifty split sits a queue of deductions that get paid before your share.')
change('10',0,'개발사로 들어온 돈도 모두 합쳐 보겠습니다. 개발 중 선급금 이억 원을 받았고, 출시 후 일억 오천만 원을 더한 총유입은 삼억 오천만 원입니다. 이미 받은 선급금을 한 번 포함해서, 이 프로젝트 전체로 받은 돈을 계산하는 겁니다.',
 'Now add all cash received by the developer: a 200-million-won development advance plus 150 million after release, for total receipts of 350 million. Count the advance once to establish the project’s total cash inflow.')
change('10',1,'앞에서 계산한 세 사람의 삼 년치 임금 기준은 약 이억 삼천삼백만 원이었죠. 총유입 삼억 오천만 원에서 그만큼을 확보하면, 나머지는 약 일억 천칠백만 원입니다. 여기서 외주와 장비, 회사 운영과 추가 인건비 부담까지 감당해야 합니다. 매출 십억이라는 숫자를 들었을 때 기대했던 여유가 얼마나 줄어드는지 보이실 겁니다.',
 'Our earlier three-person, three-year wage benchmark was about 233 million won. Reserving that from total receipts of 350 million leaves roughly 117 million for outsourcing, equipment, operating costs and additional employment costs. Notice how much narrower the margin becomes than the billion-won sales headline suggests.')
meta('10',kind='cash-labor-v3',title='매출 10억 뒤, 3년의 노동값을 치르면?',labels=['총유입 3.5억','임금 기준 약 2.33억','남은 약 1.17억'],notes=['선급금 포함 1회 계산','가상 팀 3명 × 3년','여기서 추가 비용 부담'],bottom='가상 계약 · 2026년 임금 수준을 적용한 비용 기준',visualMarkers=['선급금 이억 원','일억 오천만 원','삼억 오천만 원','나머지는 약'])
change('11',1,'그래서 예산 증액의 결정권을 놓치면 안 됩니다. 광고가 매출을 얼마나 늘릴지와 별개로, 계약상 비용을 부담할 내 몫은 줄어듭니다. 사전 승인, 비용 증빙, 회수 한도를 함께 적어야 합니다. 상대가 정한 지출을 내 정산에서 자동으로 나눠 부담하는 계약은 특히 경계해야 합니다.',
 'That makes control over budget increases crucial. Whatever extra sales an advertisement may generate, recoupable spending reduces the amount available for your share. Require prior approval, evidence and a recovery cap. Be especially wary of contracts that automatically charge your settlement for spending the other side controls.')
meta('11',visualMarkers=[None,'같은 매출에서','배분할 돈이','예산 증액의 결정권'])
change('23',0,'퍼블리싱을 판단할 때는 개발팀의 편에 서야 합니다. 투자금을 모은 회사가 우리를 찾는 이유는, 우리 게임에서 사업의 가치를 봤기 때문입니다. 개발팀도 몇 년의 시간과 창작물을 내놓습니다. 그 대가로 생활비와 다음 작품의 권리까지 지킬 수 있는 조건을 요구해야 합니다.',
 'Publishing should be judged from the development team’s side. A funded company approaches us because it sees commercial value in our game. The team contributes years of work and its creative assets. In return, it should demand terms that protect its livelihood and the rights needed for its next project.')
change('23',1,'지원 약속은 흐릿한데 회수 비용과 독점권만 분명한 계약은 거절할 이유가 충분합니다. 누구보다 우리 게임을 오래 팔아야 하는 사람은 우리 자신입니다. 잘 팔린 뒤에도 돈과 권리가 남도록 계약하세요. 상대가 투자금을 회수하는 만큼, 개발자도 자기 노동과 미래를 회수해야 합니다.',
 'A deal with vague support promises but precise recoupment and exclusivity terms offers ample reason to walk away. We have the strongest interest in the lasting value of our own game. Sign for money and rights that remain after sales arrive. As the publisher recovers its investment, the developer must recover the value of its work and preserve its future.')
meta('23',title='개발자도 자기 노동과 미래를 회수해야 한다',labels=['시간과 창작물','정산과 생활비','다음 작품의 권리'],notes=['개발팀이 먼저 투자한 자산','지원의 대가를 끝까지 계산','양보할 범위를 스스로 정하기'],bottom='좋은 제안서보다, 개발팀에 남는 돈과 권리',visualMarkers=['우리 게임에서','생활비와','다음 작품의','개발자도'])
# Replace contrastive annotations with direct definitions, retaining factual boundaries.
for r in rows.values():
 r['notes']=[s.replace('아님','별도').replace('보지 않기','와 회수 순서 확인') for s in r['notes']]
ordered=[rows[r['id']] for r in plan['chapters']]
plan.update(chapters=ordered,state='critical-v3-script-ready',thesis='퍼블리싱의 지원 약속 뒤에서 개발자의 정산·노동값·IP·출시권이 약해지는 구조를 비판한다. 특정 회사의 실패율이나 실제 노동보수를 공개되지 않은 숫자로 만들지 않는다.')
plan['approvals']['videoSelection']['userRevision']='2026-12-04: 반박형 해명 생략, 개발자 관점 비판 강화, NEOWIZ 계약·팀·기간·실수령 조사, 신생 레이블 지원 의무 검증'
plan['sourceCorrections'] += [
 {'claim':'현재 Steam 10개 다른 개발사명 = 독립 개발팀 10개','correction':'플레비 퀘스트 팀 2018년 NEOWIZ 입사. 현재 외부개발명 9개를 따로 검토. Kill The Shadow의 계약/현재 배급명 변동 별도. 역대 모든 게임으로 일반화 금지.'},
 {'claim':'일정 판매량이나 회사 연간 영업이익으로 최저임금 충족률 산출','correction':'게임별 실수령·급여·시간·고용변동이 필요. 공개자료 부족으로 비율 미산출. 미공개를 실패 또는 0%로 계산하지 않음.'},
 {'claim':'언소울드의 계약 결렬은 NEOWIZ 사례','correction':'2021년 1월 계약 결렬 보도가 5월 NEOWIZ 계약 전임. 해당 실패 귀속 금지.'}]
plan['chapterHandoffs']=[{'from':a['id'],'to':b['id'],'previousResult':a['bottom'],'nextNeed':b['title']} for a,b in zip(ordered,ordered[1:])]
plan['criticalV3Review']={'fullKoEnReadthrough':True,'wageExample':{'monthly2026':2156880,'people':3,'months':36,'wages':232943040,'developerCash':350000000,'remainingBeforeOtherCosts':117056960,'historicalWageClaim':False},'actualMinimumWageRate':None,'reason':'Missing title-specific paid compensation and complete person-time; known success cases and positive company financials retained in audit.','userReview':False}
save(P/'planning/production-plan.json',plan)
for fn,key in [('narration.ko.json','lines'),('narration.spoken-ko.json','lines'),('narration.en.json','english')]:save(P/'script'/fn,{'scenes':[{'id':r['id'],'title':r['title'],'lines':r[key]} for r in ordered]})
for lang,key in [('ko','lines'),('en','english')]: (P/f'script/readthrough.{lang}.txt').write_text('\n\n'.join(s for r in ordered for s in r[key])+'\n','utf-8')
title='게임은 팔렸는데 개발자는 돈이 없다? | 인디게임 퍼블리싱 계약의 함정'
out=['# '+title,'','전체 대본 · 개발자 관점 비판 수정본 · 2026-12-04','']
for r in ordered:out+=['## '+r['id']+' · '+r['title'],'','\n\n'.join(r['lines']),'','화면: '+' → '.join(r['labels']),'강조: '+r['bottom'],'근거: '+', '.join(r['sources']),'']
(P/'planning/outline.md').write_text('\n'.join(out),'utf-8')
changed=[];retained=[]
for r in ordered:
 for n,line in enumerate(r['lines'],1):
  key=f"{r['id']}-{n:02d}";same=old[r['id']]['lines'][n-1]==line;(retained if same else changed).append(key)
  f=L/'narration/chunks'/f'{key}-scene.wav'
  if not same and f.exists():
   dst=A/'changed-takes'/f.name;dst.parent.mkdir(parents=True,exist_ok=True);move_owned(f,dst)
for f in (L/'qa').glob('*asr*'):
 if f.is_file():move_owned(f,A/'qa'/f.name)
m=read(P/'project.json');m.update(status='critical-v3-production',publishReady=False);m['titles'].update(ko=title,en='The Game Sold. Why Is the Developer Still Broke? Indie Publishing Contracts');m['tts']['status']='changed-paragraph-regeneration';m['delivery']['localStorageRoot']='projects/indie-publishing-trap/production/local/critical-v3-delivery';save(P/'project.json',m)
save(P/'production/critical-v3-revision.json',{'previousReview':'production/local/critical-v2-delivery/output/indie-publishing-trap/index.html','preservedInputs':str(A.relative_to(P)).replace('\\','/'),'changedParagraphs':changed,'unchangedParagraphs':retained,'humanApproval':False,'youtubeAuthorized':False,'actualMinimumWageRate':None})
cp=read(P/'production/checkpoint.json');cp.update(stage='critical-v3-narration',humanReview='pending-new-revision',completed=['v2 review and inputs preserved','Full KO/EN critical script revision','Actual wage-rate evidence boundary and illustrative cost arithmetic checked'],pending=['Changed TTS','Measured current cut/captions/render','Final QA and wiki','Local user review'],updatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat());save(P/'production/checkpoint.json',cp)
scope=read(P/'production/worklist-scope.json');scope.update(status=cp['stage'],latestUserAddition=plan['approvals']['videoSelection']['userRevision']);save(P/'production/worklist-scope.json',scope)
wr=read(P/'production/worklist-row.json');wr.update(title=title,productionStatus='개발자 노동값·계약 위험 중심 v3 수정 중',executionStatus=cp['stage'],reviewStatus='v2 보존 / v3 제작 중',humanApproval=False);save(P/'production/worklist-row.json',wr)
print(json.dumps({'scenes':len(ordered),'changed':len(changed),'retained':len(retained),'wageArithmetic':plan['criticalV3Review']['wageExample']},ensure_ascii=False))
