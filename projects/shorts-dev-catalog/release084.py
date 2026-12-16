"""Publish episode 084 only into the local review packet after the viewer and media checks."""
from package084 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'ab2b88166bafe5e4e7b2b06b0ae9459077fafc5038fe11fb5ed52f2cdc7e6f79', 'validation.json': '0e4a8ffeba9508d84cd1d78bf8387c7d586cbacf56b9ad09528578c17c531b84', 'mix-readback/audit.json': '71b54d7b7a44de0fc19d819468ce233ab865f00ae392dd487bc10f50b7a40933', 'compare.json': 'db3f7d2173a9ebca984eec91875c52fae3498fb409772cefbfbef8c8cb5c5e29', 'levels.json': '985e333438273b538cea8fe403f1fcb6be315a2e3c31fd1c499e4da24fd532b0', 'subtitles.json': 'b999e6e52b253faf541dd5cd41cd7c473c30ffaf1ea94ff75bf62665817f3ecf', 'compare.jpg': '29f7fb3bea9281ccc32adf0c1efa13da262b9bd4c3ed87593bfa658ab6058418', 'continuity.json': '7cd26597cf5076cab4df69edf315bca10b31c0c1673314886c691a33fc7baa83'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/084-viewer-check.json'
 assert sha(viewer)=='09f9efb41605d9c4c46e3a774ed12fbe3f3491c80ed248e57f2b20f74b0f4fed'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='abe86d78e0273f7aafd5fde73abe70ea5847f608e90352707f68b847e917c44a'
 assert doc['files']['clean.mp4']=='0a3b75cd275fcfc2201aaadd58e8d8def4b93173fe7171942eefb8633c856134'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('084-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[15, 21, 49, 57, 58, 70, 73, 74, 75, 76, 82]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7632 and cut['frames']==8496
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[7]['phase']==57 and marks[8]['opening']==1 and marks[20]['opening']==0
  assert marks[14]['balls']==[[-2.,2.65,0.],[2.,2.65,0.]] and marks[35]['balls']==[[0.,2.65,0.]]
  assert marks[26]['opening']==1 and marks[30]['phase']==-1 and marks[38]['phase']==57 and marks[40]['phase']==-1
  assert 0<marks[42]['opening']<marks[43]['opening']<1
  assert marks[51]['stored']==marks[53]['stored'] and marks[51]['dots']==marks[53]['dots']==12
  assert marks[65]['step']==71 and marks[65]['stored']==[880,3959,4800,-1320,57]
  assert marks[58]['stored']==marks[67]['stored']==[4800,480,0,0,57]
  assert marks[80]['stored']==[-4800,480,0,0,-1] and marks[82]['opening']==0 and marks[84]['opening']==1
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['rawFlags'] and not cut['lowContrastCompared']
  assert cut['motionFrames']==7632 and cut['colorSamples']==35843
  assert cut['projectedSamples']==7632==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='456c6ba735bf967a7c9bf93382c2f14da83fb8c7804be375bb252537d8a780ca'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'084/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8496
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8495
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==84 and len(continuity['readings'])==84 and len(continuity['joins'])==83
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,85))
 shotFile=P/'trials/084-reference-shots.json'
 assert sha(shotFile)=='3833a41290ee566d92313cd0b8429a43b90fd059b84c962cc07bae52933c3cd9'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/084-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B26']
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
 assert len(runs)==14 and {i for run in runs for i in run['cues']}==set(range(1,85))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/084-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='거꾸로 틀면 왜 다시 점프할 수 없을까?',
   actions='브레이드의 추락과 복귀를 보고, 같은 공이 같은 높이를 지날 때 위아래로 속도가 달라지는 것을 짚었다.',
   recheck='참고작 14구간과 84개 대사를 이었다. 실제 게임의 점프와 사다리 복귀 여섯 장면, 직접 만든 공과 문의 32가지 시연으로 원리를 살폈다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='점프를 누른 시각만 남기거나 두 위치를 곧게 이으면 문을 열던 순간까지 복원될까?',
   actions='점프 규칙이 바뀌면 결과가 달랐다. 직선은 고리 밑을 지났다. 위치와 속도, 첫 접촉을 함께 보관해 열리던 문과 공을 복구했다.',
   recheck='181칸을 복구하고 3,620바이트에서 색인 포함 2,634바이트로 줄었다. 시험 촬영 390장이 일치했다. 각 영상 시연 7,632프레임의 35,843곳을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='위아래 방향, 점프가 달라지는 시점과 중간에 열리던 문, 실험 수치와 실제 게임의 기록 시간을 확인했다.',
   actions='겹쳐 녹음한 차수를 포함해 총 26줄을 바꿨다. 영어 자막 13줄은 시각을 지키며 짧게 다듬었다. 초반의 추락 지점이 확대 화면에 들어오는지 다시 봤다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-084'):run()
