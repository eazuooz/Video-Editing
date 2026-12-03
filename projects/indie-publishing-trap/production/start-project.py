"""Start only the user-selected publishing investigation; preserve other work."""
from pathlib import Path
import json,hashlib,shutil
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap'
for f in ['script','planning','sources','publishing','audio','production/local/assets','production/local/review','production/local/qa','production/local/edit','production/local/narration','production/local/graphics']:(P/f).mkdir(parents=True,exist_ok=True)
def save(name,value):(P/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
src=Path('C:/Users/1/.codex/attachments/30f06eb2-d080-4709-87f6-62f02797f2ab/붙여넣은 텍스트.txt')
assert not (P/'project.json').exists(),'Preserve existing project'
shutil.copy2(src,P/'production/local/source-transcript.txt')
request='퍼블리싱 회사들이 인디 개발자를 찾는 사업적 이유, 개발사 정산·IP·출시 통제의 단점을 중심으로 첨부 대본과 실제 사례를 참고해 영상 제작'
save('production/checkpoint.json',{'project':P.name,'stage':'research-and-preproduction','selectedOnKst':'2026-12-03','userRequest':request,'scope':'Selected full video, independent sources, KO/EN narration, local review outputs, companion wiki and scoped Git. No YouTube upload, scheduling or unrelated production.','sourceSha256':hashlib.sha256(src.read_bytes()).hexdigest(),'humanReview':'pending','publicationAuthorized':False,'completed':[],'pending':['source verification','script','footage and visuals','narration','final render and QA','wiki']})
save('planning/production-plan.json',{'schemaVersion':1,'project':P.name,'approvals':{'videoSelection':{'status':'production-authorized','authorizedScope':['research','script','footage','tts','edit','qa','wiki','local-review'],'userEvidence':request}},'thesis':'퍼블리셔에게 좋은 회수 구조가 개발사의 생존과 일치하지 않을 수 있다. 매출보다 정산 순서·현금 흐름·권리와 실행 의무를 협상한다.','format':'industry-status-and-contract-economics','ratioPolicy':'reality-check-no-ratio-v1','ratioReason':'Named publisher business models, official platform records and money-flow investigation; no unrelated gameplay quota.','sourceCorrections':[{'claim':'Three named organizations all raised 100억 and abandoned internal development','correction':'100억 reported for Redbrickhouse interview only. INDIECATER is NDUS support label; official site also lists NDUS ORIGINALS. Smilegate INDIE BOOST LAB is a user feedback program, while STOVE has a distinct publishing business.','status':'verified-official-and-interview'},{'claim':'10억 sales and developer takes 1~2억 is a named company result','correction':'User mentoring anecdote stays anonymous and user-attributed. Worked waterfall is explicitly hypothetical and separately shows advance, launch settlement and operating profit.','status':'scope-fixed'}],'sourceSectionMap':[],'chapters':[],'publishingAuthorized':False,'productionChoices':{'visuals':'Motion Canvas progressive money waterfall, contract scopes and timeline beside primary documents / relevant FHD game excerpts','nintendoExample':'Not adopted: this is a publisher finance investigation, not a game-design comparison; adding an unrelated Nintendo game would imply unsupported contractual evidence.','music':'Reuse licensed Nimbus bed for industry commentary','numericExample':'User explicitly requested sales-to-take-home explanation, so a labeled worked settlement is necessary rather than arbitrary math exercise.'}})
save('production/review-ledger.json',{'schemaVersion':1,'project':P.name,'humanReview':'pending','checks':[]})
m=json.loads((R/'projects/ai-clones-real-risk/project.json').read_text('utf-8'))
for k in ['finalRender']:m.pop(k,None)
m['slug']=P.name;m['status']='preproduction';m['titles']={'ko':'100억 받은 퍼블리셔가 당신의 게임을 찾는 이유 | 인디게임 계약의 함정','en':'Why Publishers Want Your Indie Game: Revenue, Recoupment and Contract Traps'}
m['publishReady']=False;m['editing']['actualMovingSeconds']=0;m['editing']['actualMovingShare']=0
m['tts']['status']='not-started';m['tts']['outputDir']=f'projects/{P.name}/production/local/narration';m['tts']['filenameStem']=P.name
for k,v in m['paths'].items():m['paths'][k]=v.replace('ai-clones-real-risk',P.name)
m['publishing']={'finalUserReviewRequired':True,'youtubeAuthorized':False,'driveUploadRequired':False,'publicationAuthorized':False}
m['membershipOutro']['appliedToFinal']=False;m['delivery']['directory']=f'output/{P.name}';m['delivery']['localStorageRoot']=f'projects/{P.name}/production/local/delivery'
save('project.json',m)
save('production/worklist-scope.json',{'project':P.name,'userRequest':request,'status':'preproduction','videoProductionAuthorized':True,'youtubeAuthorized':False,'automaticNextVideo':False,'checkpoint':f'projects/{P.name}/production/checkpoint.json'})
save('production/worklist-row.json',{'id':'S-INDIE-PUBLISHING','slug':P.name,'title':m['titles']['ko'],'series':'게임 업계 이야기, 프로그래밍 이야기','productionStatus':'자료 조사·대본 구성 중','executionStatus':'preproduction','reviewStatus':'미완료','humanApproval':False,'platformStatus':'미업로드','evidence':[f'projects/{P.name}/planning/production-plan.json']})
# Minimal new scoped authorization; no historical selection/batch fields changed.
cpath=R/'shared/publishing/video-production-control.json';text=cpath.read_text('utf-8');key='indiePublishingTrap20261203'
assert key not in json.loads(text)
at=text.index('{')+1;obj=json.loads((P/'production/worklist-scope.json').read_text('utf-8'))
cpath.write_text(text[:at]+'\n  '+json.dumps(key)+': '+json.dumps(obj,ensure_ascii=False,indent=2).replace('\n','\n  ')+','+text[at:],encoding='utf-8')
print('Created',P)
