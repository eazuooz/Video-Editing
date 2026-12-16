"""Publish episode 081 only into the local review packet after the viewer and media checks."""
from package081 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '474a7fc8057ba1763058e6f2fd98e6f7d2c5ccc9f53be8daa7025f82e0980a18', 'validation.json': 'aee8628ab3f3a4acfa3fdf95227d1908692409238c5e7bad75a90acb6eed28a8', 'mix-readback/audit.json': '6f04d14000a18f0f06fca5df7fa5f20c5d148dbf3bc7d379650d170540cccef7', 'compare.json': '9cd101007d9c79f97b3c2ba1b3f99dd6a364bdf44d25f89e4b683afef6f31c3a', 'levels.json': '9be0dfec0444689380d8822e07a34d78eac16813408b9135c53cb7844301b0cb', 'subtitles.json': '3e828ecc18812f130899f0cb8c3da888ebf6d2758912381838ea26dbb4098a66', 'compare.jpg': 'd14d146454f3f2c55e972ea5b618a7e18f41676a4a63b8f83826a61db16d15c3', 'continuity.json': 'e2b088365b331f5e66682f2ba0a8ae6f4b46b93e49c974d8e4a4923354257c5c'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/081-viewer-check.json'
 assert sha(viewer)=='f5f47e934c80d854e3446c88f6393c5a1dd67ee2b9767532ab42e51a1c95c78d'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='f3ec2fc97dd90474342131ef03a8b66a6a333593d1953ae6ec5b3fdd2febc577'
 assert doc['files']['clean.mp4']=='3ec6f06daf7755753b1c98115330e2dbe32c3f9807a34e4d076b4a73295576bc'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('081-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[10, 30, 31, 32, 35, 36, 38, 39, 41, 43, 52, 53, 54, 55, 56, 60, 63, 70, 78, 79, 83, 84]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7159 and cut['frames']==8415
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  def data(i):return marks[i]['stats']
  assert data(18)[6:8]==[1.,.7] and data(22)[6:8]==[1.,1.]
  assert math.isclose(data(61)[10],30/21)
  assert data(64)[10]==2 and data(70)[10]==30
  assert data(72)[6:8]==[0.,1.] and data(79)[:4]==[75,76,90,120]
  assert data(84)[2:4]==[90,120] and math.isclose(data(86)[10],30/31)
  assert data(95)[6:8]==data(98)[6:8]==[1.,1.]
  assert 0<cut['worstPatch'][0]<17 and not cut['lowContrastCompared']
  assert cut['motionFrames']==7159 and cut['colorSamples']==20879
  assert cut['projectedSamples']==7159==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='2d807dd590283995bac0816d667935174158d7e3182685c0e6f2a208c888c4a5'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'081/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8415
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 22, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==98 and len(continuity['readings'])==98 and len(continuity['joins'])==97
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,99))
 shotFile=P/'trials/081-reference-shots.json'
 assert sha(shotFile)=='7256a9eb1659fe5b180112231237a808d7b43acaca7cc29343f36463fb853a44'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/081-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B23']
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,99))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/081-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='입력은 어긋났는데 왜 박수가 맞을까?',
   actions='실제 오스의 두 원이 만나는 때를 본 뒤 직접 만든 두 로봇을 같은 속도로 움직여 손이 벌어진 쪽을 찾았다.',
   recheck='참고작의 15개 구간을 98개 발화에 연결했다. 직접 만든 규칙과 실황을 분리하고 누른 때와 도착한 때를 따로 보여 줬다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='다음 박이 딱 한 장 뒤라면 손의 움직임은 어떻게 될까?',
   actions='실제 속도로 재생한 뒤 한 장씩 비교했다. 반 박도 안 남으면 누르는 때는 그대로 두고 도착을 한 박 옮겼다.',
   recheck='유니티 시점 430장이 시험 촬영과 일치했다. 각 영상에서 시연 7,159장의 색 표본 20,879개를 비교했다. 1장과 31장일 때의 차이를 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='손바닥이 만나는 시각, 숫자와 기호, 효과음과 말소리의 균형을 살폈다.',
   actions='8개 발화를 다시 녹음하고 34개 영어 자막을 다듬었다. 표식을 가리던 라디오를 옮기고 수식 여섯 곳의 글꼴 표시를 수정했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-081'):run()
