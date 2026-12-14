"""Publish episode 055 only into the local review packet after the viewer and media checks."""
from package055 import *

def run():
 report=check_master()
 pins={'validation.json': 'a64d385a9ea52947739e22cf6bee65a93a253607b426e99c1f205a3ab11306ac', 'mix-readback/audit.json': '56ad33d3b8012693c889dcf0f003e2cd459434114b263abc5012c12200071712', 'compare.json': 'cd141bc20e0d0d8ae628d55a19d542b2f07cb48e45b000882386d5aa61b9b268', 'levels.json': '4dadc82652736680d299f1bc7dc45e1becc773b43195c86a68b8a4eac7fba3fd', 'subtitles.json': 'cc1af7dcdf5601edfe4d93a66f79e1c07eab7f8b90661114b89864ff8ec0cf44', 'compare.jpg': '19af09ef521a420b9ec4cae7f07df68ca61fe0f3077ce39e60f2e911305d7774', 'continuity.json': '867fda7496dbbe01a72a020bb29b015462d23d21354d42d728072202c3d6ed30'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/055-viewer-check.json'
 assert sha(viewer)=='87b94c2f3ede99ca6f31bec3828293d3aea4f38780bd66a415599d3add16f706'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='807fbf51f49041252a728533c5f3773fe7b77169cdc6d1f50bad4843460447a4'
 assert doc['files']['clean.mp4']=='3fecf62b1bba406fd754c93bba887240c51bbfe5d937acece71d67737975ac5f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('055-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[6,8,13,15,18,19,20,26,27,28,34,35,43,45]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6237 and cut['frames']==8307
  marks=cut['landmarks']
  assert marks['3']['angle']==[90,90] and marks['45']['angle']==[45,45]
  assert marks['28']['opened']==[.15625,.1035156]
  assert marks['50']['angle']==[5.625,6.201]
  from score055 import pose
  for i,value in [(34,.75),(35,.9375)]:
   assert marks[str(i)]['opened']==[1] and pose(i,24)['open']==[value]
   assert any(row[1]==24 for row in cues[i-1]['views'])
  assert cut['projectedSamples']==24948==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='ddff8581e9209bb23e80637ee43f5b1f57ef5d3c5dbb791eaf87c63074e6115e'
 assert player['ended'] and player['decoded']==8307
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 24, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 9, 'accuracy': 9, 'audioCaptions': 5}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==52 and len(continuity['readings'])==52 and len(continuity['joins'])==51
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,53))
 shotFile=P/'trials/055-reference-shots.json'
 assert sha(shotFile)=='88a24b16e83d6cd972f919d6a2cb4c35402ce35c2a537b7ce656ecc59f3af6a4'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/055-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note']+' → '+pair['extension'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=row['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==20 and {i for run in runs for i in run['cues']}==set(range(1,53))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/055-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='심즈 4에서 얼굴이 커지다가 멈추는 순간을 시작으로 등속과 감속, 양 끝의 기울기, 가속도, 반동, 가운데의 속도와 곡선 손잡이까지 A53과 대조했다.',
   actions='두 번의 확대에서 같은 시간마다 커진 폭을 쟀다. 같은 시간에 열리는 두 상자에 각도 눈금과 그래프를 붙이고, 공의 반동을 뚜껑의 열림으로 옮겼다.',
   recheck='18구간과 52문장을 연결하고 떨어진 구간을 나눴다. 실황 2,070프레임의 순서와 시각을 유지했다. 실험 수치와 실황 관찰을 구분했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='선택창이 사라지면 빈 곳을 확대하게 되고 안경테는 바뀌는 시간이 짧다. 거의 겹친 곡선은 움직임만으로 구별하기 어렵다.',
   actions='전환 때는 선택 결과를 확대하고 안내 문장을 유지했다. 흰 테, 잠시 사라진 순간, 검은 테를 나란히 놓았다. 마지막에는 6~7% 사이만 따로 비교했다.',
   recheck='시험과 본촬영 319장이 일치했다. 두 판본에서 각각 시연 6,237프레임의 24,948곳을 대조했다. 첫 칸은 약 16%와 10%, 마지막 곡선 비교는 6.25%와 6.89%다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='숫자와 영문 용어를 소리대로 썼을 때의 전사 차이, 걸린 시간은의 끝소리와 스무드스텝 앞 음량을 확인했다.',
   actions='첫 녹음은 15문장, 다음은 4문장을 보완했다. 완성 음성을 끝까지 듣고 자동 전사가 달랐던 14곳과 끝의 쉼을 포함해 10구간을 다시 들었다.',
   recheck='걸린 시간은, 사분의 일, 등속의 세 배가 들린다. 두 판본 각각 8,307프레임과 자막 52쌍을 확인했다. 음성은 일치하며 51개 접합의 최대 차이는 1.469 dB였다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-055'):run()
