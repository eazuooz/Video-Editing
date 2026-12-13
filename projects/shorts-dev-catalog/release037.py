"""Publish episode 037 only into the local review packet after the viewer and media checks."""
from package037 import *

def run():
 report=check_master()
 pins={'validation.json': 'f749e3c9176bed50398d1274318a3188827fa2736908c231ccb61ea9c81dfb91', 'mix-readback/audit.json': 'fbc2392cf8fbeb11ba757697ac50c5c06547af1d36abdfd6f8c3fba8704b8291', 'compare.json': '4843455c3d9804510fcc5c5b4d6d06da5ea43e3d7fc5bd9f333d62717f673315', 'levels.json': '93c7babd3c3532c323e08fc99412b697f113e00024a6cde66c1134eafdd94783', 'subtitles.json': '6da80f677c29d8e3c5a4641070471d5486c2635fbf2cf4f32320982b3d545f3a', 'compare.jpg': '467124730a07071584030f74f71f2221c4a0dd03b79006c941bfc8cabefa61d7', 'continuity.json': 'ae0034154dc72e08f829db60ed3aab82e91701b96c234360793d6c0a9be5bf6e', 'music-check.json': '58f821c5274ff8049be78f388e7e6a92ec9944f26bb4d284363b6918520f0da9'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/037-viewer-check.json'
 assert sha(viewer)=='85c9770ec9950274e2bec5449a17a0cf5d301762f4d9d54e1994f7cc0dad75b0'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==5 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='526d4b80b9b053d6ce0f0ff1c7fe4bda2e626af35d10a1640e8e1bab94bf9347'
 assert doc['files']['clean.mp4']=='d926b58981462f02f9f4b6a97d57e26c8fa0a7ef1b19a41897e7c36aa7b61e95'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('037-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[6,15,21,23,24]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert not cut['lowContrastCompared'] and cut['sectionFramesChecked']==1500
  assert cut['flagPixels']=={'119':[1348,0],'120':[1349,5392],'239':[1468,0],'240':[1469,5398]}
  for cue,tick,frame in [(17,60,3206),(20,60,3888),(24,60,4782),(29,180,5993)]:
   a,z=[cut['landmarks'][f'{cue}-{t}']for t in (tick-1,tick)]
   assert a[0]==frame-1 and z[0]==frame and a[1]<250 and z[1]>1200
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='47e0940ed18e492a5963ad168ef62049fa321227b7ab0df54b3cff9ecbae080b'
 assert player['ended'] and player['decoded']==6764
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
 assert continuity['review']==[[10,32.567,33.367]] and v['evidence']['continuity']==pins['continuity.json']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==32 and len(continuity['readings'])==32 and len(continuity['joins'])==31
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,33))
 shotFile=P/'trials/037-reference-shots.json'
 assert sha(shotFile)=='941a6c2f8cf4d9fa959e0a6edfb0fa0860c09c76de429d9fbb4bc3c16a961d4e'
 links=read(shotFile)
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,33))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/037-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 한 선율 위에 악기를 쌓는 방법을 들려주고, 게임의 진행 속도를 알 수 없을 때 두 곡을 어떻게 잇는지 설명한다.',
   actions='트랙매니아에서 문을 향해 달리는 모습에 맞춰 주행 실험을 만들었다. 문을 지날 때 더해진 소리를 색으로 짚고 같은 결승선에 세 가지 음악을 입혔다. 실제 게임의 음악 구현과 구분했다.',
   recheck='A31의 14구간을 32개 발화와 대조했다. 떨어져 있는 설명은 나눠 15개로 연결했다. 실제 주행 다섯 구간에서 원본 1193프레임을 한 번씩 사용했다. 첫 질문에 남은 두 박과 도착 표시의 차이로 답했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json'],pins['music-check.json']],
   observations='첫 박 안내가 셋째 칸에서 시작했고, 처음 편집한 화면에서 차 바퀴가 아래 표와 맞닿았다. 24번 발화는 주변보다 컸다.',
   actions='첫 칸으로 시작하도록 바꾸고 녹화한 화면에서 표시하는 영역을 86픽셀 내렸다. 10문장만 다시 녹음하고 24번 전체를 목표보다 2.3dB 낮췄다. 실험 중에는 해설과 배경곡을 비웠다.',
   recheck='22.48초에 낮은 음, 24.48초에 북이 더해진다. 즉시 바꾸면 두 박이 사라진다. 64.80초에 도착만 알리면 65.80초까지 두 박이 남는다. 80.70초부터는 네 음이 올라간다. 도착을 늦췄을 때 한 마디가 더 나온다. 실험음 다섯 개는 압축 뒤에도 원본과 시차가 없었다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[p[0]for p in v['evidence']['extraListens']],recheckedDurations=[p[1]for p in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='완성 음성을 10초씩 나눠 모두 듣고 열두 곳을 다시 들었다. 6·15·21·24번은 수사와 어미의 인식 표기 차이다. 23번은 사이에로 들린다. 10번에서 작아지는 구간은 문에선과 북소리도 사이의 쉼이다. 31개 접합의 최대 발화 차이는 2.514dB다. 화면 조정 전후 디코딩 음성이 일치한다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='작은 화면에서 차와 악기 표가 구분되고, 도착과 음악의 전환 시점이 따로 보이는지 살폈다.',
   actions='32곳의 축소 화면과 원본 대비표를 확인했다. 실제 주행 표지와 양쪽 파일을 대조했다. 한영 자막은 각각 32개다.',
   recheck='두 파일은 1080×1920, 초당 60장, 112.733초다. 자막 96시점과 실험 1500프레임을 파일마다 검사했다. 소리는 동일하며 −17.12 LUFS, −1.94 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-037'):run()
