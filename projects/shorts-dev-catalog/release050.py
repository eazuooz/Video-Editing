"""Publish episode 050 only into the local review packet after the viewer and media checks."""
from package050 import *

def run():
 report=check_master()
 pins={'validation.json': 'd38af5e5e366d566cef997e04f2a9eee9e39ebaa11c1b3e34ee86a223c8f1dd0', 'mix-readback/audit.json': 'f0209af774f49f72d436626267a0f555c8fb4e1d93b1a300dd10f0638e04f291', 'compare.json': '4f3a70d6ec63bb9c40847073ff3c6de7c6e2d517d14ddf626854ea55ac6cc4a8', 'levels.json': '41b821e172a1f288e374f88227ad3fadc460d04600641e0d9b4d77f255069d85', 'subtitles.json': 'efa766bc98abac9f99bd549ec549beebe91021284b14cb300774cffc7de749e5', 'compare.jpg': '4f44e8d28f6153368d76f1a96871020ef44579a3097079a3a95ced7c52df3663', 'continuity.json': '5ee23833d55f5a7793f72fea4b13eb092d11558e72c02e13e1dd8a41e1b2078c'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/050-viewer-check.json'
 assert sha(viewer)=='a9163e4ca9d709d743d48a6f5102f6a75b793335f4714c8b89e246582732a8ea'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='7210179385cdd701f298c866b1b314eb7f8b447edc14581461ece4c04d7f0230'
 assert doc['files']['clean.mp4']=='c43b38587ad37d03f6face3b668c4dce2081afcff1c80e5293a73ade81ec8146'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('050-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4,6,7,11,12,17,18,19,21,22,39,40]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7372
  landmarks=cut['landmarks']
  assert [landmarks[str(i)]['stain'] for i in (2,3,26,31,36,37,40,41,42,43)]==[2,0,1,1,0,1,0,1,2,1]
  assert [landmarks[str(i)]['shift'] for i in (19,20,21)]==[54,108,108]
  assert abs(landmarks['37']['hand']-landmarks['36']['hand']-.30)<1e-4
  assert landmarks['40']['travel']>1.2>landmarks['41']['travel']
  assert cut['projectedSamples']==25473==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='7eff02836a2aba209f6bc3fb2a4c9038cd8d9bdc9ff634230580461bf30c83e6'
 assert player['ended'] and player['decoded']==8542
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
 assert len(shots)==44 and len(continuity['readings'])==44 and len(continuity['joins'])==43
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,45))
 shotFile=P/'trials/050-reference-shots.json'
 assert sha(shotFile)=='a13cef1343edd27c77ebab246c38293d1ccc79315f0afb2b2823457fd6c36356'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/050-reference-listening.json')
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,45))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/050-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작에서 화면 중앙과 손이 가리키는 두 곳, 가까워질 때의 어긋남, 시야만으로 판단했을 때 가림을 무시하는 문제를 확인했다.',
   actions='하우스 플리퍼에서 롤러와 색이 바뀌는 위치를 보고 Unity 방에서 눈과 손의 높이와 가로 위치를 따로 바꿔 본다. 선반에 가린 경우와 길이가 모자란 경우의 해법을 나눴다.',
   recheck='A45의 16구간과 44문장의 대응을 확인했다. 실황 다섯 곳은 무음의 원래 속도로 1,170프레임이다. 거리와 판정은 모형에서만 설명한다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='옆모습에서 처음 인물이 벽을 보지 않았고 시점에 따라 눈금이 묻혔다. 작은 화면에서는 실황의 선이 가늘어 칸을 찾기가 어려웠다.',
   actions='인물 방향과 손, 걷기와 멈춤을 맞추고 눈금에 대비를 줬다. 실황에서 파란 선이 보이는 구간을 골라 화살표를 더했다.',
   recheck='시험 촬영 145장이 본촬영과 일치했다. 두 판본 각각 시연 7,372프레임에서 25,473곳을 대조했다. 54와 108픽셀의 차이, 손을 30 cm 들어서 칠하기, 앞으로 한 걸음 움직이기까지 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='선반의 발음과 짧은 말끝, 숨소리, 완성 음성 전사가 다른 12곳을 점검했다.',
   actions='대사 34개는 그대로 두고 10개를 다시 읽은 뒤 그중 3개를 더 고쳤다. 완성 음성을 전부 듣고 수와 단위, 발음과 숨, 24~25번의 음량 변화를 포함해 14구간을 다시 들었다.',
   recheck='두 판본 각각 8,542프레임, 한영 자막 각 44개, 복호 음성 일치를 확인했다. 43개 연결부 중 최대 음량 차이는 0.624 dB였다. 11번 첫소리는 조금 강하게 들리며 원음 인식과 문맥에 맞춰 손은을 유지했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-050'):run()
