"""Publish episode 045 only into the local review packet after the viewer and media checks."""
from package045 import *

def run():
 report=check_master()
 pins={'validation.json': '452a32f912fe003be1b577fa8d911bcb7842e9f66de03512943113d5cd369b47', 'mix-readback/audit.json': 'b14d7613b99a17a669f19138998350db223992cfdeb3519be7b9758dacac839f', 'compare.json': '6768f99d5f62fce391c4b8e2378a153947706517a38072bb36a0f04252136161', 'levels.json': 'be945572c0f46a8c81dc36610d8c1e98939d3106d3cf8d8624c7c4ffcbcffef4', 'subtitles.json': '5f4595d4a1eeb57e9afdd2750d8f4cb8018f8161e4dbdffe9098b2b9885acf2c', 'compare.jpg': '1a07e64260fccc94ba676fc9741f9f6a507f7ca30740401214b53102bc625822', 'continuity.json': 'e0f39ff7580a12fcfea94a718e2f1951cc3068b2c6b7c7167acf3a67a17e137f'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/045-viewer-check.json'
 assert sha(viewer)=='e4d8d80b45d9babd72e4d4f4063a1e38c22ad8ff675a2e0c0f3b01dabad44326'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='1ad3633e52cbbbecb7c9fa7ab540456628b7925cbf6d0787415b96f65ad13914'
 assert doc['files']['clean.mp4']=='6d857640c49a66cb13df99f95ba08912c0a99fc2016c5643f2ed788907001dde'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('045-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2, 3, 5, 8, 13, 15, 20, 21, 23, 24, 25, 32, 35, 36, 38, 40]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6449
  landmarks=cut['landmarks']
  assert landmarks['14'][4]<landmarks['15'][4]==0
  assert landmarks['24'][2]==landmarks['24'][4]<0 and landmarks['25'][2]==landmarks['25'][4]==0
  assert landmarks['32'][3]>landmarks['33'][3]<landmarks['34'][3]
  assert landmarks['38'][2]==0>landmarks['38'][4] and landmarks['48'][2]<0==landmarks['48'][4]
  assert all(r[1]>100 for r in cut['footPixels'].values())
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='f6c7fb6cbaf71fe7c59753cc3faf6ef4a3da0c89370cb8920d8ebaad786505f8'
 assert player['ended'] and player['decoded']==7182
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores=dict(comprehension=24,visualEvidence=18,direction=14,continuity=14,demonstration=9,accuracy=9,audioCaptions=5)
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==48 and len(continuity['readings'])==48 and len(continuity['joins'])==47
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,49))
 shotFile=P/'trials/045-reference-shots.json'
 assert sha(shotFile)=='39385ad27db0af04594383850280f3594cb4cac9ccc554cfd451a403acfc5305'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/045-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=pair['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,49))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/045-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='셀레스트에서 딸기와 몸이 겹친 순간과 보상을 받는 순간이 다르다. 작은 실황에서는 둘을 놓치기 쉽다.',
   actions='원래 화면과 같은 시각의 확대를 함께 보였다. 다리와 절벽에서 보상 수만 바꾸고 다음에는 보상을 받는 조건만 바꿨다.',
   recheck='A40의 15개 설명 구간을 48개 발화와 대조했다. 실황 4구간 733프레임에서 따라오는 딸기, 가시, 이동 발판과 아래쪽 착지 뒤 숫자, 반대 방향 귀환을 확인했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='멈춘 인물이 달리는 자세여서 대기와 추격을 구별하기 어려웠다. 이동 방향과 계기판을 다시 확인했다.',
   actions='멈춤 자세를 바꾸고 추격 방향을 표시했다. 보석을 집고도 떨어지는 경우와 정확히 3초에 돌아왔을 때의 실패를 성공과 나란히 보였다.',
   recheck='Unity 시연 8개의 시험 입력 185장과 본 촬영을 대조했다. 두 판본 각각 시연 6,449프레임에서 양쪽 발 위치를 검사하고 착지, 이동 방향 전환과 마지막 발판 차이를 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='끝이 약해지거나 모호한 발화가 있었다. 1차 수정 뒤 46번의 쉼에 마찰음이 들렸다.',
   actions='8개 발화를 바꾸고 마지막에는 46번만 다시 읽었다. 119.7초를 나눠 전부 듣고 전사가 달랐던 16개 발화와 112.63초의 접합 등 10구간을 재확인했다.',
   recheck='1080×1920 60fps 자막본과 클린본 각 7,182프레임 및 한영 자막 각 48개를 대조했다. 375픽셀 표본 48장을 남겼다. 음량은 −16.46 LUFS, 최대 −1.98 dBTP이며 47개 접합 중 가장 큰 차이는 1.335 dB다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-045'):run()
