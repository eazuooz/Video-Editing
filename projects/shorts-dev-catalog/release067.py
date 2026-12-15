"""Publish episode 067 only into the local review packet after the viewer and media checks."""
from package067 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'fb2d41b09777828b26ce6e1a925968a3f945c11ae0a84136e858dc7078857adb', 'validation.json': 'fb0b1fc392bf733acda2aa69c5e23dde5eb69a367f24da5dc42441824eacb64a', 'mix-readback/audit.json': 'fcbb8f3e67a6bf9c86622a3d111730c8ee3dd431a1ff9cf9120e3c71d1e22ec2', 'compare.json': '7588d1f3262570470fb355a42e18f7afbe9de6f242ff2e56321e6870a0faf96c', 'levels.json': '09cb6ae06a45b2ae48a06733626bf6eab6886a60d4d55a7c9f47018d82772767', 'subtitles.json': '777c411bbf3d05e0b0e6f656314307c2dd902a5d3e2c74ad9ef6f8201f27163c', 'compare.jpg': '2a6882d3d3a1c83b98090ec2b429181ff9cdf30c0c0481d7220deac28ad5d0bc', 'continuity.json': '058b97cdcf70be3c567f95fbbc06049b288fe338f8d856a29d89de5f3466f3ea'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/067-viewer-check.json'
 assert sha(viewer)=='93083c6b4f7717e60ef4cdca7dfa671646ca4bd36e350b4d166ed10fa74ce7b6'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='1913ac20fee6ca594a259f810f1493855b677973a7bd6d1a8d1cde38b5c39591'
 assert doc['files']['clean.mp4']=='f9ddebe661b56c594118c69e9e6c95f35598b04004f3bedcc2cc365a2f44e718'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('067-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[16, 26, 38, 50]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6485 and cut['frames']==8123
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  def gap(i):
   m=marks[i]['parts']
   return m['sideFloor'][1]-m['sideBug'][1]
  assert gap(5)<0 and gap(17)>230 and gap(29)<0
  assert marks[27]['click']==2 and marks[30]['click']==8
  assert marks[54]['firefly']==marks[55]['firefly']
  assert marks[54]['parts']['mainBug'][:2]==marks[54]['parts']['mainFlat'][:2]
  assert marks[55]['parts']['mainBug'][1]-marks[55]['parts']['mainFlat'][1]>100
  assert marks[67]['parts']['sideBug'][:2]==marks[67]['parts']['sideFlower'][:2]
  assert cut['motionFrames']==6485 and cut['colorSamples']==39411
  assert cut['projectedSamples']==6485==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='cc51866f0559a924d2a24b0a542109fa427d220be527487d373402c2e990224a'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'067/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8123
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 5}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==67 and len(continuity['readings'])==67 and len(continuity['joins'])==66
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,68))
 shotFile=P/'trials/067-reference-shots.json'
 assert sha(shotFile)=='d3298a19437508e49c7813d1d9fd645128edcb6e45fd65ea2b0f8d7501af99a1'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/067-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B08']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,68))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/067-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='B08은 누른 곳과 날아가는 방향의 관계에서 출발한다. 비스듬히 본 화면 하나로는 높이 차이를 짚기 어렵다.',
   actions='리그 오브 레전드의 계단과 강가에서 높이를 가늠하게 하고 꽃에 닿기 전 사라지는 반딧불의 경로를 옆에서도 보여 줬다.',
   recheck='참고작 16구간을 67문장에 대조했다. 여섯 실황은 원속도 27.3초다. 클릭 지점과 높이 계산은 직접 만든 실험에 한정했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='비탈에서 막히는 문제를 고쳐도 절벽에서 내려갈 때는 방향을 바꾼 듯 보인다.',
   actions='같은 방향으로 가까운 곳과 먼 곳을 누르고 일정한 비탈에서도 반복했다. 다음에는 높이를 땅에 맞췄다. 턱에서 2m 떨어지는 모습을 위와 옆에서 동시에 보여 줬다.',
   recheck='시험과 본촬영 511장이 일치했다. 두 영상 각각 시연 6,485프레임과 색 표본 39,411개를 검사했다. 시점만 바꿀 때 반딧불과 안내선이 벌어져 보이고 옆모습은 그대로였다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='시연 표식이 설명에 닿고 영어 자막 일부가 어색하게 끊겼다. 38과 67의 어미가 작고 최종 인식 결과 네 곳에 차이가 있다.',
   actions='글 위치를 옮기고 턱에 보조선을 넣었다. 원음 18줄과 영어 자막 10줄을 수정했다. 최종 믹스 135.383초를 14구간으로 나눠 듣고 8구간을 다시 들었다.',
   recheck='연결부 66곳의 평균 발화 음량 차이는 최대 1.291 dB였다. 자막본과 클린본 오디오 일치, 한영 자막 각 67개와 표지, 설명 끝 음악 출처를 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-067'):run()
