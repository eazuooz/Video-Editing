"""Publish episode 040 only into the local review packet after the viewer and media checks."""
from package040 import *

def run():
 report=check_master()
 pins={'validation.json': '64e965623847d5e078fb1f139e81fe97fff244279255c9727e1e8adb2c478eac', 'mix-readback/audit.json': '2f88796ad1b33f1eefce69e0da9e267fd2dfedeeaf1756bcd7bf9e95fef8a855', 'compare.json': 'a99fe6615cc46454e57925922f2d790832eb5283471e4ab8e4b731b679f41d49', 'levels.json': '6eed5241d07eabb69584e90d1a59fcf04f739a5dda48901b7173a5abe978acdf', 'subtitles.json': '2ec3c89562bd1eeea403ae1468da0519af0b74d2aafb2a88f74fa1e6bea1dd56', 'compare.jpg': '26cf8c5e541b611494ee73ea8f64fd93145235c5ec71d50e8dea9d2c9d1a655d', 'continuity.json': '9cc8180575340aa6b664cd495c681ae615830b4890bb0355a110654edc4f8ff7'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/040-viewer-check.json'
 assert sha(viewer)=='d2b92e4636df8161c76c7877232326b9cd86a42ddc60921a76a620c2132fdcef'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='9b6d54bcb9d829bae20b4b47dc5913bfa095c82dd28d27362b5fe297678e4f7e'
 assert doc['files']['clean.mp4']=='d6d94d93e1343aa790090885e061f4a62d7fea670e5f8613372057e9ab9d4658'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('040-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 7, 24, 25]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==5115
  landmarks=cut['landmarks']
  assert landmarks['33'][1:]==[47000,0,39300,0] and landmarks['24'][1:]==[31333,0,47000,0]
  assert landmarks['11'][1:]==[19500,0,19500,0] and landmarks['12'][1:]==[19500,0,7000,0]
  assert landmarks['19'][2]<10000<landmarks['19'][4] and landmarks['23'][2]==landmarks['23'][4]
  assert landmarks['32'][1:3]==landmarks['32'][3:]
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='90cf6b0b78483aed3433ec7bd2df571a9dbff61e6041c7c162ae99c2144156d5'
 assert player['ended'] and player['decoded']==5556
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores=dict(comprehension=23,visualEvidence=19,direction=14,continuity=14,demonstration=9,accuracy=9,audioCaptions=4)
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==35 and len(continuity['readings'])==35 and len(continuity['joins'])==34
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,36))
 shotFile=P/'trials/040-reference-shots.json'
 assert sha(shotFile)=='e5b2a064ba7030ca2e9a64403e8911bbc461d3d39a5f8e1b03585861b82ee34b'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/040-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=pair['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,36))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/040-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 달리는 속도부터 시작한다. 셀레스트에서 발판 위까지 못 가서 옆에 매달리는 장면을 먼저 보여 주고 더 높이 뛰면 해결될지 묻는다.',
   actions='높이와 체공 시간이 같아도 가로 속도로 결과가 달라지는 것을 비교한다. 한 칸을 지나칠 때는 공중에서 감속한다. 실제 플레이에서 어느 버튼을 눌렀는지 추정하지 않았다.',
   recheck='A35의 13구간을 35문장과 대조하고 이어지지 않는 장면을 나눠 15개 범위로 표시했다. 실제 플레이는 네 구간 441프레임이다. 셀레스트의 초기 상승 유지와 모형의 이른 감속을 분리해 설명했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='처음에는 낮은 천장과 가시 사이에서 캐릭터가 화면 끝에 걸렸다. 다시 녹음한 21번 질문의 첫마디가 빠졌다.',
   actions='두 장소에서 인물을 따라 구도를 수정했다. 여덟 문장을 다시 녹음한 뒤 21번만 한 번 더 고쳤다. 앞뒤 문장과 연결해 다시 확인했다.',
   recheck='두 파일 모두 시연 5,115프레임에서 두 선수의 발밑 점을 검사했다. 3.13 m와 4.70 m에 착지하다 아래쪽만 공중에서 감속하면 3.93 m에서 목표에 닿는다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='처음 합성한 화면에서 고양이가 오른쪽에서 들어오는 발판과 겹쳤다.',
   actions='고양이를 왼쪽 아래로 옮기고 발판과 주자가 만나는 순간을 다시 보았다. 375픽셀 표본 35장과 표지, 자막과 음성의 연결을 확인했다.',
   recheck='두 파일 모두 1080×1920, 초당 60장, 92.6초다. 한국어와 영어 자막이 각 35개다. 파일마다 105시점을 대조했다. 디코딩된 소리는 같고 음량은 −16.45 LUFS, 최대 피크는 −1.97 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-040'):run()
