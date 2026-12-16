"""Publish episode 087 only into the local review packet after the viewer and media checks."""
from package087 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'a371dcf61eed8eec579ad229d0b967485ac1aa848bbaef4a36cc6b6d22d2c396', 'validation.json': 'f23121b965c4b925221613d009a6508a034ef591688766fc93cfbff8532df0fb', 'mix-readback/audit.json': '7e616565cc0b8565848a704d27f30c01bb25a662457be185c41904d03c27e272', 'compare.json': '11a0572d47436ec00ab0ddd54bf17a8a61e039d496d43b59877643c031d7ca43', 'levels.json': 'f7e882751d19c413c915ccf53112d450efc2107adbd470b677276635772c4bac', 'subtitles.json': '7506fe9d848cd5e44f1613358167cb80bda0c164382d4044b666af4dcefd872f', 'compare.jpg': '803f09731a56c6aacb47903e48a3cc0f1dd35ebfdc957fa6b7758e09f08d54a1', 'continuity.json': '03eeb5470a907b325d0f895623df7075091d6d9fb14eea44b55d80bc24a7a50a'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/087-viewer-check.json'
 assert sha(viewer)=='047a52085d93dea333517e94428f88755f802ac5af94a31284475310cc9b1706'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='710369968c32191a6bbf0add8101300bdc817bf50f11f6a63318eab0f10793cb'
 assert doc['files']['clean.mp4']=='211a77a9d974cb808239ffe8fa4ffb0befa7157e1e5f704d19b840a002a3d3d5'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('087-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5, 21, 23, 31, 32, 34, 36, 40, 41, 42, 45, 47, 49, 53, 54, 58, 60, 64, 65, 66, 71, 74, 75, 82]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7529 and cut['frames']==8513
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  def eyes(i):
   m=marks[i]
   return m['step'],m['visibleA'],m['visibleB']
  assert eyes(7)==(0,True,False) and eyes(15)==(3,True,True)
  assert eyes(27)==(5,True,False) and eyes(29)==(6,True,True)
  assert eyes(39)==(3,True,False) and eyes(40)==(4,True,True) and eyes(42)==(9,True,True)
  assert eyes(50)==(12,False,True) and eyes(55)==(16,False,True) and marks[55]['b']==10
  assert eyes(60)==(19,False,True) and marks[60]['a']==17
  assert marks[66]['record']==12 and eyes(69)==(19,True,True)
  assert marks[75]['record']==14 and eyes(77)==(19,False,True)
  assert marks[81]['age']==3 and marks[81]['limit']==5 and eyes(81)==(15,True,True)
  assert marks[83]['limit']==7 and marks[83]['age']==7 and eyes(85)==(16,False,True)
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==7529 and cut['colorSamples']==20956
  assert cut['projectedSamples']==7529==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='36aa3d9a86c3f1bf5d6a2bab37559dcc1b236b81af3f22d71e4d15eb792c2e99'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'087/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8513
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8512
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
 assert len(shots)==85 and len(continuity['readings'])==85 and len(continuity['joins'])==84
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,86))
 shotFile=P/'trials/087-reference-shots.json'
 assert sha(shotFile)=='4bcc16a6a6e2f3bfb7e46f1dd7538e3e6b32f1374f8021a67a7e5ed3f17da67a'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/087-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B29']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,86))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/087-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='먼저 봤던 파랑이가 벽 뒤로 숨었는데 어떻게 상대 사진에 찍힐까?',
   actions='기둥 사이로 지나가는 한 사람을 짚고, 서로의 렌즈가 보이는 순간을 두 대의 카메라로 비교한다.',
   recheck='참고작 16구간과 해설 85줄을 대조했다. 실황 여섯 구간과 Unity 실험 37개로 같은 위치와 다른 시각을 나눴다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='상대 화면에서 여섯 장 전 모습을 찍은 사진이 서버에는 언제 도착할까?',
   actions='사진 속 10과 서버의 기록 12를 연결했다. 신호를 받은 19에서 일곱 칸과 다섯 칸을 되짚어 사진 한 장의 결과가 달라지는 이유를 보였다.',
   recheck='시험 395장이 일치했다. 자막본과 클린본 각각 시연 7,529프레임에서 20,956개 지점과 표시 상태를 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='전달과 표시를 나눠 지연을 계산했다. 마지막에 먼저 본 이점과 나중에 사진에 찍히는 불리함이 한 원인에서 나온다는 점을 확인했다.',
   actions='음성 13줄을 고친 뒤 그중 4줄, 2줄을 차례로 다시 다듬었다. 영어 자막 55줄의 표현을 고치고 같은 시각에 표시되는지 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-087'):run()
