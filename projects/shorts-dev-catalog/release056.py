"""Publish episode 056 only into the local review packet after the viewer and media checks."""
from package056 import *

def run():
 report=check_master()
 pins={'validation.json': '2b4a943ad712b15d1db72f764812162e2736a6bd547bdf043752a18367fdf7e0', 'mix-readback/audit.json': '98dbdbd8d769806480702e2790d24caed35b0fb42fbca076e747b4cd5211a2e0', 'compare.json': '5f436387afda22c4612a8ffd8d338eaddd5f7556cd9725ed1bccd6c7426f94e1', 'levels.json': '4b723de11f7633724d431d902a65ba374190f4b0df436ceced966069932e9f46', 'subtitles.json': 'f8a9312494e1cbf7ba723648c514d6b6f277b5b8c50ebb10176b51cfdc5d7d14', 'compare.jpg': '36ed71c463889f5b43ce0052ada9feeebe5152910b4afef0ea814e3f222a5409', 'continuity.json': 'ca9649c101987977d071db36e2693b236d6e2f81bfd39640f06a7f0933a76480'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/056-viewer-check.json'
 assert sha(viewer)=='9cf1691fa766ca6bcf4f1d9c09db6c99f6d752ec78767635952499a9467740ad'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='48773d4eeac4f222cb7f06f0d7de9b805b0ab7932e114d0267124d7fad99c1b1'
 assert doc['files']['clean.mp4']=='10ee67397342def82a07b6e5c3080dc5278bd7f63f5324e87538fd902fac6016'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('056-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[11,12,19,29,35,36,40,41,42,43,44,45,46,48,51,54,55,59]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7728 and cut['frames']==9492
  marks=cut['landmarks']
  assert marks['13']['heights']==[.75,0] and marks['22']['heights'][1]==1.44
  assert marks['33']['heights']==[0,.75] and marks['36']['offsets']==[.5,.75]
  assert marks['44']['heights']==[0]
  assert [marks[str(i)]['heights']for i in (47,49,50,54,55)]==[[.5],[.5],[0],[.75],[.9666667]]
  assert cut['projectedSamples']==10504==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='0319f76ee170500bdc87348a29f669a16a479780737cb035bf96576be33e443a'
 assert player['ended'] and player['decoded']==9492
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
 assert len(shots)==60 and len(continuity['readings'])==60 and len(continuity['joins'])==59
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,61))
 shotFile=P/'trials/056-reference-shots.json'
 assert sha(shotFile)=='db75d1d8d3ff414cdbf400055943badc177b1f82ec9a17bd34ae7e5e267d0aa8'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/056-reference-listening.json')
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,61))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/056-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='A55의 포물선과 하강, 높이 변화, 계산 간격, 다음 위치, 오일러 적분을 대조했다. 셀레스트의 정점 보정은 제작진 자료와 공개 코드에서 확인했다.',
   actions='움직이는 발판을 보여 준 뒤 높이를 고정하고 하강, 처음 속도 유지와 꼭대기에서의 보정을 분리했다. 목표 칸에 들어가는 데 필요한 시간을 직접 재고, 마지막에는 실제 발판을 보여 준다.',
   recheck='16개 구간과 60문장을 연결했다. 실황 여섯 곳의 1,764프레임과 확대본을 같은 시각에 놓았다. 시연 수치와 게임 자체의 조건을 구분했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='확대 화면에서 머리가 잘리고 발판이 작아 보였다. 공중에서 방향을 바꾸는 효과와 최고 높이가 달라지는 효과도 혼동하기 쉽다.',
   actions='확대 위치를 보완해 원래 화면과 나란히 추적했다. 각자 꼭대기에 이른 뒤 같은 속도로 옆으로 옮기고 발밑 점이 초록 칸에 닿는지 비교했다.',
   recheck='시험 표본 377장이 본촬영과 같았다. 양쪽 판본에서 각각 7,728프레임의 10,504곳을 대조했다. 이동 거리 50cm와 75cm, 계산을 세분한 높이 50cm와 75cm, 96.7cm를 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='맨 처음에 뛰던 장면과 처음 속도 수치, 마지막 말끝이 잘 들리는지 확인했다. 숫자와 초록 칸, 직전 등의 자동 전사가 달랐다.',
   actions='여섯 문장을 다시 녹음하고 마지막 한 문장을 한 차례 더 고쳤다. 혼합 음성을 끝까지 들은 뒤 전사 차이 18곳과 최대 음량 차이를 포함한 13구간을 다시 들었다.',
   recheck='네 미터와 초록 칸, 반암시적이 들린다. 59곳의 이음에서 최대 차이는 2.033 dB였다. 자막본과 클린본 각각 9,492프레임과 자막 60쌍을 검사하고 복호 음성을 대조했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-056'):run()
