"""Publish episode 046 only into the local review packet after the viewer and media checks."""
from package046 import *

def run():
 report=check_master()
 pins={'validation.json': 'df2ee47c058b0d4f905862d93ebf162d72c5debb6db5dd18f50c5703fff05dae', 'mix-readback/audit.json': 'c364c5fa7c55e5ae10a83a31ee15ffa4b6fcf1c172198243696eb5d495e73dda', 'compare.json': 'd8ec6063920fdaa013acf5c387d546fdb5b6b72bbe1cf161eb17660008d2a242', 'levels.json': 'c06cf1e8778cfb7a0ff064323fc885809a5e4c1b617da33b1985bdfec803053e', 'subtitles.json': '38c9b6d0ca64d0d5576da34de88e0da8b2829ccf9876cf60da71220cb75f7768', 'compare.jpg': 'dba7da971a2a953d6a43a9f6ce407931e45ac8993f81a5c498c76372fdb1213b', 'continuity.json': '20e067222903fabeca7aba06e114917a59ff6441899829190673e1fd44024782'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/046-viewer-check.json'
 assert sha(viewer)=='070e1501f01268ed5235f2e44d04dcf33e88e8c1a22abb1e98ef990d43e486c2'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='cb82ab53cb1ff156258d1b043d25b759d97c929e021f0dd6df387f53b566856c'
 assert doc['files']['clean.mp4']=='a09a83f6d23549c9944dcc2d26a1626bb58818ebf660e567ff6449d74b8e7dce'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('046-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2, 3, 8, 18, 19, 20, 39, 47, 48, 55]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7826
  landmarks=cut['landmarks']
  for i,j in [(10,11),(40,41),(53,54)]:assert landmarks[str(i)][2]!=landmarks[str(j)][2]
  assert landmarks['25'][2]==landmarks['29'][2]!=landmarks['28'][2]
  assert all(r[1]>=70 for r in cut['tilePixels'].values())
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='286d52d53d7d1a77501268b5d5acbd11faedf3718b09274d2b40cf64496475c0'
 assert player['ended'] and player['decoded']==8741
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
 assert len(shots)==55 and len(continuity['readings'])==55 and len(continuity['joins'])==54
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,56))
 shotFile=P/'trials/046-reference-shots.json'
 assert sha(shotFile)=='975e417703ce9f93b2248411d11c92d9bc092a9f48facd61af08d67a0f0e0dd3'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/046-reference-listening.json')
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,56))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/046-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='첫 화면의 작은 무늬를 읽는 단서가 뒤쪽의 픽셀 시연에서 무엇과 연결되는지 알아야 한다. 설명 순서와 소리는 A41의 16개 구간에 맞춰 검토했다.',
   actions='화면 위에 실황을 놓고 아래에 같은 순간의 무늬를 확대했다. 꼬리 한 칸을 덜어 내기 전후를 보여 주고 마지막에 숫자가 같은 하트와 클럽을 나란히 확인한다.',
   recheck='실황 네 구간과 직접 만든 여우 시연을 구분했다. 132.92초에 등장하는 두 장의 7에서 색과 모양을 대조한 뒤 처음의 꼬리로 돌아간다. 원본 16구간이 한영 55개 대사에 순서대로 대응한다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='시연에서 처음 칸의 중심이 맞지 않아 137장 중 81장이 목표 색과 달랐다. 호흡 설명이 아래쪽 귀에 겹쳤다. 선은 가늘수록 좋다거나 밝은 테두리가 항상 좋다고 오해할 수 있다.',
   actions='타일의 중심을 맞추고 호흡 설명을 오른쪽 확대 위로 옮겼다. 굵은 귀는 남겨 두고 등은 밝은 바탕과 어두운 바탕 양쪽에서 비교한다.',
   recheck='137장 모두 중심색이 맞고 두 판본에서 각각 7,826프레임의 해당 칸을 대조했다. 375픽셀에서 아래쪽 여우의 귀와 고정한 발이 보인다. 108.72초 뒤 등만 배경과 구분하기 어려워지는 점도 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='읽기 어려운 자막 줄바꿈과 원음 여섯 곳을 고쳤다. 완성 음성에서 전사 표기가 대본과 다른 열 곳, 연결부와 128.85초 이후 발화 끝을 따로 확인했다.',
   actions='호흡과 발음이 어색했던 여섯 곳만 다시 읽었다. 그 옆과 검은 무늬가 갈라지지 않게 줄을 바꿨다. 자막본에서 추출한 혼합 음성을 끝까지 듣고 전사 차이가 난 곳을 다시 들었다.',
   recheck='줄바꿈 전후의 믹스가 같고 54곳 연결에서 인접 발화 음량 차이는 최대 1.598 dB였다. 두 영상 각각 8,741프레임을 디코딩했다. 한영 자막 55구간과 실제 재생 파일도 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-046'):run()
