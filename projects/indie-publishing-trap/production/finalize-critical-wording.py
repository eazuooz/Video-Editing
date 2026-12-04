"""Final wording edits after the in-flight batch, preserving its takes."""
from pathlib import Path
import json, shutil, datetime
P=Path(__file__).resolve().parents[1]
L=P/'production/local'; A=L/'revisions/critical-v3-final-wording'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def save(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not A.exists(), 'One-time wording revision already applied'
A.mkdir(parents=True)
plan=read(P/'planning/production-plan.json'); rows={r['id']:r for r in plan['chapters']}
changes={
 '01':(
 '게임은 수억 원어치 팔렸는데, 개발자가 가져간 돈은 기대보다 훨씬 적습니다. 몇 년 동안 만든 게임의 권리를 헐값에 넘기고, 자기 게임을 다시 출시하려고 법정까지 간 사례도 있습니다. 퍼블리싱 계약에서 지원 약속만 보고 사인하면, 이런 위험까지 떠안을 수 있습니다. 오늘은 개발자의 돈과 권리를 줄이는 계약의 함정을 비판적으로 보겠습니다.',
 'Games can sell hundreds of millions of won, while developers take home far less than expected. Other cases include selling years of work and the rights behind it cheaply, or going to court to release a game again. Signing on the strength of promised publishing support can expose a team to those risks. Today we take a critical look at contract terms that erode developers’ income and control.'),
 '12':(
 '현지 세금과 공동창업자 배분까지 거친 개인 몫은 약 칠만 삼천 달러였습니다. 오 년으로 나누면 한 해 약 만 사천육백 달러입니다. 아시아 판매 지원을 받은 이 개발자는 태국에서 이 수입으로 생활하며 다음 게임을 만들고 있습니다. 다음 작품은 일 인 개발과 직접 출시로 배분 몫을 줄이겠다고 밝혔죠. 총매출을 키우는 일과 내가 가져갈 몫을 지키는 일을, 계약 전에 함께 계산해야 합니다.',
 'After local taxes and the co-founder split, his personal share was about 73,000 dollars, or roughly 14,600 dollars per year across five years. Having received support with Asian sales, he now lives on this income in Thailand while making his next game. He plans to develop solo and self-publish the next title to reduce the shares he gives up. Before signing, calculate both how to grow sales and how much you will retain.'),
 '03a':(
 '대표작 몇 편이 잘 팔렸다는 사실만으로 우리 팀의 미래를 맡기기에는 대가가 큽니다. 퍼블리셔는 여러 작품 중 하나를 계약하지만, 우리는 몇 년의 노동을 그 한 작품에 걸죠. 성공작 이름을 보여 줄 때, 다른 개발팀은 개발비를 회수했는지, 몇 년 뒤 어떤 돈을 받았는지도 함께 물어야 합니다. 이 질문 없이 사인하면 위험을 떠안는 쪽은 개발팀입니다.',
 'A few successful titles are too little evidence on which to stake our team’s future. A publisher signs one of many projects; we commit years to that single game. When shown success stories, ask whether other teams recovered their development costs and what they actually received after years of work. Signing without those answers leaves the development team carrying the risk.'),
 '03c':(
 '개발 기간과 인원을 고려하면, 백 팀 중 몇 팀이 자기 노동값을 회수했는지가 중요해집니다. 공개 자료에는 게임별 실제 정산금과 참여 기간별 보수가 충분히 나와 있지 않아, 그 비율은 산출할 수 없었습니다. 계약할 팀이라면 성공작 홍보와 함께 정산 사례를 요구해야 합니다. 직원 급여와 창업자가 실제 받은 돈, 다음 개발비까지 이어지는 계산표를 받아 보세요.',
 'Once team size and development time are considered, the important question is how many teams out of one hundred recovered the value of their work. Public records lack sufficient game-specific settlements and compensation by participation period, so that rate cannot be calculated. Ask prospective publishing partners for settlement examples alongside their success stories: employee pay, founders’ actual compensation and funds left for the next project.')}
for folder in ['planning','script']:
 (A/folder).mkdir()
for name in ['production-plan.json','outline.md']: shutil.copy2(P/'planning'/name,A/'planning'/name)
for name in ['narration.ko.json','narration.spoken-ko.json','narration.en.json','readthrough.ko.txt','readthrough.en.txt']: shutil.copy2(P/'script'/name,A/'script'/name)
for sid,(ko,en) in changes.items():
 n=0 if sid=='01' else 1
 rows[sid]['lines'][n]=ko; rows[sid]['english'][n]=en
 f=L/'narration/chunks'/f'{sid}-{n+1:02}-scene.wav'
 assert f.is_file(), f
 assert f.resolve().is_relative_to(L.resolve())
 shutil.move(str(f),str(A/f.name))
rows['03a'].update(visualMarkers=[None,'출시작 아홉 편','퍼블리셔는','다른 개발팀은'],labels=['출시 외부 개발 9편','수년의 노동','실제 정산과 다음 개발비'],notes=['현재 Steam에서 확인한 대상','한 작품에 걸린 개발팀의 시간','성공작 뒤에 확인할 결과'],bottom='성공작 이름 다음에는 실제 정산과 다음 개발비를 묻자')
rows['12']['visualMarkers']=['총매출이','현지 세금 전에는','개인 몫은','직접 출시로']
plan['criticalV3Review']['finalWording']={'changed':['01-01','12-02','03a-02','03c-02'],'reason':'Remove production-chat phrasing and lengthy catalog methodology; accurately retain Northend author’s living-income context and next-title self-publishing plan. No claim that this developer cannot afford living costs.'}
save(P/'planning/production-plan.json',plan)
for fn,key in [('narration.ko.json','lines'),('narration.spoken-ko.json','lines'),('narration.en.json','english')]:save(P/'script'/fn,{'scenes':[{'id':r['id'],'title':r['title'],'lines':r[key]} for r in plan['chapters']]})
for lang,key in [('ko','lines'),('en','english')]: (P/f'script/readthrough.{lang}.txt').write_text('\n\n'.join(s for r in plan['chapters'] for s in r[key])+'\n',encoding='utf-8')
title=read(P/'project.json')['titles']['ko'];out=['# '+title,'','전체 대본 · 개발자 관점 비판 수정본 · 2026-12-04','']
for r in plan['chapters']:out+=['## '+r['id']+' · '+r['title'],'','\n\n'.join(r['lines']),'','화면: '+' → '.join(r['labels']),'강조: '+r['bottom'],'근거: '+', '.join(r['sources']),'']
(P/'planning/outline.md').write_text('\n'.join(out),encoding='utf-8')
save(A/'receipt.json',{'changed':['01-01','12-02','03a-02','03c-02'],'previousTakesPreserved':True,'at':datetime.datetime.now(datetime.timezone.utc).isoformat()})
print('Final wording changes saved; previous takes preserved',flush=True)
