"""Publish episode 079 only into the local review packet after the viewer and media checks."""
from package079 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'c63eee24b9ed076ce5993d59fc32b51aa818064706dd5486d25e9252120f3774', 'validation.json': 'da56ea762e86b1d4f2d130b1b701153599dfbbefe8cf4357b8064d6ff719d198', 'mix-readback/audit.json': '61684c8f36daf4f24cb7ea7a3fc2b0055a651a297540174ec9315444486b8cd0', 'compare.json': 'e2aa61845e67bd20aaf88ab939b28c6f1fa780e49be45753768a35223468dd5d', 'levels.json': '12afc7dd3ca0c7fb94ac478f4bf7dbaa475665336498471683a31640495e556f', 'subtitles.json': 'f07e67ea58e82f8cb0f7c6bb6388fe4a1f3fe604b68bc30b47e5b55a6553173a', 'compare.jpg': '0246e24eb29a11367d29296a45fe897e814daf3578cd8e4a9b0ff44f05c316f0', 'continuity.json': '45dcb76a6eef9f6f0970bd337ac44abb58529b70c6dced0fbc2e010fef70b51d'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/079-viewer-check.json'
 assert sha(viewer)=='eeabd01f8c3f98b5a04a088dbdaf775361fd9e0d5210690df1e0a147e0c1676b'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='8fdcde7fd470268c2afbb9a679b02fa81aaa36a298e5b562ad956032bc7dc4a1'
 assert doc['files']['clean.mp4']=='6059d022325c15c27c53bbe6f37a8102b6d247aa134ebed201b13c3b81a81660'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('079-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[7, 21, 32, 33, 43, 48, 49, 50, 55, 67, 73, 75, 76, 77, 78, 79, 81, 82, 85, 89, 90, 91, 92, 98, 100, 101]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8783 and cut['frames']==10399
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  def data(i):return marks[i]['stats']
  assert data(21)==[1024] and data(75)==[5.840625]
  assert data(79)[0]<data(81)[0]<data(79)[1]<data(79)[2]
  assert data(92)[0]<.01 and data(99)==data(100)==data(101)
  assert data(100)[2]<1 and 6<data(100)[5]<7
  assert 0<cut['worstPatch'][0]<17
  assert cut['motionFrames']==8783 and cut['colorSamples']==28560
  assert cut['projectedSamples']==8783==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='ca3365846acc7c0e9c91984d871a6daf2637c4142b26053ac681c541387c8479'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'079/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10399
 assert [k for k,_ in player['events']]==['playing','pause','ended']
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
 assert len(shots)==111 and len(continuity['readings'])==111 and len(continuity['joins'])==110
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,112))
 shotFile=P/'trials/079-reference-shots.json'
 assert sha(shotFile)=='d567f66863eb9942e6abdd160b3314631a8a0690640fb0eb021a857a0e2aaf7b'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/079-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B21']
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
 assert len(runs)==19 and {i for run in runs for i in run['cues']}==set(range(1,112))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/079-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='폴가이즈 결승선에서 흩날리는 색종이, 가로 위치를 적어 두는 게 더 빠를까?',
   actions='불규칙한 조각 한 장에서 시작해 막대 끝의 가로 위치를 짚었다. 같은 각도에서 표와 사인, 포물선을 비교했다.',
   recheck='참고작 19곳과 111개 대사를 연결했다. 같은 시각 확대 6곳을 대조했다. 참고작과 다른 결과도 이 컴퓨터의 실험 범위로 밝혔다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='표를 나눠 놓으면 항상 느려질까? 빠른 계산이라면 오차가 커도 좋을까?',
   actions='표 한 벌과 여러 벌의 중앙값과 분포, 초당 60장의 시간 한도, 120픽셀 진폭에서 벌어진 틈을 비교했다.',
   recheck='유니티 시험 촬영 495장이 본촬영과 일치했다. 각 출력의 시연 8,783프레임에서 28,560개 지점을 대조했다. 표의 최대 차이는 0.73픽셀, 포물선은 6.72픽셀이었다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='표의 숫자와 최대 차이가 읽히는지, 녹음을 고친 말끝과 단위가 들리는지 살폈다.',
   actions='17개 발화를 고치고 그중 5개를 다시 다듬었다. 영어 자막 51줄의 표현을 같은 시간 안에서 다듬었다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-079'):run()
