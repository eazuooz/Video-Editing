"""Record observed preproduction results without claiming final-video approval."""
from pathlib import Path
import datetime, hashlib, json
R=Path(__file__).resolve().parents[3]; P=R/'projects/ai-clones-real-risk'; L=P/'production/local'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
script=read(P/'script/narration.ko.json'); en=read(P/'script/narration.en.json')
assert [s['id'] for s in script['scenes']]==[s['id'] for s in en['scenes']]
assert all(len(a['lines'])==len(b['lines']) for a,b in zip(script['scenes'],en['scenes']))
body='\n'.join(line for s in script['scenes'] for line in s['lines'])
assert all(x not in body for x in ['원영상','원본 영상','사쿠라이'])
media=read(P/'sources/media.json')
for m in media:
    assert (R/m['file']).exists()
    if m.get('sha256'):assert sha(R/m['file'])==m['sha256']
    if m['key']=='acnh':
        m['audio']='separate-original-source-audio-available-sync-and-listening-pending'
        m['audioAudit']='production/batches/animation-18-20261031/contrast-v5/footage/acnh-catch-expression-audio.json'
save(P/'sources/media.json',media)
posters=[{'scene':s['id'],'path':str((L/f"graphics/ai-clones-poster-v2-{s['id']}.jpg").relative_to(R)).replace('\\','/'),'sha256':sha(L/f"graphics/ai-clones-poster-v2-{s['id']}.jpg")} for s in script['scenes']]
checks=[
 {'name':'provided-transcript-and-source-logic','status':'reviewed','evidence':'planning/production-plan.json','note':'Full supplied transcript read. Source mapping, omitted sponsor/biography, unsupported claims and primary-source corrections recorded.'},
 {'name':'ko-en-structure','status':'passed','scenes':len(script['scenes']),'paragraphs':sum(len(s['lines']) for s in script['scenes']),'koSha256':sha(P/'script/narration.ko.json'),'enSha256':sha(P/'script/narration.en.json')},
 {'name':'reference-creator-free-canonical-script','status':'passed','note':'Display terminology is separate from speech aliases. No source-creator framing or borrowed first-person biography.'},
 {'name':'independent-gameplay-source-frames','status':'sampled-visual-review','evidence':['sources/media.json','sources/analysis-frames.json'],'note':'Native FHD frame sequences inspected; trailer audio omitted, ACNH source audio still needs sync/listening review. Not a whole-playback pass.'},
 {'name':'all-sixteen-explanation-layouts','status':'sampled-visual-review','posters':posters,'note':'Actual encoded late-stage frames reviewed for wording, legibility and placement. Revised native-frame game slides and hypothetical localization label checked. Actual speech/caption timing and moving transitions still pending.'},
 {'name':'local-storyboard-page','status':'browser-verified','evidence':'production/storyboard-review.html','note':'Browser shows all16 scenes, text and pictures, clearly marked as a storyboard rather than final video.'},
 {'name':'tts-source-and-final-mix','status':'not-started','note':'Pending answer to GPU question while game processes are present. No CPU fallback, no foreign process changed.'},
 {'name':'whole-source-asr-final-asr-and-level-continuity','status':'pending'},
 {'name':'final-video-captions-full-decode-and-mobile','status':'pending'}
]
save(P/'production/review-ledger.json',{'schemaVersion':1,'project':P.name,'updatedAtKst':now,'humanReview':'pending','fullVideoAvailable':False,'checks':checks})
images=[]
for name,block,file_id in [('demo-files','4290b1ff-a61e-819d-81c9-c6d00beb4edb','419e7699-d2d7-4e42-8132-1cdb25243717'),('il2cpp-flow','4290b1ff-a61e-8177-befb-f99f7a74e8dd','8b21829d-ad4e-46cb-9dda-cc3d9b7e2461'),('rights-map','4290b1ff-a61e-810b-a05c-daba13a521eb','6289c5b9-691e-461b-876b-c3c34c59b065')]:
    r=read(L/f'wiki/{name}-receipt.json')
    images.append({'name':name,'source':r['source'],'sha256':r['sha256'],'fileUploadId':r['file_upload_id'],'blockId':block,'fileId':file_id,'origin':'own Motion Canvas explanation layout; final movie not rendered','publicDecodedDimensions':[1920,1080]})
save(P/'production/wiki.json',{'pageId':'4290b1ff-a61e-8142-b737-c3e4848f4124','parentId':'2410b1ff-a61e-8020-8385-c3821e3c03df','editUrl':'https://www.notion.so/4290b1ffa61e8142b737c3e4848f4124','publicUrl':'https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124','status':'article-body-and-images-verified-public; parent-public-cache-pending','nativeBodyAndParentVerified':True,'publicBodyVerified':True,'publicImagesDecoded':3,'publicImageScreenshotInspected':'demo-files','nativeParentChildLinkVerified':True,'publicParentChildLinkVerified':False,'publicParentNote':'Native parent contains child page; public parent currently serves earlier cached list. Do not duplicate the page or insert redundant links.','videoEmbed':'pending-local-video-and-future-publication','images':images,'checkedAtKst':now})
c=read(P/'production/checkpoint.json')
c.update(stage='script-storyboard-wiki-prepared-awaiting-gpu-reply',updatedAtKst=now,completed=['full-source-reading-and-primary-fact-check','ko-en-script-and-pronunciation-aliases','three-games-native-fhd-source-acquisition','sixteen-explanation-scenes-and-layout-review','local-script-storyboard-review-page','companion-wiki-body-and-three-native-images'],pending=['GPU-TTS-resource-reply','TTS-and-full-source-ASR','speech-synchronized-final-render','caption-timing-and-KOEN-pair','mix-BGM-game-audio-and-level-continuity','full-final-mix-ASR-and-encoded-QA','four-output-delivery-and-final-user-review','public-wiki-parent-cache'],gpuQuestion={'status':'awaiting-user-reply','reason':'Existing no-GPU-TTS-during-game/sharing preference; LunaFortress processes remain present','questionAlreadySent':True,'responseReceived':False,'ttsGenerated':False},localReview='projects/ai-clones-real-risk/production/storyboard-review.html',localReviewKind='script-and-storyboard-only',wiki='projects/ai-clones-real-risk/production/wiki.json')
c['storageBudget']['observedFreeGB']={'C':30.91,'D':1.76}
save(P/'production/checkpoint.json',c)
m=read(P/'project.json');m['status']='storyboard-prepared-awaiting-gpu-reply';save(P/'project.json',m)
scope={'project':P.name,'userRequest':c['userRequest'],'status':c['stage'],'checkpoint':'projects/ai-clones-real-risk/production/checkpoint.json','reviewPage':c['localReview'],'reviewKind':c['localReviewKind'],'videoProductionAuthorized':True,'youtubeAuthorized':False,'automaticNextVideo':False,'humanApproval':False}
save(P/'production/worklist-scope.json',scope)
row={'id':'S-AI-CLONES','slug':P.name,'series':'S','seriesOrder':20,'title':m['titles']['ko'],'productionComplete':False,'productionStatus':'대본·16개 설명 화면·게임 자료 준비, GPU 음성 대기','reviewStatus':'대본·장면 구성 자체 점검; 최종 영상·사용자 검수 미완료','humanApproval':False,'platformStatus':'미업로드','videoId':None,'url':None,'latestRulesPassed':None,'executionStatus':c['stage'],'localMasterAvailable':False,'evidence':['projects/ai-clones-real-risk/project.json','projects/ai-clones-real-risk/production/review-ledger.json','projects/ai-clones-real-risk/production/wiki.json'],'notes':'게임·화면 공유 중 GPU TTS 대기 조건 확인 질문에 아직 답변 없음. 검수 페이지는 완성 영상이 아닌 대본·장면 구성.','updatedAt':now}
save(P/'production/worklist-row.json',row)
print(json.dumps({'scenes':len(script['scenes']),'posters':len(posters),'stage':c['stage']},ensure_ascii=False))
