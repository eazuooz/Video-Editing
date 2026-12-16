"""Publish episode 096 only into the local review packet after the viewer and media checks."""
from package096 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'ea4694730f3fdfa2a204bd102e90261e5bc5fafbfcd1bc9e36f16cdc244bd8d8', 'validation.json': 'f2b3689f64fe6ef08cb416b5dc5dfeefb48a746995978fa78b159908ec84fc53', 'mix-readback/audit.json': '4850966eb781731a887c9a745e34b07a9f27b990be4f89dbdf2434ff2108b98b', 'compare.json': '0e7192f0eda7ba23acc0bca1cf681ef13c4140840317adc784664cf25e267141', 'levels.json': '34490e84f4aa7141747512ca42e454cab3684195fca98898cd2143a255a11806', 'subtitles.json': '54af1279a5a2fb7697e326d066c5c72efd5249de2ed83b8c5ebe2b2d9a699e57', 'compare.jpg': '494e51a3b5770069c95e88f0d093675ad60e88a0d63b5222f4d33177190d0284', 'continuity.json': '09fd277cfdf8b41306770e0290c23f693a316b44021d40b55e027d794290d18d'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/096-viewer-check.json'
 assert sha(viewer)=='e0a6654f2d39b83e436398366cc20f3b7a23d6ff87daaaa687106d63bf504120'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='9431b55f8910f34331bcdf2261c4d04f17acf263e5bfe941751ae114dcc7baf6'
 assert doc['files']['clean.mp4']=='eca07de8686ad04dca63bf869a3fb246606ab803d01c11393919087aff07fee4'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('096-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[7, 8, 19, 26, 29, 32, 40, 46, 51, 62, 63, 67, 68]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7419 and cut['frames']==8475
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[2]['angle']==marks[3]['angle'] and marks[2]['x']<marks[3]['x']
  assert marks[6]['x']==marks[6]['other']
  assert abs(marks[27]['angle']-math.tau)<1e-7
  assert marks[41]['front']>marks[41]['head'] and marks[54]['rear']==0
  assert marks[57]['lift']>.4 and marks[57]['travel']==0
  assert marks[63]['x']==marks[63]['other']
  for cue_id in (67,68,69,74):
   assert marks[cue_id]['force']==100 and marks[cue_id]['travel']==4 and marks[cue_id]['other']+1.92==2
  assert marks[76]['angle']==0
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  review=read(qa/'flags.json')
  assert sha(qa/'flags.json')==v['evidence']['flagReview']=='fbab9560d5a418288337874086ea22b4cf992022f9e3eb8787125ee99e10ee41'
  assert review['impl']==sha(P/'patches096.py')
  result=review['cuts'][variant]
  assert result['metrics']==sha(qa/(variant+'-audit.json')) and result['video']==cut['file']
  assert result['sha256']==sha(qa/(variant+'-flags.png'))
  assert result['samples']==[r[1]for r in cut['rawFlags']]
  assert len(result['samples'])==len(result['readings'])>0
  assert all(a[:3]==[b[1],b[0],b[2]] and a[3:5]==b[3] and a[-2:]==[0,0] and a[-3]>.94 for a,b in zip(result['readings'],cut['rawFlags'],strict=True))
  assert cut['motionFrames']==7419 and cut['colorSamples']==44514
  assert cut['projectedSamples']==7419==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='10c36a4cea88e7b7885b1cfedd315d79776a1de1bc1e501a1be0a37e59497b68'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'096/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8475
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8474
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 13, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==76 and len(continuity['readings'])==76 and len(continuity['joins'])==75
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,77))
 shotFile=P/'trials/096-reference-shots.json'
 assert sha(shotFile)=='ce4a0736d9b84e711d1fd5c1bda5288f240c19f816097cea2232f326f9c92492'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/096-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B41']
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  label=' + '.join(dict.fromkeys(entry['shot'] for entry in row['cuts']))
  assert (pair['ref'],label+' · '+pair['note']+' → '+pair['extension'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=row['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==19 and {i for run in runs for i in run['cues']}==set(range(1,77))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/096-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='기둥은 지나가는데 바퀴가 화면에서 안 돌아도 수레가 갈까?',
   actions='실황에서 움직임의 단서를 찾고 자체 수레의 바퀴만 멈췄다. 마지막 화면에 경로를 따라 움직이는 노란 점을 함께 표시했다.',
   recheck='참고작 19구간을 해설 76줄에 연결했다. 실황 여섯 구간과 수레 실험 43개를 나란히 비교했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='경로만 따라가면 턱에 빠지고 높이를 그대로 적용하면 짐이 튄다. 짐의 질량은 언제 중요할까?',
   actions='바퀴가 턱을 넘은 뒤에 스프링과 짐을 따로 봤다. 같은 속도와 같은 힘으로 미는 경우를 나눠 각각 50kg, 100kg의 이동 거리를 비교했다.',
   recheck='시험과 본 촬영 350장이 같았다. 두 영상에서 각각 시연 7419프레임과 표시 위치 44514곳을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='열차를 본 것만으로 게임 내부의 계산법을 알 수 없다. 경로 이동과 힘으로 밀 때의 차이는 자체 수레로 확인했다.',
   actions='원음 35줄을 바꿨다. 영문 30줄과 상단 질문을 보완했다. 믹스의 접합 75곳과 인식 차이를 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-096'):run()
