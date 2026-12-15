"""Publish episode 060 only into the local review packet after the viewer and media checks."""
from package060 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '30af2619762f47143600cdacdc6f2bb824c0ea80309e746dfcdf4bb3ed42fad1', 'validation.json': '3358b5dabd0c9fcdb10f451d6f63d3961c6b027b18277323cc2b835f54c53f4d', 'mix-readback/audit.json': '644916ec4e1241e4560197d1d1dab02b1ca3bf8a0803a2f14f6f1545ae5ca277', 'compare.json': '17c1c49a33e2700062f01ac0dc47abf8f3a511c8d6d6f8cbafe518ff1b6f9a71', 'levels.json': 'c5f4f7a2988cb07a9051912588347ce0d389f39defecd73103ce7ecd583d5983', 'subtitles.json': '45b33b47f520c772cc390bd624b670dd57ce602a73c7a09438614f2e7d8510ee', 'compare.jpg': 'ab2e664951d6abbaa984fa1ea1e8805aece81e8773ffd519a8986122552766ee', 'continuity.json': '50503bfe0e43ad1064bd4cf39824762ebb3f9e9592930ac6fbb29b83f500e0fc'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/060-viewer-check.json'
 assert sha(viewer)=='bc25782a124e1b2f35396c30c70e8f9567d21d8a0b8e598b8fca76048a069f8b'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='a67505173f482e6a98dbfac3a7db3158ed9827be5f54bb51a0ce026ab7fcba4a'
 assert doc['files']['clean.mp4']=='04ce85e9127065eac589675bf7e5db72d9b59b74fb750902d0df70e58c0a6260'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('060-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2,9,10,11,13,15,16,24,27,28,29,39,44,55,63,64]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6948 and cut['frames']==9360
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert [marks[i]['counters']for i in (15,16)]==[8,3]
  assert marks[22]['high'][:2]==marks[22]['low']==[2,4]
  assert [marks[i]['seed'] for i in (27,30)]==[1,2]
  assert marks[45]['low']==marks[61]['low']==[2,4,3] and marks[45]['prize']==3
  assert marks[50]['low']==[2,2,4] and marks[50]['split']==1 and marks[50]['prize']==4
  assert marks[56]['swap']==1 and marks[56]['slot']==4 and marks[56]['prize']==1
  assert cut['segmentSamples']==101031 and cut['dotSamples']==7464
  assert cut['projectedSamples']==6948==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='f4378733203905402c640f3662b2f347cf9833cd8010e8a159db72c36e0cadd6'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'060/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==9360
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
 assert len(shots)==65 and len(continuity['readings'])==65 and len(continuity['joins'])==64
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,66))
 shotFile=P/'trials/060-reference-shots.json'
 assert sha(shotFile)=='788cf7d75d1517dc8333f9ed09523dd4a5c1df03c47ec1dd5275ba26b1ab24f7'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/060-reference-listening.json')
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
 assert len(runs)==37 and {i for run in runs for i in run['cues']}==set(range(1,66))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/060-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='A61이 소개한 처음 값과 숫자 소비 순서를 분리했다. 발라트로의 팩 선택과 시드 화면은 실황이며 반복 실험은 직접 만든 상자에서 진행한다.',
   actions='첫 다섯 장에서 출발해 같은 출발점으로 보석과 왕관을 다시 뽑는다. 다음에는 시계를 움직이고, 중간에 한 번 더 뽑고, 마지막으로 목록만 바꾼다.',
   recheck='참고작 25구간과 대사 65개를 37개의 연속 구간으로 대조했다. 여섯 실황 화면의 원본 2,412프레임과 확대 부위를 확인했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='상자 위 왕관이 표시와 겹치면 몇 번을 뽑았는지 알기 어렵다. 손패와 팩 후보를 섞어 세기도 쉽다.',
   actions='왕관과 표시 사이에 간격을 두고 실황은 선택지 쪽을 확대했다. 두 번의 추첨 사이에 반짝임을 넣고 보물 순서가 바뀌는지 보였다.',
   recheck='시험 촬영 578장과 본촬영을 대조했다. 판본마다 숫자 획 101,031개와 구슬 위치 7,464개를 확인했다. 효과가 4를 쓰면 진주, 따로 뽑으면 왕관이다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='숫자와 시드·덱의 전사 표기 및 행성, 일에서, 멈추면요를 확인했다. 영문은 구슬 수와 효과 추첨 순서를 명확하게 했다.',
   actions='음성은 18줄을 고친 뒤 3줄을 추가 수정했다. 최종 혼합본 156초 전체를 나눠 듣고 전사 차이 16곳을 9구간으로 재청취했다. 영문 12곳을 정리하고 양쪽 자막 65개씩 실제 시각과 대조했다.',
   recheck='같은 4번 칸에서 왕관이 사과로 바뀌고 마지막 시드가 읽힌다. 이음 64곳 최대 차이는 2.176 dB다. 자막본과 클린본 모두 9,360프레임을 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-060'):run()
