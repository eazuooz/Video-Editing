"""Publish episode 049 only into the local review packet after the viewer and media checks."""
from package049 import *

def run():
 report=check_master()
 pins={'validation.json': '6ab01820d1934d7d517c4fc602c29046b73ee5b1f3cadd6f311d2e18d263f4bf', 'mix-readback/audit.json': 'a20749699e122b327f91a6a647534d10a17daf78ef1de1fe0d5543aa6cce2ad6', 'compare.json': 'ceac19a18487d2c27f6fe634119c8b5df30e88a403c6771aa70a7770ac05a185', 'levels.json': '4f724e75cb1b918961e1c34089066cd54d608339464e91a91c3444471ddbb019', 'subtitles.json': '448f6ad6f8cfe5306d35663474369d05850050bb76d78b775a4b5a9e51853820', 'compare.jpg': 'e709c189330d495b2d3f71e1c36f6ffa8cad74efd53a0c0e35627e5b4b28e5fd', 'continuity.json': '81e89cae43ecc53fe57d2dc00c452b1617c492d2e400ff571c8b6c2b52ad8f10'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/049-viewer-check.json'
 assert sha(viewer)=='781e5456c498d8e0a538c4db6b6a64d9dce9c52b734305e77890cb4d8e8870f2'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='807e3a4b11818cef05665408d45cdb14c04d2984d34d91399be44df201d60224'
 assert doc['files']['clean.mp4']=='c10a5e45c88bf04b747ffff97723d65e3501aa5711d3fa00d956746a7473e2b8'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('049-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1,6,7,10,11,12,15,18,19,20,27,29,34,36]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8662
  landmarks=cut['landmarks']
  assert [landmarks[str(i)]['clock']for i in (18,19,20)]==[60,0,60]
  assert landmarks['35']['edge']==landmarks['35']['middle'] and landmarks['46']['eye']==2.25
  assert cut['projectedSamples']==30060==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='334bb5962f17bc1661d8805bd6bed256b7c85b951df10316c3c03872263b30f0'
 assert player['ended'] and player['decoded']==9433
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
 assert len(shots)==48 and len(continuity['readings'])==48 and len(continuity['joins'])==47
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,49))
 shotFile=P/'trials/049-reference-shots.json'
 assert sha(shotFile)=='7c585dfe934d779d2b7e09b06136c09db9d05b8efe47501d47f64f4115c17813'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/049-reference-listening.json')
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
 assert len(runs)==31 and {i for run in runs for i in run['cues']}==set(range(1,49))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/049-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작 두 편에서 처음 닿는 곳, 거리와 각도, 발견 시간, 벽 그리기와 천장 기울기를 나눴다.',
   actions='마인테스트에서 사과가 가려지는 모습을 앞에 두고, 움직이는 인물과 고정된 두 점으로 눈의 위치만 달라지는 실험을 했다. 1초는 이 실험에 쓰는 설정이라고 밝혔다.',
   recheck='A44의 16구간과 B93의 9구간을 대사 48개에 연결했다. 떨어져 있는 대목을 분리해 총 31곳에서 비교할 수 있다. 실황 네 장면은 다섯 원본 구간과 대조했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='반경을 나타내는 원의 아래가 잘리고 작은 화면에서 사과를 찾기 어려웠다. 같은 벽이 휘어지는 이유도 보여야 했다.',
   actions='시야 원이 들어오게 카메라를 뒤로 옮기고 확대 화면에 사과가 보이는 시각을 골라 표시했다. 4 m와 약 5.7 m를 비교하고 정면 거리만 적용하자 막대의 높이가 같아지는 것을 보였다.',
   recheck='시험 촬영 148장과 본촬영이 일치했다. 두 판본 각각 시연 8,662프레임에서 30,060곳을 대조하고 타이머와 막대, 인물의 2.25 m 이동을 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='초기 거리 설명, 짧은 말끝과 숨소리, 전체 음성 자동 전사 차이 14개를 확인했다.',
   actions='여섯 곳의 문장을 고치고 새로 읽었다. 완성본을 구간별로 끝까지 들은 뒤 파란 쪽과 숫자, 중간 쉼, 5~6과 23~24의 음량을 포함한 13구간을 다시 들었다.',
   recheck='두 판본 각각 9,433프레임, 한영 자막 각 48개와 복호 음성 일치를 확인했다. 인접 대사 47곳의 최대 음량 차이는 0.888 dB였다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-049'):run()
