"""Publish episode 057 only into the local review packet after the viewer and media checks."""
from package057 import *

def run():
 report=check_master()
 pins={'validation.json': 'd4de4ad6c66cc2f4363a86176f0038f7b90b8e59fd46f72b5b082b6af692664c', 'mix-readback/audit.json': '9a163e129fe9147652ce2427c9006af1af6a80870cbc9316cd33ecfbaa38fb9e', 'compare.json': '6d701c920689ff4c2c20a4bfe9d806c48b3eac05d8d0cbe83b75db2559b5a86d', 'levels.json': 'bcfcf23743e9def46024753a009e641784c050c6e7a3d3f4fe6684e1c1894a4a', 'subtitles.json': '5e7b38371938d5313c47ad9d5354561d61a297d46407a68ed5f22fd61747646e', 'compare.jpg': '83d93897acff5542ea7325fca1950b0c0ad5b756adf6b1f1867f1568f718f4ef', 'continuity.json': 'c8ad8b7be2f28561d3e4bf2da31442e4e257c3555490467c40f002e5a7daa6f4'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/057-viewer-check.json'
 assert sha(viewer)=='05b73e40301def9d06b83073bc890d525f203b768ed257a56c81ddd0e1f677b1'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='91602e0cd5da42fd90cc15832e4772e3f191db7df628b78e79b856af07e7facc'
 assert doc['files']['clean.mp4']=='f82d81f9a95c07792a4e86a4c9cc2efbb8255fcff73ee5d2b2b9ed0ed3f964f1'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('057-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1,18,23,29,30,31,32,35,36,43,46,52,58,61]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7007 and cut['frames']==9054
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[36]['left']['dots']==[.5,.5,.5,-.5] and marks[36]['left']['value']==.25
  assert marks[38]['left']['weights']==[.103515625,.5]
  assert marks[42]['left']['plain']==2 and marks[43]['right']['plain']==-1
  assert marks[46]['left']['value']==marks[46]['right']['value']==.25
  assert marks[58]['countA']==marks[59]['countA']==37 and marks[59]['countB']==marks[60]['countB']==5
  assert cut['projectedSamples']==7007==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='cbe56893d65af669a1e2c7b9eab74f0a70d54f3240daf6d00a0ca4328344b977'
 assert player['ended'] and player['decoded']==9054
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
 assert len(shots)==62 and len(continuity['readings'])==62 and len(continuity['joins'])==61
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,63))
 shotFile=P/'trials/057-reference-shots.json'
 assert sha(shotFile)=='f9aea873670c46b3b89c2089fd43bbc45cfc274c88d3c02ef5dd00fbffbe3c79'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/057-reference-listening.json')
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,63))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/057-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='A56의 밝기, 무작위 방향과 내적, 합산, 높이 지도와 생성 지형을 대조했다. 네 수를 그대로 더하면 경계에서 높이가 다르다.',
   actions='꼭짓점에서 점까지의 변위로 방향을 통일했다. 가운데와 경계에서 네 내적을 구하고 비중을 바꿔 섞는 이유를 수치로 보였다.',
   recheck='참고작 16구간과 62문장을 연결했다. 발헤임 실황 여섯 곳은 2,047프레임이다. 구체적인 수치는 Unity에서 재현한 지형으로 한정했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='초기 표식이 아래에 걸렸다. 실황 확대본 두 곳에서는 발이 화면을 벗어났다.',
   actions='지형의 앞뒤 폭을 조정해 표식을 안으로 옮겼다. 실황 확대 범위와 중심을 바꾸고 물가 시야와 걸을 때 발의 위치를 따로 확인했다.',
   recheck='고친 시험 장면 401장이 본촬영과 같았다. 판본별 시연 7,007프레임에서 표식을 대조했다. 두 칸의 경계 높이는 0.25로 같았고 단면의 물가 교차는 37회와 5회로 끝났다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 어절, 네 수와 섞는 비율에 재녹음이 필요했다. 자동 전사에는 수사, 발헤임과 네 값 표기 차이가 남았다.',
   actions='바뀐 대사와 같은 목소리로 문제가 있던 줄만 다시 생성했다. 구간을 나눠 전체 믹스를 듣고 전사 차이 14곳과 말끝, 최대 이음 차이를 포함한 14구간을 다시 들었다.',
   recheck='비율과 내적 부호, 0.25와 교차 수가 들린다. 61곳의 이음에서 최대 차이는 1.351 dB다. 자막과 클린 각각 9,054프레임의 디코딩 음성이 같고 한영 자막 62쌍이 일치한다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-057'):run()
