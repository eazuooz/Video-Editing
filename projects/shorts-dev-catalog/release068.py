"""Publish episode 068 only into the local review packet after the viewer and media checks."""
from package068 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '727bc58ea4fb0d2457992aaaa281b4c87f8e4ca1e181069f32aeb3ade5b37793', 'validation.json': '40e3f3650bd839236df85264451020f866062d76478a28bf613360a251238e35', 'mix-readback/audit.json': '1e988754d060a681aeb5f8da9022a5a8375aa0015b059400917ea7f0bb832d02', 'compare.json': 'f8324c5adc4ab0fb1c26c733332295e6be9e6a118c402bbacf917b61049561fc', 'levels.json': '48043e49ac69b2bae1437e8b5e6f20b389f6432adccfc5f1d941719513938f50', 'subtitles.json': '4a666ee3a6966cd7334d7e5210b6c3635b67d79c7283de75162ca798b5ed4cde', 'compare.jpg': '6eb6d938f52687782f583021336678216ecd5f4f55c2ce2de1e8fca733254832', 'continuity.json': '2db631130ce112fc8c60eb3a36072455c73e33f8efeced5ad5619c41ee87d3a8'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/068-viewer-check.json'
 assert sha(viewer)=='aa24e7e0c388f2211502453204f52f6965bcb08af6f440b4094941fc9c4e42fc'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='d40ece15e14a1e5ddad444875d2b65d7db03f8ebab1a0df7fae49ad58523724e'
 assert doc['files']['clean.mp4']=='1fa052971ca34fd34d45667680f808bef65188e7e0722d095d0753440c4d0646'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('068-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 5, 7, 13, 18, 19, 20, 28, 32, 33, 34, 39, 42, 43, 51, 52, 53, 55, 58, 65, 67, 68, 69, 80, 81]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8882 and cut['frames']==10613
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[13]['slots'][5]==0 and marks[17]['slots'][5]==16 and marks[22]['slots'][15]==17
  assert [sum(marks[i]['lit']) for i in (5,28,41)]==[8,9,8]
  assert marks[33]['count']==2037 and marks[43]['turns']==4085
  assert marks[53]['parts']['4'][:2]==marks[63]['parts']['4'][:2]
  assert marks[67]['rank'][4]==7 and sorted(marks[67]['rank'])==list(range(16))
  assert all(a+b==1 for a,b in zip(marks[75]['lit'],marks[76]['lit']))
  assert marks[81]['count']==marks[82]['count']==2048
  assert cut['motionFrames']==8882 and cut['colorSamples']==142112
  assert cut['projectedSamples']==8882==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='6dbf2071ac8241ffcf43828d2387523a955df2d738a561871b1afab0962f19b7'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'068/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10613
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
 assert len(shots)==82 and len(continuity['readings'])==82 and len(continuity['joins'])==81
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,83))
 shotFile=P/'trials/068-reference-shots.json'
 assert sha(shotFile)=='24761e34592c219c0642c2f524b18562bc46aff755f8c894a51fee0f40406707'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/068-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B09']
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
 assert len(runs)==17 and {i for run in runs for i in run['cues']}==set(range(1,83))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/068-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='각자 절반의 확률로 뽑는 일과 전체에서 딱 절반만 뽑는 일은 왜 다를까?',
   actions='줄어드는 실황에서 자체 축제장으로 옮겨 이름표에 빈칸이 생기는 순서부터 보여 줬다. 9개와 2,037개가 켜지는 두 실험을 따로 했다.',
   recheck='참고작 17구간을 82문장에 대조했다. 실황은 여섯 구간 1,731프레임이다. 순위 예제는 직접 만든 실험이고 같은 확률을 줘도 두 조합만 가능한 조건을 보였다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='명단을 섞는 방법을 소개해도 어떻게 겹치지 않게 딱 여덟 자리를 가르는지 바로 보기 어렵다.',
   actions='다섯째 칸에 표식을 달고 첫째 줄에서 한 칸 미는 움직임을 거꾸로 되짚었다. 네 차례 변환 뒤 1행 3열인 순위 7이 되는 모습과 원래 풍선 자리를 비교했다.',
   recheck='시험 촬영과 본촬영 638장이 일치했다. 두 파일 각각 8,882프레임에서 142,112곳을 대조했다. 앞뒤 여덟 개의 겹침이 없고 큰 판도 어느 쪽이든 2,048개가 켜진다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='이전 질문에 답하는 사이 다음 실험 질문이 먼저 나왔다. 일부 어미가 짧고 영어 문장 사이 연결이 어색했다.',
   actions='안내 30~32번을 조정해 원을 반으로 나눠 답한 뒤 다음 실험으로 넘겼다. 원음은 두 차례에 걸쳐 27개와 9개를 수정했다. 영어 자막 14곳을 손봤다. 최종 믹스를 전부 나눠 듣고 인식 차이 25곳을 포함한 16개 구간을 다시 들었다.',
   recheck='연결부 81곳의 평균 발화 음량 차이는 최대 1.333 dB다. 34와 39의 말끝이 짧고 게임 이름은 비슷한 소리로 인식된다. 두 파일에서 오디오가 일치하고 한영 자막 82개씩, 표지 3종 비율, 설명 끝 음악 출처를 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-068'):run()
