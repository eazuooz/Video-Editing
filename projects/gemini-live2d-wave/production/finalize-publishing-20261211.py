"""Persist the observed Studio results; does not call or mutate YouTube."""
from pathlib import Path
import json, hashlib

ROOT=Path(__file__).resolve().parents[3]
P=ROOT/'projects/gemini-live2d-wave'
def read(name): return json.loads((P/name).read_text('utf8'))
def save(name,data): (P/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
video='UjPZG_Pj8pY'
url='https://youtu.be/'+video
scheduled='2026-12-12T08:00:00+09:00'
thumbnail='projects/gemini-live2d-wave/publishing/thumbnail-v1.png'
manifest={'path':thumbnail,'purpose':'delivery-thumbnail','reason':'Reviewed final Korean headline, original avatar and channel-cat thumbnail; uploaded to the exact user-authorized Gemini video.','sha256':hashlib.sha256((ROOT/thumbnail).read_bytes()).hexdigest(),'reviewedAt':'2026-12-11','project':'gemini-live2d-wave'}
save('publishing/thumbnail-manifest.json',manifest)
ignore=ROOT/'.gitignore';raw=ignore.read_bytes();line=('!/'+thumbnail).encode()
if line not in raw.splitlines(): ignore.write_bytes(raw.rstrip(b'\r\n')+b'\n'+line+b'\n')
receipt={
 'dateKst':'2026-12-11','youtubeId':video,'youtubeUrl':url,'studioUrl':'https://studio.youtube.com/video/'+video+'/edit',
 'selectedTitle':read('publishing/metadata-plan.json')['selectedTitle'],
 'scheduledKst':scheduled,'visibility':'scheduled; private until release','masterSha256':read('production/checkpoint.json')['masterSha256'],
 'authorization':'Explicit current user upload and schedule request; no inferred human full-listening approval',
 'thumbnail':manifest,'playlist':'게임 업계 이야기, 프로그래밍 이야기',
 'captions':{'ko':'manual SRT published, 79 cues','en':'manual SRT published; English row: 1개 게시됨'},
 'englishMetadata':'English title and description published',
 'descriptionSourcesLast':True,'wiki':'https://www.yamyamcoding.com/4320b1ff-a61e-812a-a7c5-ee8b4e07b79b',
 'wikiUpdatedWithVideoAndSchedule':True,
 'card':{'timeUi':'0:00:00','title':'프로그래밍 과외','teaser':'프로그래밍 과외','cta':'프로그래밍 과외','url':'https://www.yamyamcoding.com/1430b1ff-a61e-8040-a542-d672d5d25328','brandImage':'shared/assets/branding/yamyamcoding-cats-original.png','reopenedVerified':True},
 'endScreen':{'startUi':'4:25:26','endUi':'4:35:26','elements':['self subscribe','게임 업계 이야기, 프로그래밍 이야기 playlist','프로그래밍 과외 external link'],'reopenedVerified':True,'membershipNamesUnobscured':True},
 'studioChecks':{'sd':'complete','hd':'complete','watchPlayerQuality':'자동 (1080p60 HD)','monetization':'사용','selfAssessment':'해당 사항 없음; submitted','copyright':'동영상에서 소유권 주장이 발견되지 않았습니다; 수익에 영향을 미치지 않음','detailsAlert':'—','autoDubbing':'English US / Indonesian / Japanese still processing; not quality-approved'},
 'humanFullListeningObserved':False,'scheduledTimeReopenedVerified':True,'shortsModified':False,
 'scheduleJournal':'projects/gemini-live2d-wave/publishing/schedule-shift-20261211.json'
}
save('publishing/youtube-upload-20261211.json',receipt)
journal=read('publishing/schedule-shift-20261211.json')
journal['newVideo']['checks']='SD/HD complete; 1080p60 playback observed; no copyright claim; monetization on'
for row in journal['existing']:
 if row['id']=='2fFhlO8MJLw':
  row.update(saved=True,beforeTime='19:00',verifiedAfterTime='08:00',verification='Studio visibility editor reopened after save')
journal['todayCollision']='Resolved by following the explicit original instruction to delay ALL existing scheduled longforms by one day. Gemini and the former Dec11 episode both release Dec12 08:00. No response or approval was inferred from elapsed time.'
journal['oldLongformsShifted']=22
journal['allModifiedTimesKst']='08:00'
journal['shortsModified']=False
journal['shortsReadOnlyCheck']='Content landing page still shows Jan10, Jan9 etc Shorts at 07:00; no Shorts edit actions performed.'
save('publishing/schedule-shift-20261211.json',journal)
auth=read('publishing/upload-authorization-20261211.json');auth['studioState']='scheduled; Dec12 08:00 KST; captions/metadata/thumbnail/card/end-screen saved';save('publishing/upload-authorization-20261211.json',auth)
cp=read('production/checkpoint.json');cp.update(status='youtube-scheduled',stage='youtube-scheduled-verified',youtubeUrl=url,scheduledKst=scheduled,publishingReceipt='projects/gemini-live2d-wave/publishing/youtube-upload-20261211.json');save('production/checkpoint.json',cp)
row=read('production/worklist-row.json');row.update(platformStatus='YouTube 업로드·2026-12-12 08:00 KST 예약 완료; 한영 자막·썸네일·카드·엔딩 확인',youtubeUrl=url,scheduledKst=scheduled);row['evidence'].append('projects/gemini-live2d-wave/publishing/youtube-upload-20261211.json') if 'projects/gemini-live2d-wave/publishing/youtube-upload-20261211.json' not in row['evidence'] else None;save('production/worklist-row.json',row)
scope=read('production/worklist-scope.json');scope.update(youtubeUrl=url,scheduledKst=scheduled,platformStatus='scheduled');save('production/worklist-scope.json',scope)
proj=read('project.json');proj.update(status='youtube-scheduled',youtube={'id':video,'url':url,'scheduledKst':scheduled});save('project.json',proj)
titles={
 'oMdJs2fFnWc':'이어 붙인 길이 왜 꺾여 보일까? | 스플라인과 연속성',
 'quCPht9lvE8':'손잡이를 움직이면 곡선은 어떻게 바뀔까? | 베지에 곡선과 분할',
 'S8H4GHSLMsw':'열차가 휘어진 선로를 따라가게 하려면? | 매개 곡선과 에르미트',
 '7sCfXJiLPRg':'같은 힘인데 왜 어떤 물체는 더 잘 돌까? | 강체와 관성',
 'WSliRWlkKEY':'충돌한 물체는 왜 다른 방향으로 튕길까? | 운동량과 충격량',
 'wsUtovhaado':'게임 카메라는 어떻게 부드럽게 따라올까? | 용수철과 감쇠',
 'f7un7rBl24E':'바퀴는 왜 미끄러지지 않고 차를 밀어줄까? | 힘과 마찰',
 'XNKEAUHyGjk':'커브를 돌면 왜 가속도가 생길까? | 원운동과 각속도',
 'G3aQDpwqMro':'속도가 계속 바뀌면 위치는 어떻게 구할까? | 가속도와 적분',
 '9tPjrIf4b7g':'지금 이 순간의 속도는 어떻게 구할까? | 게임수학: 속도와 미분',
 '_NvlqXhk0d8':'게임의 3D 장면은 어떻게 한 프레임이 될까? | 렌더링 파이프라인',
 'ZTw3CrsxpAE':'캐릭터의 팔은 어떻게 자연스럽게 구부러질까? | 스키닝·노멀 매핑',
 '4bh4TqO-6z8':'같은 구인데 왜 다르게 빛날까? | 게임수학: 빛과 셰이딩',
 '9OMsNJmNJOc':'두 축 회전 | 회전 동작을 덜 기계적으로 보이게 하는 방법',
 'j8tuJjwRAoo':'스켈레톤의 표현 한계 | 캐릭터의 뼈대만으로는 만들 수 없는 움직임',
 'zfu7yweY-qM':'공격 판정과 동작 설계 | 공격 동작과 판정은 왜 함께 설계해야 할까?',
 'lzQCbYsNqvw':'손가락 표현 | 게임 속 손가락 하나에 계산이 많이 필요한 이유',
 '2pfBCxuD5_s':'애니메이션 블렌딩 | 서로 다른 두 동작을 자연스럽게 잇는 방법',
 'Gyrfli2MfIc':'좌우 반전 애니메이션 | 방향이 바뀌어도 캐릭터의 포즈가 잘 보이는 비밀',
 'LDPoV-_lvtM':'표정 애니메이션 | 게임 캐릭터는 어떻게 표정을 바꿀까?',
 'jcvtCWLloB0':'보간의 함정 | 자세도 타이밍도 맞는데, 동작이 느려 보이는 이유',
 '2fFhlO8MJLw':'피격 애니메이션 | 캐릭터는 맞았다는 사실을 어떻게 보여줄까?'
}
for r in journal['existing']:r['title']=titles[r['id']]
save('publishing/schedule-shift-20261211.json',journal)
rows=[(scheduled[:10],video,receipt['selectedTitle'],'새 업로드')]+[(r['requestedAfterDate'],r['id'],r['title'],'기존 '+r['beforeDate']+' 19:00 → 하루 연기') for r in journal['existing']]
md='# 일반 영상 예약 현황 — 2026-12-11 확인\n\n모든 시간은 한국시간 오전 8시입니다. 기존 일반 영상 22편은 하루씩 연기했습니다. Shorts는 변경하지 않았습니다.\n\n12월 12일에는 새 Gemini 영상과 하루 미룬 피격 애니메이션이 같은 시각에 공개됩니다.\n\n| 공개일 | 시간 | 영상 | 변경 |\n|---|---|---|---|\n'
for date,vid,title,change in sorted(rows):
 md+=f'| {date} | 08:00 | [{title.replace(chr(124),chr(92)+chr(124))}](https://youtu.be/{vid}) | {change} |\n'
(P/'publishing/schedule-20261211.md').write_text(md,'utf8')
assert len(journal['existing'])==22 and all(r['saved'] and r['verifiedAfterTime']=='08:00' for r in journal['existing'])
print(json.dumps({'uploaded':video,'scheduled':scheduled,'oldLongformsShifted':22,'thumbnailSha256':manifest['sha256'],'allScheduleChangesVerified':True},ensure_ascii=False))
