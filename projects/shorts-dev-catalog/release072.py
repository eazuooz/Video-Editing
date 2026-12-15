"""Publish episode 072 only into the local review packet after the viewer and media checks."""
from package072 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '7eab20fad422110bfcbfef633b03c2b105d20b91f79882aa019eb6ec6a157f93', 'validation.json': 'f412289375d35dfcea1bd196b0dc311b60fceb73e24fbc7630a8b32a054478b4', 'mix-readback/audit.json': '170a290ac4267a774a283f99d3dae8ba8d1f809912277e10638b6c6dd8fe00ee', 'compare.json': 'bc89f577d1df5a961257628f407f0a62a837ff5f1fc4d738f451fbd53391fe86', 'levels.json': 'ad54c9439d9f0874fc66c41995eb2733ce12df2a105b7ae1225dfed5857459ec', 'subtitles.json': 'b9114013c41e2d33deb30cce9cf3f31568f4b4530401b5bb6f59cbb28ee8dda5', 'compare.jpg': '05334e02d253110d114c69b47b44849c4d232bbec9c41ffb1b9708be314e6765', 'continuity.json': '8a7b698314f5331a5d67ab8abb3298a3e6f198ce8eb9edb3f9b5fb0f8839ba01'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/072-viewer-check.json'
 assert sha(viewer)=='8102be469a8e355dbe90ccb3edfb94ec236ade0e74102699be222f43c85be22c'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='0f016e39808234335cdf372a1e931e99796ff12ba50aad258cbc75ce21483bfe'
 assert doc['files']['clean.mp4']=='8cb1c392cf44d5f15ca363e93027cf7c5f8ee4d65962cfd0708a20e7cd2c03a2'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('072-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[11, 12, 18, 19, 20, 23, 36, 39, 42, 43, 44, 45, 49, 50, 52, 53, 56, 68, 69, 70, 73, 74]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8587 and cut['frames']==10401
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[20]['stats']==[20,9,0] and marks[25]['stats']==[54,20,1]
  assert [marks[i]['stats'][1]for i in (31,32)]==[1,2]
  assert marks[42]['stats'][:2]==[10000,2719]
  assert [marks[i]['step']for i in (49,50,51,53,54,55,56)]==[4,8,6,10,11,12,12]
  assert marks[64]['stats']==[1,1,3] and marks[66]['stats']==[1,0,1]
  assert marks[70]['marks'][1::2]==[74,26] and marks[74]['marks'][1::2]==[20,20,80,80]
  assert marks[77]['stats']==[0,0,0] and marks[78]['stats']==[0,0,1]
  assert cut['motionFrames']==8587 and cut['colorSamples']==80435
  assert cut['projectedSamples']==8587==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='cc23925788d3492fb4f3c5cc31d4406c123475ee437b803b928c857215eb5ab3'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'072/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10401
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
 assert len(shots)==80 and len(continuity['readings'])==80 and len(continuity['joins'])==79
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,81))
 shotFile=P/'trials/072-reference-shots.json'
 assert sha(shotFile)=='0fac9ec9a5af262e69597d203253ebcdc67c23fd39b15fc8d60273bc9265bb57'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/072-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B13']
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
 assert len(runs)==10 and {i for run in runs for i in run['cues']}==set(range(1,81))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/072-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='슬레이 더 스파이어에서 패배해도 다시 출발하고 싶은 이유는 뭘까?',
   actions='새 카드가 들어오는 실황과 손을 비우는 수레를 나란히 설명한다. 지도 길이 바뀌는 이유와 다음 판에 실험할 조합을 남기는 방법을 연결했다.',
   recheck='참고작 열 구간과 전체 80문장을 대조했다. 일일 도전의 카드, 지도, 결과 화면과 자체 수레 실험을 구분했다. 원래 게임 장면 904장을 시간 순서대로 1,814프레임에 맞췄다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='같은 출발 번호를 썼는데 카드를 먼저 뽑으면 길이 바뀐다. 승률이 높은 카드도 초보끼리 비교하면 차이가 없다.',
   actions='같은 줄에서 꺼낼 때와 각자 뽑을 때를 대조했다. 같은 200판을 실력별 두 줄로 나눴다. 두 장을 계속 쓰던 봇은 연료가 돌아오지 않자 더 움직이지 못한다.',
   recheck='시험 촬영 688장이 본촬영과 일치했다. 두 영상에서 각각 시연 8,587프레임의 물체 중심 80,435개를 확인했다. 같은 실력으로 나누면 20%끼리, 80%끼리 같았다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='번호표와 아이템 수, 가상 승률을 들을 때 화면에서 같은 값을 찾을 수 있어야 한다.',
   actions='두 차례로 21개, 5개 발화를 다듬었다. 영어 자막은 원래 시각에 맞춰 문장 연결을 바로잡았다. 전체 화면과 확대 화면의 시점을 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-072'):run()
