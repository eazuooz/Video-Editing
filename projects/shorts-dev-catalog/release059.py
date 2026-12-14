"""Publish episode 059 only into the local review packet after the viewer and media checks."""
from package059 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'b29f4e6253bbc7c41214f4469d96d6c3e7d179de0b6e793a24d6e37a79c817db', 'validation.json': '9d092f74602a47df9bf826c665de80f63e48f85be5a9202a7480ebfa6d0885bf', 'mix-readback/audit.json': 'a6ade8e12eff0e039817bc241ebca68b38f335cc8efef0f3ed7cf9915524e6a9', 'compare.json': 'b909b2ef6bb80a8906af22ab0d7edf51cacd7720fcc1b514aecd54c087e5fc49', 'levels.json': '9c9d37c2ab81dc939e32f6b18ad8d2ffca6db0f76bc2d7997b61d3d971608eff', 'subtitles.json': 'fca9365fba3c3fade1cf0864a144bdcdec58c9efaa510ae8576eafb3117e69d6', 'compare.jpg': '592afd6a33e35db2c24bacf7228d55c47a7839e1e77294e105e0c7b5c3e8249d', 'continuity.json': '9a4bd0e610a61399945c268368500a8e93bbd797689b4609830ffec1a410c2ed'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/059-viewer-check.json'
 assert sha(viewer)=='d5de6acd659d1c454b8067ddc3a64e0bbe4068a5d5969dcd255071d6bbe3dd1d'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='b4e2cb2cc41623a9d5cf7df8efb041a52edab65b8365a53d1a32e9c361dfd5cf'
 assert doc['files']['clean.mp4']=='2fab4b789536185a7ec5d3ba2779fe01e1a1a4c88265e46d2533292c651a25c8'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('059-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5,6,7,15,20,21,24,30,38,39,40,42,44,45,46,47,48,52,54,56,58,61]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6731 and cut['frames']==9011
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[25]['ore']==3 and marks[32]['ore']==0 and marks[32]['apples']==5
  assert marks[39]['digits']==[2,5,1,8] and marks[40]['digits']==[2,7,1,0] and marks[43]['digits']==[2,5,2,9]
  assert marks[48]['valid']==0 and marks[48]['total']==9 and marks[48]['digits']==[2,6,1,8]
  assert marks[54]['valid']==1 and marks[56]['digits']==[5,2,1,8] and (marks[56]['island'],marks[56]['apples'])==(5,2)
  assert marks[60]['digits']==[2,5,1,8] and (marks[62]['island'],marks[62]['apples'],marks[62]['ore'])==(2,5,0)
  assert cut['segmentSamples']==122787 and cut['projectedSamples']==6731==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='39e63866580c2e4e48f78b9b79183081bc5ce819768ae32a37509b7d6af91697'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'059/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==9011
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
 assert len(shots)==64 and len(continuity['readings'])==64 and len(continuity['joins'])==63
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,65))
 shotFile=P/'trials/059-reference-shots.json'
 assert sha(shotFile)=='c32ae794b3eb41330e8dbe337e5be60f9701e102bcaa041ef7afcdbd45bfa2d2'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/059-reference-listening.json')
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
 assert len(runs)==34 and {i for run in runs for i in run['cues']}==set(range(1,65))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/059-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='A60에서 기록 방법과 보관할 정보, 검사와 복원의 차이를 살폈다. 실제 팩토리오의 채굴과 자체 종이 암호 실험을 구분했다.',
   actions='사과는 다섯 개 돌아와도 광석이 안 돌아오는 까닭을 두 칸으로 설명한다. 옛 게임의 기록 위치와 고정된 시작 장소도 짚는다.',
   recheck='참고작 22구간을 새 대사 64개와 대조했다. 연속으로 볼 수 있도록 34개로 나눴다. 실황 여섯 곳의 2,280프레임과 상세 화면이 같은 시각이다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='섬과 사과 두 숫자가 교차할 때 바탕에 묻혔다. 선착장과 광산 표식이 동선을 가리고, 확인 숫자가 질문보다 빨리 보였다.',
   actions='두 숫자를 다른 색 조각에 올리고 설명 위치와 답을 내보내는 시점을 고쳤다. 한 칸 오류, 자리 바꿈, 종이 두 장을 나눠 보였다.',
   recheck='수정 후 시험 촬영 631장과 본촬영을 비교했다. 판본마다 숫자 획을 122,787번 대조했다. 2618은 새 합 9에서 걸린다. 5218은 통과해 5번 섬에서 사과 2개로 바뀐다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='빠진 광산 단어와 사라지는 말끝 및 강조를 확인했다. 영문 네 곳은 맥락을 보충해야 했다.',
   actions='두 차례에 걸쳐 16개와 6개 대사를 다시 받았다. 최종 음성을 전부 나눠 듣고 전사 차이 22곳과 이음을 포함한 12구간을 재청취했다. 영문 20·24·44·51번의 표현을 고치고 시각 64개를 대조했다.',
   recheck='광석 3개와 사과 5개가 구별된다. 종이 1과 2를 더했을 때 각각 8과 9가 된다. 이음 63곳에서 최대 음량 차이는 1.004 dB다. 두 판본에서 각각 9,011프레임을 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-059'):run()
