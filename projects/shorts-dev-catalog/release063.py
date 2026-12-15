"""Publish episode 063 only into the local review packet after the viewer and media checks."""
from package063 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '2320f3b2061bdea892b7bb42099e05ebc5dcca319d04b598b18358f485bdb407', 'validation.json': '60a4111d9cc224587ba5123e1b09d0f0c536906557415d0c4049e2ed8d87db5d', 'mix-readback/audit.json': 'f23655cfb901358b1831267e8d66f52307d54722ed485ee9a5ec4bfd06838bf7', 'compare.json': '9ab3f7a3289cca7f5e907a6df1f4c9cbfb51c710a3b0bade67cf218ae6575c07', 'levels.json': '9fcdedec7932c9ed8af24bc2ffa46ac9c95a22ac81a999377960111204d2b684', 'subtitles.json': '61aa7ab311cb5487354b3ac362c7dc6cd28375dce0050334826a00765b569dd2', 'compare.jpg': 'a3ac3f46eaddb0faccc3818bc8d943d273198201b360c9862e5dd2f6e16b6ca3', 'continuity.json': 'ae2991cd8a71cc85b0b87f166289ff34dfbe65f111ce0d58a4a54bad2a481ce1'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/063-viewer-check.json'
 assert sha(viewer)=='fb5a27f9285e2cffc72421e16964a08dd6063d0a604e9003472774c2cd31529a'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='1098c8aee3054801d9c360facb24106cb3c0bfba3dd5467063474b26748eafc7'
 assert doc['files']['clean.mp4']=='b17e4f665cd33d39865d5ad1fe38c4fd6886dc122a2f1003cc4df1df90ff351d'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('063-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[12, 18, 26, 28, 29, 32, 33, 36, 40, 49, 50, 55, 71, 72, 73]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8528 and cut['frames']==10568
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert (marks[29]['x'],marks[29]['y'])==(4,4)
  assert (marks[36]['x'],marks[36]['y'])==(2,3)
  assert marks[41]['y']==5 and marks[45]['y']==0 and marks[60]['heading']<0
  assert (marks[74]['linear'],marks[74]['curved'])==(4,2.5)
  assert marks[77]['linear']==marks[77]['curved']==16
  assert cut['motionFrames']==8528 and cut['colorSamples']==3797
  assert cut['projectedSamples']==8528==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='f992fbe4285fa16f36a58d7bc40419d7cc0803cd5073e2dfe7b11c5598aee6d4'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'063/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10568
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
 assert len(shots)==79 and len(continuity['readings'])==79 and len(continuity['joins'])==78
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,80))
 shotFile=P/'trials/063-reference-shots.json'
 assert sha(shotFile)=='387237eb4a173a20cc0b9e7ba017909337cdb44d2d7881c598c584e620344d91'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/063-reference-listening.json')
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
 assert len(runs)==19 and {i for run in runs for i in run['cues']}==set(range(1,80))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/063-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작 A65에서 자동차의 외곽선으로 시작해 선형 보간을 쌓고 글자와 속도에 적용한 설명을 오스의 슬라이더에 연결했다.',
   actions='지붕의 꺾임, 두 직선 사이의 빨간 점, 손잡이 한 개로 바뀌는 출발 방향을 실험했다. 실제 게임에서는 보이는 길만 설명하고 곡선의 내부 형식은 단정하지 않았다.',
   recheck='참고작 16구간과 대사 79줄을 연결했다. 떨어져 있는 비교 구간을 따로 표시하고 게임 6구간 2,040프레임과 같은 순간의 확대 화면을 대조했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='가운데 점을 꼭 지나야 하는지, 시간을 똑같이 나누면 간 거리도 같은지 따로 확인해야 한다.',
   actions='높이 여덟 칸의 손잡이에 대해 빨간 점은 네 칸이다. 손잡이를 올리고 낮춰 곡선과 직선을 비교한 뒤 같은 길을 같은 시간에 달리는 두 차를 나란히 놓았다.',
   recheck='시험 촬영 551장과 본촬영을 대조했다. 두 판본에서 각각 시연 8,528프레임의 위치, 색 표본 3,797곳을 검사했다. 부분 확대 가장자리를 지나는 커서는 위쪽 전체 화면으로 확인할 수 있다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='자동 인식이 베지에를 배지의로, 선형 보간을 선형보관으로 적었다. 완성된 음성에서 해당 용어와 26번 끝음, 60번과 71번의 쉼을 확인했다.',
   actions='원음 11줄을 바꾸고 그중 2줄을 다시 녹음했다. 전체 믹스를 18구간으로 나눠 듣고 15곳의 인식 차이를 포함한 16구간을 다시 들었다. 영어 24곳과 개별 재생 화면의 길이 표기를 고쳤다.',
   recheck='문장 연결부 78곳의 최대 차이는 1.038 dB였다. 두 판본 각각 10,568프레임과 각 언어의 자막 79개, 표지와 설명 끝 음악 출처를 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-063'):run()
