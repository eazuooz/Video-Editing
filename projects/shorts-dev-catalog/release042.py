"""Publish episode 042 only into the local review packet after the viewer and media checks."""
from package042 import *

def run():
 report=check_master()
 pins={'validation.json': 'e573f550ad2b833d3abb93d403f550ee97777fc241edb381662fedb540f61989', 'mix-readback/audit.json': '6da80984a67d535726a61a76a9c7c0eeddf693e63fc3bd56e931334c21292ac1', 'compare.json': '4ad22cfd6cd0398c6eb32db86164a326ffa232817726c71030e1144593137743', 'levels.json': '26d6b72e0fc218af5c14caf8477d28781fd71bc1286bc5b04b4c6c062f8ebbfc', 'subtitles.json': 'b0332ec57bfb8db61b11051017251efb7877206302d2cc6bd3bacfd7d5d1b291', 'compare.jpg': '14e0baef051090bd680870a53c8ab77edfc4521eeea3d31c7f356cc841738146', 'continuity.json': 'd7f99ff3458b0006738409819c80d8875253d1cdb1a0d28c3b8976a46475544f'}
 reuse=read(qa/'carried.json')
 assert reuse['driver']==sha(P/'carry_mix042.py') and reuse['readings']==41
 assert reuse['pcm']==sha(qa/'listen-24k.wav') and reuse['corrected']==pins['validation.json']
 assert reuse['videoBefore']!=reuse['videoAfter']==sha(dest/'captioned.mp4')
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/042-viewer-check.json'
 assert sha(viewer)=='fbe655b524fb1965bce5ce1ffe09858c00c356c37784f32591c45f8ed2e10694'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='ad3dc5a7c026ee5974773b9393526ddb0e78eb32f58a557beeccf11c35459587'
 assert doc['files']['clean.mp4']=='bcccdd5df47cf7ffb0fbedc8dfdab3a0017a5ffd584eec6a3675cc160a3bc49b'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('042-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[10, 11, 13, 16, 19, 24, 26, 29, 37]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==5066
  landmarks=cut['landmarks']
  assert landmarks['7'][1:]==[30000,10000,50000,0]
  assert landmarks['12'][1:]==landmarks['34'][1:]==[30000,10000,30000,10000]
  assert landmarks['24'][1:]==[30000,10000,50000,10000]
  assert landmarks['26'][1:]==[50000,10000,20000,0]
  assert landmarks['28'][1:]==[50000,10000,40000,10000]
  assert landmarks['29'][1:]==[50000,10000,30000,10000]
  assert landmarks['38'][1:]==[50000,0,30000,0]
  assert landmarks['39'][1:]==[30000,10000,30000,10000]
  assert min(n[1]for n in cut['ballPixels'].values())>100
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='4825fc8422693d6712d52dd13761c00f39b51e6f5550ab4af7c4221bb19214eb'
 assert player['ended'] and player['decoded']==5732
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
 shotFile=P/'trials/042-reference-shots.json'
 assert sha(shotFile)=='48f6a7b12140c2713a41ee5262bd71d88a4562736a0cb9e13fc1054aa8215144'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/042-reference-listening.json')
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,42))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/042-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='늦게 온 입력을 지금 적용하는 것만으로 지나간 공을 받을 수 있는지 궁금하게 만든다.',
   actions='대회 실황 다음에 같은 조건의 두 탁구 화면을 둔다. 지연, 예상이 맞은 경우와 틀린 경우, 이전 상태 복원, 화면 건너뛰기, 절충의 순서로 바꿨다.',
   recheck='참고작 A37의 15구간과 새 대사 41개를 대응시켰다. 실황 4구간 666프레임은 원속도로 사용했다. 해당 경기가 어떤 통신 방식으로 진행됐는지 단정하지 않았다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 편집본 52.6초의 위 화면에서 공을 돌려보냈는데도 놓쳤다는 설명이 붙었다. 다음 장면의 저장 지점과 시간 표시도 달랐다.',
   actions='제때 돌려보낸 공과 지나간 공을 위아래에 맞게 구분하고, 화살표를 줄이고, 저장한 두 번째 칸에 표시했다. 결과를 얻은 다섯 번째 칸과 구분된다.',
   recheck='수정된 자막본과 클린본의 시연 각 5,066프레임에서 공과 판의 위치를 검사했다. 첫 실험의 두 결과가 갈리고 재계산 후 일치한다. 지연을 섞으면 노란 칸 세 개가 한 개로 줄었다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 녹음 24번 첫말이 빠졌고 32번에서 말 시작을 반복했다. 26번은 공과 판의 연결이 불명확했다.',
   actions='여섯 문장을 다시 녹음해 앞뒤 문장과 대조했다. 완성본 95.533초를 나눠 듣고 12구간을 다시 들었다. 같은 음성을 유지한 화면 수정본의 디코딩 음성과 41개 구간 해시를 재확인했다.',
   recheck='1080×1920, 60fps 두 파일을 각각 끝까지 5,732프레임 디코딩했다. 각 123시점, 한영 자막 41개씩과 375픽셀 표본 41장을 대조했다. 음량은 −16.60 LUFS, 최대 −2.02 dBTP, 40개 접합의 가장 큰 차이는 1.056 dB다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-042'):run()
