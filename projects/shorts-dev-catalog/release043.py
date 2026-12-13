"""Publish episode 043 only into the local review packet after the viewer and media checks."""
from package043 import *

def run():
 report=check_master()
 carried=read(qa/'sound-source.json')
 assert carried['onlyText']==[3,9] and carried['aac']==read(qa/'levels.json')['aac']
 assert sha(qa/'sound-source.json')==read(P/'trials/043-viewer-check.json')['evidence']['carried']
 pins={'validation.json': '916fef759641071d21e9e71d51e45e8d699dfe97a8fdd2bd0c7a21707da28736', 'mix-readback/audit.json': '79c852e2c15114232b00c21b21628f65f154a42f80b7054a314b963d2301b1bf', 'compare.json': '971a4426a3e85b541be7cce5a21f840e9a2624530bcc02d7d2f471f0082302e3', 'levels.json': 'ed526d30dab9aa79c04318f727729fc913137cb9321eb3a94591dc10cccbe488', 'subtitles.json': '4d3b536b4db269d95657567fb3d733f17c5c51ae1346e46438c4a2e037811140', 'compare.jpg': 'd4c5b662ce544d1fd457808096a0e358978e70dcd8eea9b60a1a38ba51652d40', 'continuity.json': '31537bb48a9c831dc86a8157980b7305ad7e22902a94c637578b011843bfaac2'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/043-viewer-check.json'
 assert sha(viewer)=='f469fba0e968a849513fece9ed48807f72fd81c48eacce3c6e4f2c7e4bcd5396'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='4c3a66e4d430755f3f1a8027d6f7fc6f2d55804985348561621d313c3172aeec'
 assert doc['files']['clean.mp4']=='30704590619968e42d3eaf3c1c19adb7c5e9cf0a4f95bf9389d303ab66f7769f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('043-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[6, 24, 25, 26, 28, 36, 38]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==4558
  landmarks=cut['landmarks']
  assert landmarks['11'][2]<landmarks['9'][2]<landmarks['13'][2]
  assert landmarks['19'][2]==landmarks['22'][2] and landmarks['19'][3]>landmarks['22'][3]
  assert landmarks['27'][1:]==landmarks['28'][1:]
  assert all(r[1]>180 if int(i)<=24 else r[1]<10 for i,r in cut['surfaceChecks'].items())
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='1c691e7a27faceb6641b96196490d6d758cee21599c08e9df56bb48e488d9625'
 assert player['ended'] and player['decoded']==5018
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
 assert len(shots)==41 and len(continuity['readings'])==41 and len(continuity['joins'])==40
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,42))
 shotFile=P/'trials/043-reference-shots.json'
 assert sha(shotFile)=='45042458da3f3d3955c0d5f63510b0eb803f049b04cc6b8bf605a384189b08cf'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/043-reference-listening.json')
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
 assert len(runs)==13 and {i for run in runs for i in run['cues']}==set(range(1,42))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/043-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='시 오브 시브즈에서 배가 들썩이는 모습을 보고 파도 두 개로 바다가 되는지 묻는다.',
   actions='부표가 뜨는 높이를 더하고 빼는 장면에서 시작했다. 점을 옆으로 모으고 시야를 위로 올린 뒤 되풀이되는 무늬를 없애는 과정을 보인다.',
   recheck='참고작 A38의 13구간과 대사 41개를 대응시켰다. 실제 게임 4구간 460프레임을 원속도로 사용했다. 게임 제작진의 고속 푸리에 변환과 원리를 설명하는 Unity 수면을 구분했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='부표를 볼 때 높이와 횟수를 혼동하기 쉽고, 두 물결이 만드는 격자는 옆에서 보이지 않았다.',
   actions='3번은 깃발 위치, 9번은 큰 물결 하나를 먼저 보도록 문구를 바꿨다. 27~31번은 시점을 위로 올린 뒤 교차하는 줄과 만나는 지점을 보인다.',
   recheck='시연 4,558프레임을 두 판본에서 각각 검사했다. 마루의 높이를 고정하고 정점 옆 점까지의 간격이 약 159픽셀에서 105픽셀로 줄었다. 27·28번은 같은 수면을 유지하고 33번에서 간격과 방향을 섞었다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='32번 첫말 발음이 뭉개졌고, 다시 녹음한 문장과 앞뒤 문장의 연결도 확인이 필요했다.',
   actions='7·9·22·32번을 다시 녹음했다. 83.633초를 구간별로 전부 듣고 자동 전사가 달랐던 일곱 문장과 가장 큰 음량 차이가 난 지점을 다시 들었다.',
   recheck='1080×1920 60fps 두 파일을 각각 5,018프레임 디코딩했다. 한영 자막 41개씩과 375픽셀 표본 41장을 대조했다. 음량은 −16.47 LUFS, 최대 −1.89 dBTP이며 40개 접합 중 가장 큰 차이는 2.193 dB다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-043'):run()
