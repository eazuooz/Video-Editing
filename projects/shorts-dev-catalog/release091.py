"""Publish episode 091 only into the local review packet after the viewer and media checks."""
from package091 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '3cc5eec363176d2666beea162ea1a3d3e1e4d9b12d1a8e7617357f56828cdd60', 'validation.json': '6d999882687c356e883937a08344ca2f94eaca741eeaf5a313d5c3cf28138ca5', 'mix-readback/audit.json': 'bb9e90ffd1577a99f1a5f7248058ac21011bb0d51d14849b95617f6bc9169c43', 'compare.json': 'f65424cc0c1cf9bc58dfaba2665afe2c6e40ddbbecbbc93f802963fc28527bea', 'levels.json': '432c17fb3f85821346715a7bb20b672534b4aef26331a635ab257c9ad53da4a5', 'subtitles.json': '65138a74c1f83541633073dcbdd0f114dd07dfd8a4c868830a04d7f19eee0977', 'compare.jpg': '6b01f5b461ff9ee413a797d712889c3131422238ddce1153168ef79851b2bd73', 'continuity.json': '51def229c6ca0b78af04d9f0023f6aa3df7d8c2bbffe81ebd97f6821c92dcdeb'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/091-viewer-check.json'
 assert sha(viewer)=='0df6edb39a128b45b1cd0ec9c6047021a45dbc1c22007c6dab05cd1c16c6ab04'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='4f1eedd2c3f82253fcd074c4300b3f42d7b6077b86cc0eed00bad7346f4b5c57'
 assert doc['files']['clean.mp4']=='0e939045134ad734904f9d11d8d773ddcd1f6da31d88fd255a3523c6bf8e8b7a'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('091-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[29, 30, 31, 37, 41, 51, 55, 70, 74, 76, 80, 81, 87]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7784 and cut['frames']==8768
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[3]['clip']=='B' and marks[3]['start']==0
  assert marks[61]['clip']=='B' and marks[63]['clip']=='C'
  assert marks[69]['clip']=='B' and marks[69]['start']==marks[70]['start']==24
  assert marks[73]['step']==marks[74]['step']==6
  assert 0<marks[76]['blend']<marks[77]['blend']==1
  assert marks[80]['clip']==marks[81]['clip']=='C'
  assert marks[85]['start']==0 and marks[87]['start']==24
  assert marks[85]['left']==marks[3]['left'] and marks[85]['left'][2]>.39
  assert abs(marks[87]['left'][0]+.108)<1e-6 and abs(marks[87]['left'][2])<1e-6
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==7784 and cut['colorSamples']==46704
  assert cut['projectedSamples']==7784==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='d2d4ace5f7ca629df641fb984349ca6b28505abcecc51c100130ffcb55395e0a'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'091/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8768
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8767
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
 assert len(shots)==87 and len(continuity['readings'])==87 and len(continuity['joins'])==86
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,88))
 shotFile=P/'trials/091-reference-shots.json'
 assert sha(shotFile)=='b71216a666c7918ec5fabf0c54069fc28f664ea7931d147a83f93a3482813e46'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/091-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B34']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,88))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/091-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='방향을 잘 맞춰도 발이 튀는 이유를 먼저 보여 준다.',
   actions='호라이즌 제로 던에서 길과 발을 관찰한 뒤 자체 보행의 오른쪽 회전을 두 시각부터 연결해 봤다.',
   recheck='참고작 16구간과 해설 87줄, 실황 여섯 구간과 시연 52개를 대조했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='왼발을 디딘 채 도는 동작이 첫 장 비교에서 왜 빠졌을까?',
   actions='같은 동작의 다른 시각도 비교해 0.4초 뒤의 왼발 접지를 찾고, 공중의 오른발 차이는 섞어 줄였다.',
   recheck='시험과 본 촬영이 494장 일치했다. 두 영상 각각 시연 7784프레임 46704지점에서 지지 발과 점수, 경로의 변화를 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='이미 비슷한 동작이 이어질 때 바꾸지 않는 이유와 전환 전후가 함께 보이는지 확인했다.',
   actions='실황 두 구간을 바꾸고 세 구간의 확대 위치를 조정했다. 26줄을 고치고 세 줄을 다시 다듬었다. 믹스 전 구간과 인식 차이 13곳, 86개 연결부와 영문 자막 여섯 줄 수정본도 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-091'):run()
