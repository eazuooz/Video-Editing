"""Independent KO/EN commentary; user anecdotes, verified facts and models separated."""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap'
current=P/'planning/production-plan.json'
if current.exists() and any(x.get('id')=='03a' for x in json.loads(current.read_text('utf8')).get('chapters',[])):
 raise RuntimeError('The NEOWIZ/DragonSword expanded script is authoritative; preserve it instead of rebuilding the initial draft.')
rows=[]
def scene(title,kind,ko,en,source,labels,notes,bottom,markers,moving=None):
 assert len(ko)==len(en)
 rows.append(dict(id=f'{len(rows)+1:02}',title=title,kind=kind,lines=ko,english=en,sources=source,labels=labels,notes=notes,bottom=bottom,markers=markers,moving=moving))
scene('잘 팔린 게임, 개발사도 돈을 벌었을까?','overview',[
'이 게임은 슬롯바운드입니다. 슬롯을 돌려 병사를 모으고, 몰려오는 적을 막는 게임이죠. 개발자는 퍼블리셔 없이 직접 출시했습니다. 그런데 요즘은 반대로, 큰 투자를 받은 퍼블리셔들이 이런 작은 개발팀을 적극적으로 찾아다닙니다.',
'게임을 만들 줄 아는 사람들이 왜 남의 게임을 유통하는 사업에 돈을 걸까요? 오늘은 그 돈이 들어오고 나가는 순서, 잘 팔려도 개발사에 돈이 남지 않는 이유, 그리고 계약 전에 지켜야 할 권리를 살펴보겠습니다.'
],[
'This is Slotbound: spin the slots to recruit units and defend against incoming enemies. Its developer released it without a publisher. Meanwhile, well-funded publishers are actively searching for small teams like this.',
'Why would experienced game-industry professionals invest in publishing other people’s games? We will follow the money, examine why strong sales may leave little for the developer, and identify the rights to protect before signing.'
],['slotbound-store','slotbound-interview','redbrick-back'],['투자금','정산 순서','개발사의 다음 작품'],['누구의 돈인가','누가 먼저 가져가나','무엇이 남는가'],'매출보다, 끝에 남는 돈과 권리',['오늘은','돈이 들어오고','계약 전에'],['slotbound',0,10])
scene('제가 들었던 매출과 정산의 간격','experience',[
'저도 여러 게임 개발자와 성공한 인디 개발자에게 멘토링을 받으면서 다양한 이야기를 직접 들었습니다. 매출은 십억 원대인데, 퍼블리싱을 거치고 개발자에게 남은 돈은 일억에서 이억 원 정도였다는 이야기까지요.',
'이 경험에서 제가 확인하고 싶은 건 매출 자랑이 아닙니다. 그 돈이 회사에 들어온 정산금인지, 선지급금을 합친 금액인지, 비용을 다 쓴 뒤의 이익인지입니다. 이름을 공개하지 않은 경험과 공개된 사례를 구분하고, 먼저 계약의 돈 흐름부터 보죠.'
],[
'Through mentoring from game developers, including successful indie developers, I have personally heard many experiences. Some described sales in the billion-won range but only one to two hundred million won left for the developer after publishing.',
'The important question is not the headline sales figure. Was that a settlement payment, total receipts including an advance, or profit after expenses? We will keep these unnamed experiences separate from public cases and first follow the contractual cash flow.'
],['user-experience'],['매출','정산금','남은 이익'],['소비자가 결제한 금액','계약에 따라 받는 돈','운영비를 쓴 뒤의 결과'],'서로 다른 숫자를 같은 돈으로 보지 않기',['매출은','그 돈이','비용을 다 쓴'])
scene('서로 다른 세 가지 사업','companies',[
'먼저 회사와 지원 프로그램을 구분해야 합니다. 레드브릭하우스는 인디게임 전문 퍼블리셔이고, 경영진 인터뷰에서 설립 한 달 만에 백억 원을 유치했다고 밝혔습니다. 인디케이터는 앤더스의 개발사 지원 레이블로, 홍보와 커뮤니티, 출시와 자금 조달을 돕습니다.',
'스마일게이트의 인디 부스트 랩은 유저가 참여하는 테스트 프로그램입니다. 스토브의 퍼블리싱 사업은 별도로 운영됩니다. 이 셋이 모두 백억 원을 받은 같은 종류의 회사라는 뜻은 아닙니다. 지원 신청과 수익 배분 계약도 다른 선택입니다.'
],[
'First, distinguish companies from support programs. Redbrickhouse is an indie publisher whose executives reported raising KRW 10 billion within a month of founding. INDIECATER is an NDUS developer-support label offering publicity, community, launch and funding support.',
'Smilegate’s INDIE BOOST LAB is a user-testing program, while STOVE operates a separate publishing business. These are not three identical companies that each raised KRW 10 billion. Applying for support is also different from signing a revenue-sharing deal.'
],['redbrick-back','indiecater-official','boost-lab','stove-publishing'],['레드브릭하우스','INDIECATER','INDIE BOOST LAB'],['인디게임 퍼블리셔','NDUS 개발사 지원 레이블','STOVE 유저 테스트 프로그램'],'지원 참여 ≠ 퍼블리싱 계약',['레드브릭하우스는','인디케이터는','스마일게이트의'])
scene('왜 직접 개발보다 퍼블리싱일까?','portfolio',[
'레드브릭하우스 경영진은 네오위즈에서 인디게임 발굴과 퍼블리싱을 담당했습니다. 독립한 이유로는 큰 조직에서 늦어지는 의사결정 대신 직접 빠르게 결정하고 싶었다고 설명했습니다. 이들의 경력에서 이미 쌓인 강점은 개발사 발굴과 사업화 경험인 셈입니다.',
'직접 개발은 한 팀이 수년간 한 게임의 완성을 책임집니다. 퍼블리싱은 여러 팀의 게임을 선별하고, 출시 경험과 판매망을 여러 작품에 활용하는 사업입니다. 돈의 관점에서 보면, 한 작품에 집중하는 대신 여러 작품으로 투자 기회를 넓힐 수 있습니다.'
],[
'Redbrickhouse’s executives previously handled indie scouting and publishing at Neowiz. They said they wanted to make decisions faster than a large organization allowed. Their established strength was finding developers and bringing games to market.',
'Internal development commits a team to completing one game over years. Publishing selects games from multiple teams and applies launch experience and distribution relationships across titles. Financially, it can spread investment opportunities across several projects.'
],['redbrick-front','redbrick-back','business-analysis'],['한 개발팀','여러 개발팀','공통 출시 조직'],['한 작품에 수년 집중','각 작품을 선별·지원','홍보·현지화·유통 경험 재사용'],'여러 작품을 다루는 사업 구조',['직접 개발은','퍼블리싱은','돈의 관점에서'])
scene('경험과 자본은 어디서 수익이 되나','leverage',[
'예를 들어 한 번 구축한 해외 매체와의 관계, 번역 검수 절차, 스토어 운영 경험은 다음 게임에도 쓸 수 있습니다. 잘 팔리는 작품이 생기면 다른 작품의 실패를 버틸 여지도 커집니다. 이것이 퍼블리싱이 가질 수 있는 규모와 분산의 이점입니다.',
'그렇다고 게임을 직접 만드는 일을 모두 버렸다는 뜻은 아닙니다. 인디케이터의 공식 사이트에도 자체 개발 라인업이 있고, 스마일게이트도 개발 사업을 합니다. 개발과 퍼블리싱 중 하나만 고르는 문제가 아니라, 자신이 잘하는 기능을 어디까지 사업으로 넓히느냐의 문제죠.'
],[
'An established media network, localization review process and storefront experience can serve the next game too. A successful title may help absorb losses elsewhere. These are potential benefits of scale and diversification in publishing.',
'That does not mean these businesses have all abandoned development. INDIECATER’s official site also lists original NDUS projects, and Smilegate develops games. The question is how far a business extends the functions it performs well.'
],['business-analysis','indiecater-official','smilegate-business'],['경험 재사용','작품별 분산','개발·사업화 병행'],['매체 · 번역 · 스토어','성공작과 실패작의 조합','하나만 선택하는 구조 아님'],'경험은 재사용하고, 작품별 위험은 분산',['한 번 구축한','잘 팔리는','그렇다고'])
scene('퍼블리셔의 회수와 개발사의 생존','risk',[
'문제는 그 분산이 개발자에게 그대로 주어지지는 않는다는 겁니다. 퍼블리셔는 여러 게임을 다뤄도, 작은 개발팀은 지금 만드는 한 작품에 생활비와 시간을 걸어 놓았을 수 있습니다. 같은 계약에 앉아 있어도 실패를 견딜 여력이 다릅니다.',
'계약에서 퍼블리셔가 투자비를 먼저 회수하도록 정했다면, 게임이 팔리는 동안에도 개발사에 추가 정산이 없을 수 있습니다. 퍼블리셔의 투자금 회수와 개발사의 다음 작품 제작비 확보는 서로 다른 목표입니다. 그래서 배분 비율보다 회수 순서를 먼저 봐야 합니다.'
],[
'The developer does not automatically receive the same diversification. A publisher may manage many titles, while a small team has committed its time and living expenses to one. Their capacity to survive failure is different.',
'If the contract gives the publisher priority recoupment, sales may produce no additional developer payout for a time. Recovering the publisher’s investment and funding the developer’s next game are different targets. Look at recoupment order before the headline split.'
],['business-analysis','user-transcript','wipo'],['퍼블리셔','개발팀','회수 순서'],['여러 작품에 분산 가능','한 작품에 생계 집중 가능','추가 정산의 시작점을 결정'],'투자금 회수 ≠ 개발팀의 생존',['퍼블리셔는','작은 개발팀은','계약에서'])
scene('MG는 공짜 보너스가 아니다','terms',[
'여기서 두 용어를 정리하겠습니다. 알에스는 매출이나 계약에서 정한 수익을 나누는 비율입니다. 엠지는 최소보장금인데, 계약에 따라 개발 중 먼저 지급하고 나중에 정산에서 회수하는 선급금 성격을 가질 수 있습니다.',
'먼저 받은 돈은 이미 개발에 썼더라도, 정산표에서는 회수할 금액으로 남습니다. 회수가 끝날 때까지 전액을 먼저 가져가는지, 일정 몫은 개발사에도 주는지 확인해야 합니다. 흥행 실패 때 개발자가 자기 돈으로 돌려줘야 하는지도 별도 조항입니다.'
],[
'Two terms matter here. Revenue share is the agreed split of sales or contract-defined revenue. A minimum guarantee, or MG, can function as an advance paid during development and recouped from later revenue, depending on the agreement.',
'Even if that advance has already funded development, it can remain on the recoupment ledger. Check whether all receipts first repay the advance or whether the developer receives some share during recoupment. Personal repayment after poor sales is a separate contractual question.'
],['user-transcript','wipo'],['Revenue Share (RS)','Minimum Guarantee (MG)','Recoupment'],['수익 배분 비율','최소보장금 · 계약별 지급 조건','선급금 · 합의 비용 회수'],'지원금인지, 회수되는 선급금인지',['알에스는','엠지는','회수가 끝날'])
scene('매출 10억 원부터 따라가 보기','waterfall-a',[
'화면의 숫자는 구조를 보여 주기 위한 가상 계약입니다. 소비자 결제액이 십억 원이고, 환불과 거래 단계 세금으로 일억 원을 빼면 구억 원입니다. 여기에 플랫폼 수수료를 삼십 퍼센트로 가정하면, 퍼블리셔에게 들어오는 금액은 육억 삼천만 원입니다.',
'아직 개발사 몫을 계산하지도 않았는데 십억 원이 육억 삼천만 원이 됐죠. 여기서 플랫폼 비용과 퍼블리셔의 배분을 구분해야 합니다. 직접 출시해도 플랫폼 비용과 환불은 사라지지 않습니다. 퍼블리싱 계약은 그 다음 돈을 어떻게 나눌지를 정합니다.'
],[
'These numbers illustrate a hypothetical contract. Start with KRW 1 billion in customer payments. Subtract KRW 100 million for refunds and transaction taxes, then assume a 30 percent platform fee. KRW 630 million reaches the publisher.',
'Before calculating the developer’s share, the headline billion has become 630 million. Platform deductions and the publisher’s share are different. Self-publishing does not eliminate platform fees or refunds; the publishing agreement governs the subsequent allocation.'
],['hypothetical-waterfall','steam-payments'],['총결제 10억','환불·거래세 −1억','플랫폼 −2.7억'],['가상 계약 · 원화','계산 기준 9억','30% 가정'],'플랫폼 정산 후 6.3억 원',['소비자 결제액이','환불과','플랫폼 수수료를'])
scene('50 대 50인데 왜 1억 5천일까?','waterfall-b',[
'이제 이 가상 계약에서 선급 개발비 이억 원과 합의된 마케팅·현지화 비용 일억 삼천만 원을 우선 회수한다고 해 보죠. 육억 삼천만 원에서 삼억 삼천만 원을 빼면, 배분할 금액은 삼억 원입니다.',
'그 삼억 원을 오 대 오로 나누면 개발사의 출시 후 추가 정산은 일억 오천만 원입니다. 매출 십억 원의 절반인 오억 원이 아닙니다. 절반을 받는다는 문장보다, 무엇을 뺀 뒤 남은 돈의 절반인지가 훨씬 중요합니다.'
],[
'Now assume this contract first recoups a KRW 200 million development advance and KRW 130 million in agreed marketing and localization costs. Subtracting KRW 330 million from 630 million leaves 300 million to divide.',
'A fifty-fifty split gives the developer KRW 150 million in additional post-launch settlement, not half of the original billion. The key question is: half of which amount, after which deductions?'
],['hypothetical-waterfall','user-transcript'],['플랫폼 정산 6.3억','선회수 −3.3억','남은 3억 ÷ 2'],['시작 금액','선급 2억 + 합의 비용 1.3억','개발사 추가 정산 1.5억'],'50%라는 숫자만 보면 놓치는 것',['선급 개발비','우선 회수한다고','오 대 오로'])
scene('정산금과 평생 번 돈은 다르다','cash-profit',[
'여기서 앞서 받은 선급금 이억 원을 잊으면 계산이 왜곡됩니다. 개발사로 들어온 돈을 모두 합치면 이억 원에 일억 오천만 원을 더한 삼억 오천만 원입니다. 출시 후 정산이 일억 오천만 원이라는 말과, 총수입이 그만큼이라는 말은 다릅니다.',
'그리고 그 삼억 오천만 원도 대표 개인의 이익이 아닙니다. 팀 급여, 외주, 장비, 회사 운영비와 세금을 여기서 부담합니다. 몇 년 동안 얼마를 썼는지까지 봐야 성공한 게임이 다음 작품을 만들 자금도 남겼는지 알 수 있습니다.'
],[
'Do not forget the KRW 200 million advance already paid. Total cash received by the developer is 350 million: the advance plus 150 million after launch. An additional settlement of 150 million is not the same as total lifetime receipts of that amount.',
'Nor is that 350 million the founder’s personal profit. Payroll, contractors, equipment, operating expenses and taxes still matter. Only the full cost over the development years shows whether the game financed the next project.'
],['hypothetical-waterfall','user-experience'],['선지급 2억','추가 정산 1.5억','회사 총유입 3.5억'],['개발 중 이미 지급','출시 이후 지급','개발사 비용 차감 전'],'회사 현금 유입 ≠ 대표 개인 이익',['선급금 이억 원','모두 합치면','대표 개인의'])
scene('비용을 결정하는 사람과 부담하는 사람','cost-control',[
'더 위험한 건 회수 비용이 계속 늘어나는 계약입니다. 같은 매출에서 마케팅 회수액이 일억 원 늘어나면, 앞의 예시에서는 배분할 돈이 삼억 원에서 이억 원으로 줄어듭니다. 개발사의 추가 정산도 일억 오천만 원에서 일억 원으로 줄죠.',
'광고를 더 하면 판매량이 늘 수도 있습니다. 그래서 중요한 건 광고 자체를 막는 것이 아니라, 누가 예산을 승인하고 어떤 비용을 얼마까지 회수할 수 있는지입니다. 비용 증액의 결정권은 상대에게 있고 부담은 내 정산에도 돌아오는 구조를 그냥 넘기면 안 됩니다.'
],[
'An uncapped recoupment balance can be more dangerous. At the same sales level, another KRW 100 million in recoupable marketing reduces the split pool from 300 million to 200 million, cutting the developer’s additional settlement from 150 million to 100 million.',
'Advertising may increase sales. The question is who approves the budget and which costs can be recouped up to what limit. Do not overlook a structure where someone else controls spending while your settlement also bears the cost.'
],['hypothetical-waterfall','user-transcript','wipo'],['매출 고정','회수비 +1억','추가 정산 −0.5억'],['다른 조건 동일','분배 전 공제 증가','1.5억 → 1억'],'비용 항목 · 한도 · 사전 승인',['마케팅 회수액이','개발사의 추가 정산도','누가 예산을'])
scene('실제 정산 공개: 56만 달러의 행방','northend',[
'실제 공개 사례도 보겠습니다. 노스엔드 게임즈의 공동창업자는 두 게임의 오 년간 총매출이 오십육만 달러였다고 밝혔습니다. 환불과 플랫폼 수수료, 원천징수와 지역 퍼블리셔 몫을 거쳐, 현지 세금 전에는 약 십칠만 이천 달러가 남았다고 설명했죠.',
'현지 세금과 공동창업자 배분까지 거친 개인 몫은 약 칠만 삼천 달러였습니다. 이 개발자는 퍼블리셔가 아시아 판매와 불법 복제 대응에 기여했다고도 인정했습니다. 여기서 봐야 할 것은 퍼블리셔만이 아니라, 총매출에서 개인 수입까지 이어지는 공제 전체입니다.'
],[
'Consider a public example. A Northend Games co-founder reported USD 560,000 in gross revenue across two games over five years. After refunds, platform fees, withholding and the regional publisher’s share, he described about USD 172,000 before local taxes.',
'After local taxes and the co-founder split, his own share was about USD 73,000. He also credited the publisher with improving Asian sales and tackling piracy. The lesson is the entire chain from gross revenue to personal income, not the publisher alone.'
],['northend-developer'],['총매출 $560k','현지 세전 약 $172k','개인 몫 약 $73k'],['두 게임 · 5년','환불·플랫폼·원천징수·지역 배분 후','현지 세금·공동창업자 배분 후'],'개발자 공개 회고 · 반올림된 금액',['총매출이','현지 세금 전에는','개인 몫은'],['northend',5.5,10])
scene('흥행 뒤에도 남은 부채와 IP 매각','industry',[
'라이즈 오브 인더스트리 개발사도 공개 회고에서 회사가 약 백오십만 달러를 받았지만, 수년간의 인건비와 운영비를 쓰고 결국 십사만 달러 부채를 안았다고 밝혔습니다. 버티기 위해 게임의 아이피를 오천 달러에 퍼블리셔에게 팔았다는 설명도 있습니다.',
'그 개발자는 기대보다 적었던 퍼블리셔 지원과 함께 자신의 계획과 재무 관리 실수도 이야기했습니다. 흥행 여부만 보고 다음 개발비를 쓰기 시작하면, 정산이 들어와도 회사가 버티지 못할 수 있습니다. 매출, 회사 수입, 현금 잔고를 따로 봐야 하는 이유입니다.'
],[
'In a public retrospective, the Rise of Industry developer said the studio received around USD 1.5 million but accumulated USD 140,000 in debt after years of payroll and operating costs. He said the studio sold the game’s IP to its publisher for USD 5,000 to stay afloat.',
'He discussed both less publisher support than expected and his own planning and financial-management mistakes. Spending on the next project based only on apparent success can leave a company unable to survive despite settlements. Sales, company receipts and cash balance are separate measures.'
],['industry-developer'],['회사 수입 약 $1.5M','최종 부채 약 $140k','IP 매각 $5k'],['개발자 공개 회고','인건비·운영비·계획 실패','회고에서 밝힌 매각 대금'],'흥행과 현금 잔고는 다른 문제',['회사가 약','결국 십사만','아이피를'],['industry',19,10])
scene('억대 마케팅 약속을 계약의 일로 바꾸기','marketing',[
'그러면 계약에서는 무엇부터 바꿔야 할까요? 먼저 마케팅입니다. 이억 원 상당의 홍보라는 표현만으로는, 실제 광고비인지 내부 인력의 평가 금액인지 알기 어렵습니다. 집행 채널과 기간, 현금 예산, 외주비와 내부 비용의 구분을 적어야 합니다.',
'그 비용을 매출에서 회수하는지, 증빙은 언제 받는지, 예산을 늘릴 때 내 승인이 필요한지도 함께 정합니다. 담당자와 실행 일정을 적고, 약속이 이행되지 않을 때의 조치까지 연결해야 합니다. 멋진 제안서가 실제 의무가 되는 지점입니다.'
],[
'What should change in the agreement? Start with marketing. “Promotion worth KRW 200 million” does not establish whether that means paid ads or the publisher’s valuation of staff time. Specify channels, timing, cash budgets, contractor costs and internal charges.',
'Also define whether those expenses are recoupable, when documentation is provided and whether increases require your approval. Identify the accountable people, delivery dates and remedies for nonperformance. That is how a polished pitch becomes an enforceable obligation.'
],['user-transcript','wipo'],['약속','실행','증빙'],['무엇을 · 언제 · 누가','채널 · 실제 예산 · 한도','회수 항목 · 보고 · 승인'],'“상당”을 실제 집행 조건으로 바꾸기',['마케팅입니다','집행 채널과','그 비용을'])
scene('내 IP인데 내가 못 쓰는 계약','rights',[
'다음은 아이피, 지식재산권입니다. 소유권이 개발사에 남는다는 문장만 보면 안 됩니다. 전 세계 모든 플랫폼의 독점 이용권을 오랫동안 넘기면, 이름은 내 소유여도 실제 판매와 활용은 묶일 수 있습니다.',
'게임 본편과 추가 콘텐츠, 후속작, 캐릭터 상품화, 영상화 권리를 따로 확인하세요. 계약이 끝나면 이용권이 돌아오는지, 다음 작품에도 우선 협상이나 제안 매칭 권리가 붙는지 봐야 합니다. 이번 작품의 돈 때문에 다음 작품의 선택권까지 넘기지 않는 겁니다.'
],[
'Next comes intellectual property. Developer ownership alone is not enough. A long exclusive license covering every territory and platform can constrain practical sales and exploitation even while the IP remains yours.',
'Check the base game, DLC, sequels, merchandise and screen adaptations separately. Determine when licenses revert and whether rights of first negotiation or offer matching extend to the next project. Do not casually trade future choices for funding this title.'
],['user-transcript','contract-analysis'],['IP 소유권','독점 이용권','차기작 권리'],['누구의 자산인가','어디서 · 언제까지 쓰나','후속작 · 우선 협상 범위'],'소유권 + 이용 범위 + 반환 조건',['소유권이','전 세계','후속작'])
scene('출시가 밀리면 누가 월급을 내나','milestones',[
'권리를 넘긴 뒤 출시가 계속 밀리면 더 곤란합니다. 완성도를 높인 뒤 출시한다는 조건만 있고 완료 기준이 불분명하면, 수정 요청과 승인 대기로 개발 기간이 늘어날 수 있습니다. 그동안 팀의 월급과 생활비는 계속 나갑니다.',
'빌드별 검수 기준, 답변 기한, 추가 수정의 범위와 비용을 정해야 합니다. 출시 최종 기한을 넘기거나 대금이 밀리면 어떻게 시정하고, 해결되지 않을 때 계약과 권리를 어떻게 정리하는지도 적어 두세요. 기다리는 시간이 곧 돈이기 때문입니다.'
],[
'A delayed release becomes more painful after you have granted rights. Without clear acceptance criteria, “release when quality is sufficient” can expand into repeated revisions and approval delays while wages and living costs continue.',
'Define build-acceptance criteria, response deadlines, the scope and cost of revisions, and remedies for missed release or payment deadlines. Set out how the contract and rights unwind if the problem remains unresolved. Waiting consumes real cash.'
],['user-transcript','contract-analysis'],['납품','검수·수정','출시·지급'],['구체적 완료 기준','답변 기한 · 변경 비용','최종 기한 · 시정 · 해지'],'승인 대기 중에도 비용은 나간다',['완료 기준이','팀의 월급과','빌드별 검수'])
scene('플랫폼이 늘면 좋은 계약일까?','scope',[
'스팀과 콘솔, 모바일까지 내준다는 제안도 범위를 따져봐야 합니다. 마지막 플랫폼 출시가 끝나야 잔금을 받는 조건이라면, 내가 완성한 피시 버전과 상관없이 다른 버전의 일정 때문에 돈이 묶일 수 있습니다.',
'지역과 플랫폼별 매출, 이식 비용과 지급 조건을 나눠 보세요. 한 플랫폼의 실패 비용을 다른 플랫폼의 수입에서도 회수하는 교차 회수 조항이 있는지도 확인합니다. 내가 받는 지원과 넘기는 권리의 범위를 같은 표에서 비교해야 합니다.'
],[
'An offer to launch on Steam, consoles and mobile also requires scrutiny. If the final payment depends on the last platform launch, delays on another version can hold up payment even though your PC build is complete.',
'Separate revenue, porting costs and payment conditions by territory and platform. Check for cross-collateralization, where costs from one part of the deal are recouped from income elsewhere. Compare support received and rights granted in the same table.'
],['user-transcript','wipo'],['PC','콘솔','모바일'],['이미 납품 완료','이식·인증 지연 가능','출시 시점 별도'],'전체 플랫폼 완료까지 잔금이 묶이는가',['마지막 플랫폼','지역과 플랫폼별','교차 회수'])
scene('정산표를 검증할 권리','accounting',[
'돈의 범위를 정했으면 확인할 방법도 있어야 합니다. 판매량과 할인, 환불, 수수료, 회수 비용이 지역과 플랫폼별로 보이는 정산표를 요청하세요. 몇 달에 한 번 지급하는지와 이의를 제기할 수 있는 기간도 중요합니다.',
'자료 열람과 정산 검증 권한, 비용 증빙, 누락을 발견했을 때의 수정 절차를 연결해야 합니다. 상대가 보내 준 합계 숫자만으로 끝내면, 돈이 적은 이유를 확인하기 어렵습니다. 계약의 오 대 오가 실제 정산에서도 오 대 오인지 볼 수 있어야 합니다.'
],[
'Defined money terms also need a way to verify them. Ask for statements showing units, discounts, refunds, fees and recoupable costs by territory and platform. Payment frequency and the period for disputing a statement matter too.',
'Connect access and audit rights with cost evidence and a correction process. A single total supplied by the other party makes shortfalls hard to investigate. You need to be able to verify that the agreed split is the split actually applied.'
],['user-transcript','wipo'],['매출 내역','공제 증빙','검증·수정'],['국가 · 플랫폼 · 할인 · 환불','무엇을 언제 얼마나 썼나','열람 · 감사 · 이의 기한'],'합계뿐 아니라 계산 근거를 받기',['판매량과 할인','회수 비용이','자료 열람과'])
scene('분쟁보다 먼저, 나갈 수 있는 길','exit',[
'계약이 잘 안 됐을 때 나갈 수 있는지도 봐야 합니다. 미지급이나 장기 미출시, 지원 중단 때의 시정 기간과 해지 조건을 정하고, 종료 뒤 스토어 계정과 빌드, 이용자 대응을 누가 넘겨받는지 연결합니다.',
'해외 법원에서만 다투도록 되어 있거나 손해배상 부담이 한쪽에 몰려 있으면, 작은 팀은 권리가 있어도 행사하기 어렵습니다. 서명 전에 게임 계약을 다뤄 본 전문가에게 정산표와 실제 운영 계획을 함께 보여 주세요. 계약서 한 장만 떼어 보면 놓치는 부분이 있습니다.'
],[
'Check the exit path before problems arise. Define cure periods and termination rights for nonpayment, prolonged nonrelease or discontinued support, and specify who receives storefront control, builds and player-support responsibilities afterward.',
'Distant litigation venues or heavily one-sided liability can make rights impractical for a small team to exercise. Before signing, ask a professional experienced in game agreements to review the settlement model and operating plan alongside the contract.'
],['user-transcript','contract-analysis'],['위반·중단','시정·해지','권리·운영 반환'],['미지급 · 장기 미출시','기한과 조건','스토어 · 빌드 · 이용자 대응'],'권리가 있어도 행사 못 하는 구조를 피하기',['나갈 수 있는지','시정 기간과','종료 뒤'])
scene('슬롯바운드는 왜 직접 출시했을까?','self-publish',[
'이 조건들을 검토하다 보면 다른 선택도 보입니다. 슬롯바운드 개발자는 인터뷰에서 퍼블리셔 제안을 받았지만, 자신이 넘겨야 할 몫에 비해 제안이 매력적이지 않아 직접 출시했다고 설명했습니다. 스팀에서도 개발사와 배급사가 모두 옵티마 아치로 표시됩니다.',
'그렇다고 혼자 출시하면 홍보와 운영이 사라지는 건 아닙니다. 이 개발자도 데모 피드백을 반영하고, 출시 뒤 오류와 이용자 문의를 직접 처리했습니다. 직접 할 수 있는 부분과 돈을 주고 맡길 부분을 나눌 수 있다면, 전체 수익 배분 계약 말고 필요한 서비스만 구입하는 선택도 있습니다.'
],[
'These questions reveal alternatives. Slotbound’s developer said the offers received did not justify the share being requested, so he self-published. Steam lists Optima Arch as both developer and publisher.',
'Self-publishing does not remove publicity or operations. He incorporated demo feedback and handled bugs and player questions after launch. If you can separate what to handle internally from what to outsource, buying specific services may be an alternative to a broad revenue-share deal.'
],['slotbound-interview','slotbound-store','business-analysis'],['직접 출시','필요한 서비스 구입','포괄 퍼블리싱'],['통제권 · 업무 부담','번역 · PR · QA 등','지원 범위와 몫 비교'],'수익을 나눌 만큼 필요한 지원인가',['슬롯바운드 개발자는','직접 처리했습니다','필요한 서비스만'],['slotbound',33,15])
scene('좋은 퍼블리셔를 고를 때의 질문','value',[
'퍼블리셔가 꼭 필요한 팀도 있습니다. 개발을 끝낼 자금이 부족하거나, 콘솔 이식과 인증, 여러 언어의 품질 보증, 해외 운영을 혼자 감당하기 어려울 때입니다. 중요한 건 유명한 로고가 아니라, 그 팀이 내 부족한 부분을 실제로 메워 주느냐입니다.',
'계약했던 개발사에게 직접 물어보세요. 잘된 게임만이 아니라 기대보다 덜 팔린 게임에서도 지원과 정산이 지켜졌는지요. 같은 장르와 시장의 실적, 실제 담당 인력, 출시 후 지원 계획을 확인해야 내가 내어 주는 몫의 값을 판단할 수 있습니다.'
],[
'Some teams genuinely need a publisher: to finish development, handle console porting and certification, provide multilingual quality assurance, or operate internationally. The question is whether this team can actually fill your gaps, not how famous its logo is.',
'Speak to developers it has worked with, including those whose games underperformed. Were support and settlements delivered there too? Relevant genre and market experience, assigned staff and post-launch plans help establish what your revenue share is purchasing.'
],['user-transcript','business-analysis'],['부족한 역량','실제 담당자','기존 개발사 확인'],['자금 · QA · 포팅 · 해외 운영','이름 · 역할 · 투입 범위','성공작과 부진작 모두'],'큰 로고보다 검증된 실행',['개발을 끝낼 자금','실제 담당','기대보다 덜'])
scene('서명 전에 한 장으로 비교하기','checklist',[
'마지막으로 제안서를 한 장에 비교해 보세요. 먼저 선지급금과 배분 기준, 회수 비용과 한도, 언제 내 통장에 들어오는지 적습니다. 그리고 아이피와 독점 범위, 출시와 지원 의무, 실패했을 때 나오는 조건을 적습니다.',
'잘 팔릴 때만 계산하지 말고, 기대보다 덜 팔리거나 출시가 반년 밀려도 팀이 버티는지 보세요. 퍼블리셔가 회수한 뒤에야 내 정산이 시작된다면, 그때까지 필요한 운영비를 누가 마련할지도 답이 있어야 합니다. 이것이 연락을 받았다는 기쁨보다 먼저 확인할 일입니다.'
],[
'Finally, compare offers on one page: advance, revenue definition, recoupable items and caps, and payment dates. Add IP and exclusivity, launch and support obligations, and the exit terms if the relationship fails.',
'Model weak sales and a six-month delay as well as success. If your settlement starts only after publisher recoupment, who funds operations until then? These questions matter more than the excitement of receiving an approach.'
],['user-transcript','contract-analysis'],['돈','권리','실행·출구'],['기준 · 회수 · 한도 · 지급','IP · 플랫폼 · 지역 · 기간','의무 · 기한 · 해지 · 반환'],'좋은 경우와 나쁜 경우를 같은 표에',['선지급금과','아이피와','실패했을 때'])
scene('퍼블리셔의 투자금이 내 안전망은 아니다','conclusion',[
'백억 원의 투자금은 퍼블리셔가 사업을 펼칠 자금입니다. 내 게임의 흥행이나 내 정산을 보장하는 돈은 아닙니다. 개발자를 찾아오는 것은 좋은 게임이 그 사업의 중요한 자산이기 때문입니다. 그래서 개발자도 자신이 내어 주는 가치의 가격을 따져야 합니다.',
'퍼블리싱은 성공의 필수 통과 의례가 아닙니다. 필요한 지원을 얻는 대신 돈과 권리를 나누는 사업 계약입니다. 잘 팔리는 계약을 넘어, 팔린 뒤에도 내가 다음 게임을 만들 수 있는 계약인지 보세요. 사인보다 먼저 확인할 것은 바로 그겁니다.'
],[
'A publisher’s KRW 10 billion investment finances its business; it does not guarantee your game’s success or your payout. Publishers seek developers because good games are valuable to that business. Developers should price what they contribute too.',
'Publishing is not a mandatory rite of passage. It is a business agreement exchanging money and rights for support. Look beyond sales potential to whether the agreement leaves you able to make the next game after this one sells.'
],['business-analysis','user-experience'],['투자 유치','좋은 게임 확보','개발사의 다음 게임'],['퍼블리셔의 사업 자금','사업에 필요한 핵심 자산','내 계약이 남기는 결과'],'내 몫의 돈과 권리로 다음 작품을 만들 수 있는가',['퍼블리셔가 사업을','중요한 자산','다음 게임을'])
scene('계약 전에 기억할 세 가지','recap',[
'배분율보다 공제와 회수 순서. 매출보다 현금 흐름. 로고보다 실행 의무와 권리. 이 세 가지를 확인하고 계약하세요.'
],[
'Deductions and recoupment before the headline split. Cash flow before sales headlines. Obligations and rights before the logo. Check all three before signing.'
],['summary'],['공제·회수 순서','현금 흐름','실행 의무·권리'],['배분율만 보지 않기','다음 작품까지 버틸 돈','지원과 권리를 함께 확인'],'팔린 뒤에도 다음 게임을 만들 수 있도록',['공제와','현금 흐름','실행 의무'])

def save(name,data):(P/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf-8')
aliases={'슬롯바운드':'슬롯바운드','라이즈 오브 인더스트리':'라이즈 오브 인더스트리','아이피':'아이피'}
save('script/narration.ko.json',{'scenes':[{'id':r['id'],'title':r['title'],'lines':r['lines']} for r in rows]})
save('script/narration.spoken-ko.json',{'scenes':[{'id':r['id'],'title':r['title'],'lines':r['lines']} for r in rows]})
save('script/narration.en.json',{'scenes':[{'id':r['id'],'title':r['title'],'lines':r['english']} for r in rows]})
save('script/pronunciation.json',{'aliases':aliases,'policy':'Numeric values are written in Korean speech forms; screen cards retain standard numeric labels and canonical terms.'})
plan=json.loads((P/'planning/production-plan.json').read_text('utf-8'));plan['chapters']=rows
plan['sourceSectionMap']=[{'source':'00:00 / 08:41 development control and release delays','scenes':['16','19']},{'source':'01:05 funding, marketing and risk sharing','scenes':['04','05','06','21']},{'source':'02:08 revenue share and IP','scenes':['07','08','09','10','11','15']},{'source':'03:12 marketing promises and operating support','scenes':['14','21']},{'source':'04:19 regions and platforms','scenes':['17']},{'source':'05:25 term, termination, payment','scenes':['16','18','19']},{'source':'06:31 MG, recoupment, platform approval and QA','scenes':['07','09','21']},{'source':'07:36 localization and disputes','scenes':['14','19','21']},{'source':'09:47 publisher track record and fit','scenes':['21']},{'source':'12:00–15:13 meeting publishers and premature expectations','scenes':['22'],'omissionReason':'Specific contact channels and exhibition preparation are off this selected downside/business-model topic; retain warning against treating an approach as success.'},{'source':'15:13–end negotiation, defined marketing budget, careful review','scenes':['14','19','22','23']},{'source':'New user emphasis company strategy, actual financial cases, Slotbound','scenes':['01','02','03','04','05','12','13','20']}]
plan['chapterHandoffs']=[{'from':a['id'],'to':b['id'],'previousResult':a['bottom'],'nextNeed':b['title']} for a,b in zip(rows,rows[1:])]
plan['numericModel']={'type':'hypothetical, not any named company contract','gross':1_000_000_000,'refundsAndTransactionTaxes':100_000_000,'platformFeeBasis':900_000_000,'platformRate':0.30,'platformFee':270_000_000,'netReceipts':630_000_000,'recoupableAdvance':200_000_000,'otherAgreedRecoupableCosts':130_000_000,'royaltyPool':300_000_000,'developerShare':0.5,'additionalSettlement':150_000_000,'totalDeveloperReceiptsIncludingAdvance':350_000_000,'profit':'Not calculated; company operating costs/taxes unspecified','sensitivityExtraCost':100_000_000,'sensitivityAdditionalSettlement':100_000_000}
plan['evidenceBoundary']={'userMentoring':'First-person permitted only for exactly the experience supplied by user. No invented names, dates, companies or detailed terms.','namedCompanies':'Business models and stated motives only; hypothetical unfavorable contract not attributed to named companies.','northend':'Self-reported rounded USD totals; not audited and not universal tax rates. Publisher contribution retained.','industry':'Developer account; own financial planning mistakes retained; no publisher culpability verdict.','intent':'Portfolio and reuse economics explicitly analytical, not inferred private intent.'}
plan['state']='script-ready-for-visual-preflight';save('planning/production-plan.json',plan)
out=['# 100억 받은 퍼블리셔가 당신의 게임을 찾는 이유','', '제작용 전체 대본 · 산업 분석 · 2026-12-03','', '핵심: 불리한 정산과 권리 구조를 구체적으로 설명하되, 확인된 회사 소개·개발자 공개 회고·사용자 경험·가상 계산을 서로 섞지 않는다.','']
for r in rows:
 out+=['## '+r['id']+'. '+r['title'],'','\n\n'.join(r['lines']),'','화면: '+r['kind']+' — '+' → '.join(r['labels']), '강조: '+r['bottom'],'근거: '+', '.join(r['sources']),'']
(P/'planning/outline.md').write_text('\n'.join(out),'utf-8')
(P/'script/readthrough.ko.txt').write_text('\n\n'.join(l for r in rows for l in r['lines'])+'\n','utf-8')
save('publishing/title-plan.json',{'candidates':[{'title':'100억 받은 퍼블리셔가 당신의 게임을 찾는 이유 | 인디게임 계약의 함정','support':['03','04','05','06','23']},{'title':'10억 팔아도 내 몫은 1억? 퍼블리싱 계약에서 놓치는 것','support':['08','09','10','11'],'constraint':'Hypothetical number must remain explicitly identified in video and description; no named-company allegation.'},{'title':'게임은 잘 팔렸는데 돈이 없다? 인디 개발자가 계약 전에 볼 것','support':['12','13','14','22']}],'selected':0,'thumbnailConcept':'게임은 팔렸는데 / 내 돈은 어디에? Money-flow illustration, no company logo accused of theft.','publicationAuthorized':False})
assert plan['numericModel']['netReceipts']-330_000_000==300_000_000
assert all(len(r['markers'])==3 for r in rows)
assert all(m in ''.join(r['lines']) for r in rows for m in r['markers'])
print('Prepared',len(rows),'scenes',sum(len(r['lines']) for r in rows),'paragraphs',sum(len(l) for r in rows for l in r['lines']),'Korean characters')
