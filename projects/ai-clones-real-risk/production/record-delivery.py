"""Record this local delivery, keeping platform/human approval separate."""
from pathlib import Path
import datetime,json
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';L=P/'production/local';Q=L/'qa'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
delivery=read(P/'production/delivery-output.json');qa=read(Q/'technical-report.json');visual=read(Q/'visual-frame-index.json');text=read(Q/'text-review.json')
assert text['sourceFullTextReviewed'] and text['finalFullTextReviewed'] and visual['actuallyViewed']
master=next(x for x in delivery['files'] if x['name'].endswith('.captioned.mp4'));assert master['sha256']==qa['inputs']['captioned']
timeline=read(L/'edit/final-timeline.json');m=read(P/'project.json');wiki=read(P/'production/wiki.json')
relative=delivery['directory']+'/index.html';url='http://127.0.0.1:9327/@fs/'+R.as_posix()+'/'+relative
m['status']='local-final-review-ready';m['editing']['actualMovingSeconds']=timeline['actualMovingSeconds'];m['editing']['actualMovingShare']=timeline['actualMovingSeconds']/timeline['duration'];m['finalRender']['sha256']=master['sha256'];m['finalRender']['reviewUrl']=url;save(P/'project.json',m)
m['paths']['audioMix']=(L/'edit/final-mix.m4a').relative_to(R).as_posix();m['paths']['editorAudioMix']=(L/'edit/final-mix.wav').relative_to(R).as_posix();m['tts']['status']='complete-current-local-review';save(P/'project.json',m)
ledger=read(P/'production/review-ledger.json');ledger.update(updatedAtKst=now,fullVideoAvailable=True,humanReview='pending-current-final-file',masterSha256=master['sha256'])
replaced={'tts-source-and-final-mix','whole-source-asr-final-asr-and-level-continuity','final-video-captions-full-decode-and-mobile'}
ledger['checks']=[x for x in ledger['checks'] if x['name'] not in replaced]+[
 {'name':'current-source-and-final-full-text','status':'assistant-reviewed','evidence':'production/local/qa/text-review.json','humanListening':False},
 {'name':'1080p60-four-outputs','status':'passed','evidence':'production/delivery-output.json','duration':timeline['duration']},
 {'name':'decode-PTS-captions-audio-integrity','status':'passed','evidence':'production/local/qa/technical-report.json'},
 {'name':'caption-cut-and-reveal-frames','status':'assistant-viewed','evidence':'production/local/qa/visual-frame-index.json'},
 {'name':'narration-level-continuity','status':read(Q/'level-continuity.json')['status'],'evidence':'production/local/qa/level-continuity.json','note':'Source-to-stem gain is constant. Listening is not inferred from measurements/ASR.'},
 {'name':'approved-BGM-and-original-ending','status':'included','evidence':'production/local/qa/audio-report.json','outroSeconds':10},
 {'name':'companion-wiki','status':wiki['status'],'evidence':'production/wiki.json'},
 {'name':'final-human-listening-and-game-audio-sync','status':'pending','note':'Review current complete file. No claim of full human listening or publication approval.'}
];save(P/'production/review-ledger.json',ledger)
cp=read(P/'production/checkpoint.json');cp.update(stage='local-final-review-ready',updatedAtKst=now,localReview=relative,localReviewKind='complete-captioned-video-and-four-outputs',masterSha256=master['sha256'],durationSeconds=timeline['duration'],humanReview='pending-current-final-file',publicationAuthorized=False)
cp['completed']+=['line-level-Qwen3-narration','whole-source-and-final-mix-ASR-text-review','speech-timed-Motion-Canvas-scenes','approved-music-game-audio-and-original-ending','FHD60-clean-captioned-and-KOEN-delivery','decode-PTS-and-caption-frame-checks','public-wiki-parent-link']
cp['completed']=list(dict.fromkeys(cp['completed']));cp['pending']=['final-user-viewing-and-listening','future-upload-only-after-same-file-review-and-user-request'];cp['gpuQuestion']['ttsGenerated']=True;save(P/'production/checkpoint.json',cp)
cp['voiceProgress']={'completedParagraphs':31,'totalParagraphs':31,'status':'finished'};save(P/'production/checkpoint.json',cp)
scope=read(P/'production/worklist-scope.json');scope.update(status='local-final-review-ready',reviewPage=relative,reviewKind='complete-video-and-captions',humanApproval=False);save(P/'production/worklist-scope.json',scope)
row=read(P/'production/worklist-row.json');row.update(productionComplete=True,productionStatus='1080p60 검수본·한영 자막·위키 완성',reviewStatus='화면·대본 대조·재생 검사 완료; 최종 사용자 시청·청취 대기',executionStatus='local-final-review-ready',localMasterAvailable=True,humanApproval=False,latestRulesPassed=None,notes='승인한 대본·장면 구성으로 제작한 최종 검수본. YouTube 업로드 미요청·미실행. 실제 시청/청취 승인은 별도.',updatedAt=now,reviewUrl=url,masterSha256=master['sha256']);save(P/'production/worklist-row.json',row)
print(json.dumps({'url':url,'seconds':timeline['duration'],'sha256':master['sha256']},ensure_ascii=False))
