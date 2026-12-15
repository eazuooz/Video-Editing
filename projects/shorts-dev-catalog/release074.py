"""Publish episode 074 only into the local review packet after the viewer and media checks."""
from package074 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '86853cb3db5c105ed6d3eb86e607f5c6c180b628f4370bd46c8b06a74132582d', 'validation.json': 'a9be929d5b26a4eb0f2002175bdd90d35421af0ccdd09c6590fc19fa67e14ccf', 'mix-readback/audit.json': 'a031aa7414c2720f581200055b76695e9af5a24631e8b6fc06a397ac97fa3993', 'compare.json': '5b53735ee180fd94b8d197e71426aee9debbc60dbfcd8122f5a0c6f5076b892e', 'levels.json': '34050ebd236264c55b5f6efd9b0cc823a1cfb559fefba20be0fb27761eda87ec', 'subtitles.json': '4800b39509b5163ff5359eb2c27fd428386e0f507d3c73874661b9b2515bf47b', 'compare.jpg': '0a6b0d1a81f3921ec05e1b3a91ffefc7faaa61be3f5e93d598a138f6249a18a6', 'continuity.json': '778dc1ea41be39966766ddee25d8239199ae385d68561dab7c3c8a1c86ee0905'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/074-viewer-check.json'
 assert sha(viewer)=='d9ab15119c9d6aed470ac3f938b59d808153b279b4cf1c658d12b35d36c355ed'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='a0ed68f8f169ad8a534cb2d0cc0acde2478a8884975048e0dc852821be52c0b9'
 assert doc['files']['clean.mp4']=='cbdd6d5d73018f6103b2a5d9aca3eb2d325721df65b9bcabb96dfc294c4ff963'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('074-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1, 14, 21, 24, 25, 29, 32, 35, 37, 42, 46, 47, 56, 58, 64, 66, 67, 76, 78, 88, 89]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8999 and cut['frames']==10782
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[22]['stats']==[-.52,1.56,1.56]
  assert [marks[i]['stats'] for i in (29,30,31,32)]==[[1,0],[1,1],[1,2],[1,2]]
  assert marks[37]['stats']==[1,3,4]
  assert marks[39]['stats']==[.5,1.] and marks[42]['stats']==[.25,.5]
  assert abs(marks[45]['stats'][0]-.52**.5)<1e-7 and marks[46]['stats']==[1.]
  assert marks[59]['stats']==[10,5]
  assert [marks[i]['stats'] for i in (60,64,65,66)]==[[0,10],[1,9],[7,3],[8,0]]
  assert marks[70]['stats']==[8,10] and marks[71]['stats']==[18,10] and marks[74]['stats']==[2]
  assert [marks[i]['stats'] for i in (82,84,86,88)]==[[1,120,21],[1,120,-1],[1,120,14],[8,120,-1]]
  assert marks[92]['stats']==[20,0]
  assert cut['motionFrames']==8999 and cut['colorSamples']==108231
  assert cut['projectedSamples']==8999==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='75d26280ef7c15937a518d4d75954d3a508f5feeb62fc10cfb2d3548ac301a39'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'074/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10782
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
 assert len(shots)==92 and len(continuity['readings'])==92 and len(continuity['joins'])==91
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,93))
 shotFile=P/'trials/074-reference-shots.json'
 assert sha(shotFile)=='2dda325dd6aaddbbed4e2b1d723674678abed9c83cfc0b80d196f4912fb88e3a'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/074-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B15']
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
 assert len(runs)==13 and {i for run in runs for i in run['cues']}==set(range(1,93))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/074-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='타이니 앤 빅에서 돌을 잘랐을 때 원래 보이지 않던 돌의 속은 어디서 생길까?',
   actions='원하는 자리에 선을 긋는 실황을 본 뒤, 케이크 윗부분을 먼저 들어 올려 왜 안이 비는지 보였다. 옆면을 나누고 열린 두 입구에 새 면을 붙여 답한다.',
   recheck='참고작 13구간과 92문장을 연결했다. 여섯 구간의 실황 1,783장을 한 장씩 원래 시각에 대응시켰다. 별 모양 실험은 한 가지 구현 예시이며 실제 게임 코드로 단정하지 않는다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[timeline['line26'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='아무 세 점이나 이으면 될까? 눈으로 봐서 제대로 잘렸는데 왜 공은 멈출까?',
   actions='첫 삼각형 안에 점이 들어오면 별의 홈을 덮는 반례를 보였다. 충돌 범위를 칼질 전 모양, 조각별 모양, 볼록한 껍질, 여덟 기둥으로 바꿔 가며 같은 경로를 비교했다.',
   recheck='시험 620장을 본촬영과 대조했다. 양쪽 파일 각각 시연 8,999프레임에서 108,231개 위치를 대조했다. 조각 사이의 공은 21번째, 별의 홈에서는 14번째 단계의 막힘이 각각 해결된다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='갈색 줄을 가리키는 말이 모호했고 마지막 실황으로 넘어갈 때 목소리가 커졌다.',
   actions='처음 18문장과 추가 두 문장을 고쳤다. 첫 편집 후 26번 끝음이 잘려 한 줄을 다시 녹음하고 13프레임을 더 확보했다. 영어 자막 5개는 표시 시간이 짧아 표현을 줄이고 시각을 보존했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-074'):run()
