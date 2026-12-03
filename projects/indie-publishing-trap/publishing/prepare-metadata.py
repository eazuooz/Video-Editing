from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';D=P/'publishing'
read=lambda p:json.loads(p.read_text('utf8'))
jobs=read(L/'visual-jobs.json');assert jobs['measured']
ko=read(P/'script/narration.ko.json');en=read(P/'script/narration.en.json')
wiki='https://www.yamyamcoding.com/42b0b1ff-a61e-81e3-b697-f6f18a30b7ba'
english_titles=['A successful game, but did the developer earn money?','Sales, settlements and mentoring accounts','Three different business models','Why publishing rather than internal development?','Reusable expertise and a portfolio of games','Publisher recoupment versus developer survival','MG, revenue share and recoupment','Following KRW 1 billion in sales','Fifty-fifty, but only KRW 150 million?','Additional settlement is not lifetime income','Who controls recoupable spending?','Northend Games: where USD 560,000 went','Rise of Industry: debt and an IP sale','Turn marketing promises into obligations','Ownership versus exclusive licensing','Who pays while launch is delayed?','Platforms, payment conditions and cross-collateralization','The right to verify your statements','Termination and an operational exit','Why Slotbound self-published','What a good publisher must deliver','Compare offers on one page','Their investment is not your safety net','Three things to check before signing']
english_titles={f'{i:02}':t for i,t in enumerate(english_titles,1)}
english_titles.update({'03a':'NEOWIZ: the released-game count','03b':'Three major sales milestones','03c':'Revenue and operating profit at two developers','03d':'Internal development and publishing investment','13a':'DragonSword: payment and termination','13b':'Who could release DragonSword again?'})
def chapters(script):
 out=[]
 for i,(j,s) in enumerate(zip(jobs['jobs'],script['scenes'])):
  sec=0 if j['id']=='01' else int(2+j['startFrame']/60)
  assert j['id']==s['id']
  out.append(f'{sec//60:02}:{sec%60:02} '+(english_titles[j['id']] if script is en else s['title']))
 return '\n'.join(out)
source_links=re.findall(r'\[([^\]]+)\]\((https://[^)]+)\)',(P/'sources/SOURCES.md').read_text('utf8'))
selected=['레드브릭하우스 인터뷰 후편','INDIECATER 공식 사이트','스마일게이트 STOVE 퍼블리싱 사업','Northend Games 공동창업자 공개 정산','Rise of Industry 개발사 공개 회고','Slotbound 개발자 인터뷰','웹젠 후속 입장 보도','가처분 결정 보도']
sources='\n'.join(f'{label}: {url}' for label,url in source_links if label in selected)
sources+='\n전체 근거·재무자료·게임 목록: '+wiki
sources+='\n게임 영상·스크린샷: '+', '.join(['Slotbound','Northend Tower Defense','Rise of Industry','Skul','SANABI','Shape of Dreams','DragonSword: Awakening'])
sources+='\n'+'\n'.join('https://store.steampowered.com/app/'+str(a)+'/' for a in [4459590,1669170,671440,1147560,1562700,2444750,4570720])
old=(R/'projects/ai-clones-real-risk/publishing/upload-description.ko.txt').read_text('utf8')
brand=old[old.index('🎮 게임 개발은'):old.index('출처·자료 및 제작 도구')]
body='''퍼블리셔는 왜 작은 인디 개발팀을 찾을까요? 투자금, 매출, 정산금은 서로 다른 돈입니다. 비용을 먼저 회수하는 계약에서 실제로 무엇이 남는지 살펴보고, 마케팅·IP·출시 지연·정산 검증·계약 종료까지 연결합니다.

레드브릭하우스의 100억 투자 유치 발언, INDIECATER·STOVE의 지원 구조, 네오위즈의 출시 목록과 개발사 재무자료, 웹젠·하운드13의 드래곤소드 분쟁을 다룹니다. Northend Games·Rise of Industry 공개 회고와 Slotbound의 직접 출시 선택도 비교합니다. 10억 원 정산표는 특정 회사와 무관한 가상 계약입니다.

📚 계산표와 계약 점검표 · 얌얌위키
'''+wiki+'\n\n'+chapters(ko)+'\n\n#인디게임 #퍼블리싱 #게임개발\n\n'+brand+'출처·자료 및 제작 도구\n'+sources+'\n\n화면: 공식 게임 홍보 영상의 사례 설명용 발췌와 자체 제작 관계도. 원본 홍보 음악은 제외했습니다.\n제작: Motion Canvas, FFmpeg, Qwen3-TTS(본인 음성), Whisper(자막 정렬·검수 보조)\nMusic: Nimbus — Eveningland (YouTube Audio Library)\nhttps://www.youtube.com/audiolibrary\n'
(D/'upload-description.ko.txt').write_text(body,'utf8')
eng='''Why do publishers seek small indie teams, and why can a commercially successful game leave little cash for the next project? We follow the money through deductions, recoupment and revenue sharing, then examine marketing commitments, IP licences, launch delays, reporting and exit terms.

Includes NEOWIZ's released-game catalog and developer financials, the Webzen–Hound13 DragonSword dispute, Redbrickhouse, INDIECATER, STOVE, Northend Games, Rise of Industry and Slotbound. The KRW 1 billion sales waterfall is hypothetical; advance payments and additional settlement are separate.

Companion article and contract checklist:
'''+wiki+'\n\n'+chapters(en)+'\n\n#IndieGames #GamePublishing #GameDevelopment\n\nYamYamCoding — game programming, graphics and development.\nCoaching: https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328\nCommunity: https://discord.gg/wZuqe7fqkR\n\nSources, footage and production tools\n'+sources+'\n\nOfficial promotional game excerpts used for commentary; source music omitted. Authored explanatory diagrams.\nMotion Canvas, FFmpeg, Qwen3-TTS (own voice), Whisper (alignment and review aid).\nMusic: Nimbus — Eveningland (YouTube Audio Library)\nhttps://www.youtube.com/audiolibrary\n'
assert len(body)<=5000 and len(eng)<=5000,(len(body),len(eng))
(D/'upload-description.en.txt').write_text(eng,'utf8')
data={'title':read(P/'project.json')['titles'],'descriptions':{'ko':'upload-description.ko.txt','en':'upload-description.en.txt'},'thumbnail':'thumbnail-v2.png','playlist':'게임 업계 이야기, 프로그래밍 이야기','wiki':wiki,'visibility':'no-upload-authorized','sourcesAtAbsoluteBottom':True,'titleBasis':'100억 is specific to Redbrickhouse interview; not claimed for all named organizations','thumbnailBasis':'50% is a conditional revenue split; asks what the denominator is'}
(D/'metadata.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
print('Metadata',len(body),len(eng),'characters; platform untouched')
