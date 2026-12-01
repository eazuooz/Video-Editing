"""Persist this video's verified publication state and explicit user approval."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json
P=Path(__file__).resolve().parent.parent
now=datetime.now(ZoneInfo('Asia/Seoul')).isoformat()
def read(path):return json.loads((P/path).read_text(encoding='utf-8'))
def write(path,x):(P/path).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
request='좋아 이거 내일 아침시간으로 자극적이게 클릭할수 있도록 제목 잘 정해서 올려주고 게임업계 이야기,프로그래밍 이야기 이쪽에 올려줘 재생목록은 나머지 영상 예약걸려있는거 전부 하루씩 뒤로 밀어줘~'
v=read('publishing/youtube-upload.json')
v.update(status='scheduled-verified',verifiedAtKst=now,pending=[])
v['playlist'].update(id='PLRjuWm96f0KY',url='https://www.youtube.com/playlist?list=PLRjuWm96f0KY',status='selected-saved-and-Studio-playlist-page-verified')
v['englishMetadata'].update(language='en-US',status='published-and-reopened-verified')
v['subtitles'][1].update(language='en-US',status='published-manual-file')
v['cards']['status']='saved-reopened-verified'
v['endScreen'].update(status='saved-reopened-verified',layout='playlist lower-left, subscribe lower-center, coaching upper-center; member names and heading clear; no spacing warning')
v['playback']={'status':'played-in-YouTube','quality':'1080p60','manualCaptionTracks':['한국어','영어(미국)'],'note':'Both manual tracks registered; original Korean playback and 1080p60 selected. Automatic dubbing remains draft and is not represented as reviewed.'}
v['comments']={'status':'pending-video-publication','posted':False}
v['cleanup']={'status':'not-eligible-until-publication','deleted':False}
write('publishing/youtube-upload.json',v)
x=read('production/wiki.json');x.update(videoEmbed='native-and-homepage-verified',publicVideoLinkVerified=True,publicVideoIframeVerified=True,checkedAtKst=now);write('production/wiki.json',x)
x=read('project.json');x.update(status='youtube-scheduled',publishReady=True);x['titles'].update(ko=v['metadata']['title'],en=v['englishMetadata']['title']);x['publishing'].update(youtubeAuthorized=True,publicationAuthorized=True,videoId=v['videoId'],url=v['url'],scheduledFor='2026-12-02T08:00:00+09:00',receipt='publishing/youtube-upload.json');x['finalRender']['openItems']=[];write('project.json',x)
approval={'status':'approved-current-delivery-to-upload-and-schedule','evidence':request,'dateKst':'2026-12-01','masterSha256':v['file']['sha256'] if 'file' in v and 'sha256' in v['file'] else x['finalRender']['sha256'],'note':'User acceptance and publication authorization; no invented claim of separately observed full human listening.'}
x=read('production/checkpoint.json');x.update(stage='youtube-scheduled',scope='Approved exact master uploaded and scheduled for Dec 2 08:00 KST; requested playlist; all 69 previously scheduled long/short videos moved one calendar day with unchanged times. No new production or deletion.',humanReview=approval,publicationAuthorized=True,latestUserRequest=request,updatedAtKst=now,pending=[],videoId=v['videoId'],url=v['url'],scheduledFor='2026-12-02T08:00:00+09:00');x['completed']+=['same-approved-master-uploaded','KO-EN-manual-captions-and-metadata','thumbnail-coaching-card-and-three-end-elements','tomorrow-0800-schedule-reopened','all-69-existing-schedules-shifted-and-reopened','public-wiki-video-embed'];write('production/checkpoint.json',x)
x=read('production/worklist-scope.json');x.update(status='youtube-scheduled',userRequest=request,youtubeAuthorized=True,humanApproval=True,videoId=v['videoId'],url=v['url'],scheduledFor='2026-12-02T08:00:00+09:00',scheduleShiftReceipt='projects/ai-clones-real-risk/publishing/schedule-shift-20261201.json');write('production/worklist-scope.json',x)
x=read('production/worklist-row.json');x.update(title=v['metadata']['title'],reviewStatus='사용자 검수본 승인·동일 해시 업로드; 한영 자막·썸네일·카드·엔딩·예약 재열람 확인',humanApproval=True,platformStatus='예약됨 · 2026-12-02 08:00 KST',videoId=v['videoId'],url=v['url'],executionStatus='youtube-scheduled',notes='검수한 동일 파일로 업로드. 기존 예약69편(일반30·쇼츠39)을 각 기존 시간 그대로 하루씩 연기. 자동더빙은 초안 유지. 공개 전 작업 파일 삭제 없음.',updatedAt=now,scheduledAt='2026-12-02T08:00:00+09:00');x['evidence']+=['projects/ai-clones-real-risk/publishing/youtube-upload.json','projects/ai-clones-real-risk/publishing/schedule-shift-20261201.json'];write('production/worklist-row.json',x)
x=read('production/review-ledger.json');x.update(publicationApproval=approval,publicationReceipt='publishing/youtube-upload.json');write('production/review-ledger.json',x)
print('Final observed publication state recorded.')
