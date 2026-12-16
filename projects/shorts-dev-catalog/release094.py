"""Publish episode 094 only into the local review packet after the viewer and media checks."""
from package094 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'bc118ce13380c064940604eb1acb9766a1a211316392736aaef348fdaf520bc5', 'validation.json': 'f62de8aff9e0e44eee68c857eff854fac7c9361d3c8c3ba4aa9f8cddfb423f8f', 'mix-readback/audit.json': '2d37d46636050bf8f87a7d209f90bfb6191e156842928015a4489073056abe6a', 'compare.json': '28540dd3d5052ea53d938a79dd77cf6cae1521cf5a1ef5b01b8c5e5ca177fde2', 'levels.json': 'a73d0a602a5963bb36abca56e20c191e59562f7708be6707edc503c3f54dd9f1', 'subtitles.json': '54bbdd0257d23d9bde1e05a66d76d030d2ebe693c838ef10a8c2f6740246f719', 'compare.jpg': 'e99f381f4ece8c1024bcb98f405b61a6c7ed7bde62567a36d006dfe574c36be5', 'continuity.json': 'cfe0356224586476bc9255b25d7fa90834796a42d4f25972d45fef11fd48ae9c'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/094-viewer-check.json'
 assert sha(viewer)=='d406efe88695f835a2bb48a24a92e895759ae0e741599a2056e196449d7b4be7'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='957f6be6ff016790927551645425ea96ba6611a8a2a3763dd628c754ead010d9'
 assert doc['files']['clean.mp4']=='94c3bc7f332be60742f80e98327bdfc6ebc481a535d4da835efe75402c7a1deb'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('094-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[10, 35, 54]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6041 and cut['frames']==6899
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[3]['spot']==[1,0]
  assert marks[6]['z']<1 and abs(marks[5]['z']-marks[6]['z'])<.001
  assert marks[15]['turn']==marks[17]['turn']==90
  assert marks[15]['spot']==[1,0] and math.dist(marks[17]['spot'],[2,1])<.0001
  assert marks[20]['yaw']==0 and marks[20]['z']==0
  assert marks[22]['door']==marks[25]['door']==1 and marks[26]['door']==0
  assert math.dist(marks[24]['hand'],marks[24]['bread'])>.05
  assert marks[25]['food']==marks[26]['food']==0 and marks[27]['food']==1
  assert math.dist(marks[27]['hand'],marks[27]['bread'])<.0001
  assert marks[30]['spot']==[-1,0] and marks[32]['yaw']==-90
  assert all(marks[i]['x']==-1 and marks[i]['z']==0 for i in (33,35,36,37,38))
  assert math.dist(marks[36]['bread'],marks[37]['bread'])>.2
  assert marks[37]['food']==1 and marks[38]['food']==0
  assert marks[40]['sit']==0 and marks[41]['sit']==1
  assert marks[41]['energy']==0 and marks[42]['energy']==2
  assert all(marks[i]['blocked']==1 and marks[i]['energy']==0 and marks[i]['sit']==0 for i in range(49,52))
  assert marks[52]['blocked']==0 and marks[53]['sit']==1
  assert marks[53]['energy']==0 and marks[54]['energy']==2
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==6041 and cut['colorSamples']==36246
  assert cut['projectedSamples']==6041==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='fbf95114f94cfa5069e3526dcda3c53ec1f012f8353ced7449c204248e2287ef'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'094/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==6899
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 first=qa/'attempt-1-player-69a821bf320ffd73.json'
 assert sha(first)=='69a821bf320ffd73b886a8b9eacaddc390794fb9fc286b52aef2125bc5128452'
 assert read(first)['sha']==player['sha'] and read(first)['dropped']==8
 assert player['dropped']==0 and player['callbacks']>=6898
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
 assert len(shots)==64 and len(continuity['readings'])==64 and len(continuity['joins'])==63
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,65))
 shotFile=P/'trials/094-reference-shots.json'
 assert sha(shotFile)=='2fe594cd3c72cedc2c347cb3273a116943cbcae70ad6eca011b901c295e0aef3'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/094-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B38']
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
 assert len(runs)==14 and {i for run in runs for i in run['cues']}==set(range(1,65))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/094-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='처음 보는 냉장고를 쓰는 주민은 어디에 서야 할지 어떻게 알까?',
   actions='심즈 2의 문 앞과 조리대 앞을 비교하고 직접 만든 부엌에서 냉장고 중심과 문 앞의 차이를 재현했다.',
   recheck='참고작 14구간을 질문과 설명 64줄, 심즈 2 여섯 구간과 별도 실험 43개에 연결했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='문을 돌리면 어디에 설까? 의자가 막히면 기운도 오를까?',
   actions='바닥의 표시와 문에 붙인 표시를 구분했다. 파란 주민이 비켜 주고 초록 주민이 앉은 다음에만 두 칸을 채웠다.',
   recheck='시험과 본 촬영 290장이 같았다. 자막본과 클린본 모두 6041개 시연 프레임의 36246개 지점을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='냉장고와 조리대를 바꿔도 같은 순서로 읽는 이유와 새 가구에 쓰는 법을 적는 이점을 확인했다.',
   actions='해설 41줄과 영어 35줄을 보완했다. 믹스 63개 연결부와 자리예요, 차례예요, 두 칸의 자동 인식 차이를 비교했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"첫 자동 재생은 8장이 누락돼 기록을 따로 보존했다. 같은 파일을 Chrome 1배속 음소거로 다시 재생했다. 재검사 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-094'):run()
