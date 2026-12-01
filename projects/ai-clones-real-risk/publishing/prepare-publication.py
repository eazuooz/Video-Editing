from pathlib import Path
import json,hashlib
ROOT=Path('D:/Github/VideoEditing'); P=ROOT/'projects/ai-clones-real-risk'; D=P/'publishing'
def save(name,data): (D/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
title='AI가 내 게임을 베끼면 끝일까? 진짜 위험은 따로 있다 | AI 게임 개발'
title_en='AI Cloned My Game—Is It Over? The Bigger Risk for Indie Developers'
body='''AI 게임 복제가 걱정돼 공개를 미루고 있다면, 먼저 확인해야 할 것이 있습니다. 기능 하나와 완성된 게임 경험의 차이부터, 발견될 기회·데모 파일 관리·Unity IL2CPP·Godot·Unreal의 배포 설정까지 실제 게임 화면과 도식으로 살펴봅니다.

📚 그림과 함께 다시 보기 · 얌얌위키
https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124

00:00 AI가 내 게임을 베끼면 끝일까?
00:34 화제가 된 사건과 내 게임의 위험
01:10 한 가지 기믹과 하나의 제품
01:48 숨기는 동안 사라지는 기회
02:27 Desktop Cat Cafe의 디테일
03:04 동물의 숲, 같은 낚시도 다른 경험
03:38 콘텐츠와 제작자를 기억하는 이유
04:13 피드백과 공개 시점
04:49 아이디어·표현·권리 구분
05:28 데모에는 필요한 파일만
06:07 Unity IL2CPP와 에셋 배포
06:42 Godot·Unreal 암호화 설정
07:20 번역과 현지화도 경쟁력
07:55 제작 기록과 증거 남기기
08:35 지키면서 완성하기
09:10 오늘의 핵심 정리

#AI게임개발 #인디게임 #게임개발'''
body_en='''Worried that AI will copy your game? We compare a single mechanic with a complete player experience, then examine discovery, feedback, demo packaging, Unity IL2CPP and Godot/Unreal distribution settings.

Illustrated notes (Korean)
https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124

00:00 What if AI copies my game?
00:34 Viral cases and your actual risk
01:10 One gimmick versus a finished product
01:48 The opportunities lost by hiding
02:27 Desktop Cat Cafe and connected details
03:04 Animal Crossing: a different fishing experience
03:38 Content and creator identity
04:13 Feedback and what to reveal
04:49 Ideas, expression and rights
05:28 Package only what the demo needs
06:07 Unity IL2CPP and assets
06:42 Godot and Unreal encryption
07:20 Localization as a competitive advantage
07:55 Keep production records and evidence
08:35 Protect your work and finish it
09:10 Key takeaways

#AIGameDev #IndieGames #GameDevelopment'''
credits='''게임 영상·이미지
Way Too Many Fish! — 공식 Steam 자료
https://store.steampowered.com/app/4564070/
Desktop Cat Cafe — 공식 Steam·개발자 자료
https://store.steampowered.com/app/2978180/Desktop_Cat_Cafe/
https://www.desktopcatcafe.com/
Animal Crossing: New Horizons — LongplayArchive 녹화 · 해설을 동반한 발췌·크롭·표식 추가
https://www.youtube.com/watch?v=kfiiYm3iuKY
Nintendo 콘텐츠 가이드
https://www.nintendo.co.jp/networkservice_guideline/en/index.html

참고·기술 자료
https://www.youtube.com/watch?v=m_n9q23pLOU
Steam 노출·데모
https://partner.steamgames.com/doc/marketing/visibility
https://partner.steamgames.com/doc/store/application/demos
미국 저작권청 / 대법원 2017다212095
https://www.copyright.gov/help/faq/faq-protect.html
https://www.copyright.gov/register/tx-games.html
https://law.go.kr/LSW/precInfoP.do?precSeq=208504
Unity IL2CPP
https://docs.unity.com/en-us/engine/6000.0/manual/programming-environment/scripting-backends/il2cpp
Godot 암호화 키
https://docs.godotengine.org/en/stable/engine_details/development/compiling/compiling_with_script_encryption_key.html
Unreal 패키징·암호화
https://dev.epicgames.com/documentation/en-us/unreal-engine/project-section-of-the-unreal-engine-project-settings

해설·도식·편집: 얌얌코딩 / Motion Canvas · FFmpeg
https://motioncanvas.io/
https://ffmpeg.org/
음성: 본인 음성 기반 Qwen3-TTS
https://github.com/QwenLM/Qwen3-TTS
음악: Nimbus — Eveningland · YouTube Audio Library
https://www.youtube.com/audiolibrary'''
credits_en=credits.replace('게임 영상·이미지','Gameplay and images').replace('공식 Steam 자료','Official Steam assets').replace('공식 Steam·개발자 자료','Official Steam/developer assets').replace('녹화 · 해설을 동반한 발췌·크롭·표식 추가','recording; excerpts, crops and commentary annotations').replace('콘텐츠 가이드','content guidelines').replace('참고·기술 자료','Reference and technical sources').replace('Steam 노출·데모','Steam visibility and demos').replace('미국 저작권청 / 대법원','US Copyright Office / Supreme Court of Korea').replace('Godot 암호화 키','Godot encryption key').replace('Unreal 패키징·암호화','Unreal packaging and encryption').replace('해설·도식·편집: 얌얌코딩','Commentary, diagrams and editing: YamYamCoding').replace('음성: 본인 음성 기반','Narration: creator voice with').replace('음악:','Music:')
footer=(ROOT/'shared/publishing/youtube-channel-description.ko.txt').read_text(encoding='utf-8').split('📚 수업 노트')[0].strip()
footer_en='''🎮 YamYamCoding · DirectX, Unity, Unreal Engine and computer graphics.

🚀 Premium 1:1 programming coaching
https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328

💬 Community
https://discord.gg/wZuqe7fqkR

YouTube channel membership
https://www.youtube.com/channel/UCOgtkPoyC0VXhCs7Xk3jvjQ/join'''
desc=body+'\n\n'+footer+'\n\n출처·자료 및 제작 도구\n'+credits
desc_en=body_en+'\n\n'+footer_en+'\n\nSources, assets and production tools\n'+credits_en
assert len(desc)<5000 and len(desc_en)<5000
video=P/'production/local/delivery/output/ai-clones-real-risk/ai-clones-real-risk.captioned.mp4'
hash_=hashlib.sha256(video.read_bytes()).hexdigest();assert hash_=='eeadd88e059b04fa507d1261ee0fde5c44fd0c6725eb5689b7b23ea6dd3b2554'
upload={'status':'authorized-prepared-not-yet-uploaded','authorization':{'date':'2026-12-01','user':'좋아 이거 내일 아침시간으로 ... 올려주고 ... 나머지 영상 예약걸려있는거 전부 하루씩 뒤로','reviewedExactMaster':True},'video':{'path':str(video.relative_to(ROOT)).replace('\\','/'),'sha256':hash_,'bytes':video.stat().st_size,'seconds':570.616667,'width':1920,'height':1080,'fps':60},'metadata':{'title':title,'description':desc,'privacyStatus':'private','madeForKids':False,'category':'Education','tags':['AI 게임 개발','인디게임','게임 복제','게임 개발','Unity','Godot','Unreal Engine','IL2CPP','얌얌코딩']},'englishMetadata':{'title':title_en,'description':desc_en},'schedule':{'active':False,'requestedAt':'2026-12-02T08:00:00+09:00','timezone':'Asia/Seoul'},'playlist':{'requestedName':'게임 업계 이야기, 프로그래밍 이야기','status':'pending-actual-UI-selection'},'thumbnail':{'path':'projects/ai-clones-real-risk/publishing/thumbnail-v1.png','tool':'built-in imagegen','visuallyReviewed':True},'subtitles':[],'sourceCredits':{'ko':credits,'en':credits_en},'descriptionBody':{'ko':body,'en':body_en}}
for lang in ['ko','en']:
 p=video.parent/f'ai-clones-real-risk.{lang}.srt';upload['subtitles'].append({'language':lang,'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':'pending'})
save('youtube-upload.json',upload)
(D/'upload-description.ko.txt').write_text(desc+'\n',encoding='utf-8');(D/'upload-description.en.txt').write_text(desc_en+'\n',encoding='utf-8')
save('title-thumbnail-plan.json',{'selected':title,'alternatives':['AI 복제보다 무서운 것, 내 게임을 아무도 모른다면? | 인디게임 개발','AI가 게임을 베끼는 시대, 개발자가 진짜 지켜야 할 것'],'promiseEvidence':['00:34 위험 인식','01:48 발견 기회','05:28 배포 파일 관리'],'thumbnailText':'복제보다 무서운 것','promptSummary':'White/yellow channel style; black/red headline; acting calico developer presents miniature game to empty chairs, duplicates behind; exact 얌얌코딩 branding','tool':'built-in imagegen','sourceFile':'C:/Users/1/.codex/generated_images/01a1382b-9f87-7b82-942b-ba38e671a085/exec-af3b8007-6cc2-4ffb-9bfe-5ac4ec81a70f.png','visualQA':'Read exact Korean headline and brand; cat holds game; empty audience visible; no player inset; 1502817 bytes'})
print(json.dumps({'descriptionChars':len(desc),'descriptionEnChars':len(desc_en),'title':title,'hashVerified':hash_},ensure_ascii=False))
