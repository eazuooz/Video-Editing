from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));import edit as e
H=e.H;Q=e.L/'qa';PUB=e.P/'publishing';PUB.mkdir(exist_ok=True)
t=e.read(e.E/'timing.json');delivery=e.read(H/'delivery-output.json');browser=e.read(Q/'browser-review.json');encoded=e.read(e.E/'encoded-verification.json');proof=e.read(Q/'review-evidence.json');assert browser['wiki']['articleVerified']
wiki='https://www.yamyamcoding.com/4320b1ff-a61e-812a-a7c5-ee8b4e07b79b'
receipt={'pageId':'4320b1ff-a61e-812a-a7c5-ee8b4e07b79b','parentPageId':'2410b1ff-a61e-8020-8385-c3821e3c03df','parentNavigationReadback':True,'homepage':wiki,'homepageStatus':200,'articleReadback':True,'imageCount':3,'images':[],'videoPublic':False}
for sid,offset,uid in [('03',24,'4320b1ff-a61e-8148-9879-00b255af2d98'),('07',5,'4320b1ff-a61e-81e4-a8cd-00b2b1c8a849'),('08',10,'4320b1ff-a61e-811a-88d8-00b2bf47bb28')]:
 s=next(s for s in t['scenes']if s['id']==sid);p=Q/f'final-{sid}-{offset}.png';receipt['images'].append({'source':p.relative_to(e.R).as_posix(),'time':s['start']+offset,'sha256':e.sha(p),'fileUploadId':uid,'masterSha256':encoded['captioned']['sha256'],'use':'Brief actual-demo frames for technical explanation and critique; no character-asset redistribution.'})
e.save(H/'wiki-receipt.json',receipt)
def stamp(x):x=int(x);return f'{x//60:02}:{x%60:02}'
chapters='00:00 얌얌코딩\n'+'\n'.join(f"{stamp(s['start'])} {s['title']}"for s in t['scenes'])
sources='''Google Nano Banana 3
https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
Google Flow
https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/
pengx17 — Live2D Forge
https://x.com/pengx17/status/2130716495596626313
https://github.com/pengx17/live2d-forge
https://live2d-workflow.pages.dev/stage/
https://live2d-workflow.pages.dev/
zennie17x / misakagogogo — LangCore Studio
https://x.com/zennie17x/status/2130668115017293972
https://x.com/misakagogogo/status/2130546112713179347
https://langcore-live2d-studio.togetherconsider.workers.dev/
AiDeNier
https://x.com/de_nier_ai/status/2130450398960091426
kumi0708 — Live2D-like
https://x.com/kumi0708/status/2130554834600505825
https://github.com/kumi0708/Live2D-like
https://kumi0708.github.io/Live2D-like/
tagamy
https://x.com/tagamycom/status/2130659149507883039
https://tagamy.com/
Music: Nimbus — Eveningland / YouTube Audio Library
https://www.youtube.com/watch?v=ZOc84gXN-lg
Voice: Qwen3-TTS 1.7B, authorized creator voice reference.
Production: native 1920×1080/60 browser capture, FFmpeg, authored Korean diagrams.
Demo character art belongs to its respective creators/rightsholders. The Forge demo credits art inspired by Beryl from Reverse: 1999 (Bluepoch). These are brief screen quotations for commentary; character/model assets are not redistributed.'''
footer=(e.R/'shared/publishing/youtube-channel-description.ko.txt').read_text('utf8').split('📚 수업 노트')[0].strip()
ko=f'''그림 한 장이 마우스를 따라 움직이고, 버튼으로 표정까지 바뀝니다. Nano Banana 3를 활용한 AI 아바타 실험과 공개 웹 시연을 직접 실행해 봤습니다.

이미지 분리, 리깅, 메시와 물리 반응의 역할을 나눠 보고 실제 웹사이트의 안내 캐릭터까지 살펴봅니다. 모든 시연 영상은 1080p로 직접 녹화했습니다.

자세한 글과 도구 링크: {wiki}

{chapters}

#NanoBanana3 #AI아바타 #Live2D #AI게임개발

{footer}

출처·자료 및 제작 도구
{sources}'''
en=f'''A single illustration follows the mouse and changes expression. We directly tested public web-avatar demos using assets prepared with Nano Banana 3.

See how image separation, rigging, mesh deformation and physics work together, including a real website guide. Demo footage was captured directly at native 1080p.

Companion article and tools: {wiki}

Yamyam Coding — game programming, Unity, Unreal and computer graphics.
Coaching: https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328
Community: https://discord.gg/wZuqe7fqkR
Membership: https://www.youtube.com/channel/UCOgtkPoyC0VXhCs7Xk3jvjQ/join

Sources, assets and production tools
{sources}'''
assert len(ko)<5000 and len(en)<5000
(PUB/'description.ko.txt').write_text(ko+'\n','utf8');(PUB/'description.en.txt').write_text(en+'\n','utf8')
e.save(PUB/'metadata-plan.json',{'selectedTitle':e.read(e.P/'project.json')['title'],'candidates':[{'title':'그림 한 장이 버튜버가 된다? | Nano Banana 3·AI 아바타 직접 실행','basis':'실제 공개 뷰어의 고개·표정·입 모양 조작 및 활용 범위'}, {'title':'그림 한 장이 움직인다… AI 아바타 직접 돌려봤습니다 | Nano Banana 3','basis':'4개 공개 웹 시연 직접 실행·녹화'}, {'title':'AI가 그림을 나누고, 코드가 움직인다 | Nano Banana 3 아바타 실험','basis':'부품 분리→리깅→실행의 역할 설명'}],'descriptionSourcesLast':True,'uploadAuthorized':False,'thumbnail':'Prepare the selected-title thumbnail only when upload is requested; no fabricated one-click/time-saving claims.'})
review={'revision':'report-v1','durationSeconds':t['seconds'],'format':'1920×1080 60fps','masterSha256':encoded['captioned']['sha256'],'narrationAsr':'10 full scenes read; preserved names/numeric mappings; no omitted passage found','finalMixAsr':'Full encoded 4m35 audio read-back inspected; unchanged AAC stream retained after two visual fixes','visualReview':'89 complete cue/scene samples inspected; two mismatched character shots replaced and affected frames rechecked','audio':e.read(e.E/'audio-review.json'),'localLevels':'24 paragraph source/stem/encoded intervals measured; no unexplained drop above3dB','subtitleCount':79,'bilingualTextRetained':True,'fullDecodeBothMasters':True,'ptsContinuous60fps':True,'browserPlayback':browser['playback'],'mobileLayout':browser['mobile'],'humanFinalReview':False,'humanListening':False,'listeningReviewNotes':['12.36s 인사·브랜드명, 51s대 Forge 이름, 170s대 Nano Banana 발음을 최종 청취 때 확인. ASR 표기는 얄명/포즈/나눠바나나 등으로 흔들려 실제 발음 승인과 구분.'],'wiki':receipt['homepage'],'youtubeUploaded':False}
e.save(H/'review-ledger.json',review)
proof.update(frameReviewComplete=True,reviewedCueSamples=89,changedRangeFramesReviewed=True,humanListening=False);e.save(Q/'review-evidence.json',proof)
checkpoint=e.read(H/'checkpoint.json');checkpoint.update(stage='local-final-review-ready',status='awaiting-user-review',fullVideoReady=True,reviewUrl='http://127.0.0.1:9349/',deliveryDirectory=delivery['directory'],masterSha256=encoded['captioned']['sha256'],wiki=wiki,humanReview=False);e.save(H/'checkpoint.json',checkpoint)
manifest=e.read(e.P/'project.json');manifest['status']='local-final-review-ready';e.save(e.P/'project.json',manifest)
row=e.read(H/'worklist-row.json');row.update(productionStatus='4분35초 1080p60 검수본·클린본·한영 자막·위키 완성',reviewStatus='기술/화면 검수 완료; 사용자 최종 청취·검수 대기',reviewUrl='http://127.0.0.1:9349/',wikiUrl=wiki);e.save(H/'worklist-row.json',row)
print('Delivery, article, descriptions and review records prepared')
