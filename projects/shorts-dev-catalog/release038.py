"""Publish episode 038 only into the local review packet after the viewer and media checks."""
from package038 import *

def run():
 report=check_master()
 pins={'validation.json': '777cbb9cf381643c600e4cc0f8c6d24ca8db5dc13159b9e9b2b5fcedc56a9184', 'mix-readback/audit.json': 'e7d6e2f9e6cb2763d9bff311d212cb6dc8307a15bb667de3c148c3b8e6be192a', 'compare.json': '2efac7eb8ae3b15ab1ea38f30b1d657822b233a95dd80d60a1bf0dd8a69a44a2', 'levels.json': '3249da66bd325518e54e66108249212030a60ff82d9b76395cd8321b45d48cff', 'subtitles.json': '8d84b89bea334a4b5ffa29ec84796f1fe1d5d24f25af6e367a75bb1b726a327c', 'compare.jpg': 'fb02976bc9d0f6bcc17922c89db2ff14a6e4566c25a7ed9c32ce3ebf06bfb395', 'continuity.json': '52cd7cc280fb2aacdacd4f3a3dd05018c197c44347ca95832877333230f2e816'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/038-viewer-check.json'
 assert sha(viewer)=='e78794c0f81e02f7e2248ea6dd69cf82497f8a3a311b6e57a236b31f3049ca95'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='dc221f24cec26b9bc6155edf8060752a385760fd25f7bf15f50f061ea8977e4c'
 assert doc['files']['clean.mp4']=='d53aa14ad3777a1cdc07ee739049a5908038684ed920bb74dce0c5850cb2c505'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('038-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[6, 16, 19, 26, 29, 42, 44, 45]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==2013
  assert cut['landmarks']['thin'][1]+50<cut['landmarks']['dense'][1]
  assert cut['landmarks']['day'][1]>cut['landmarks']['night'][1]+75
  assert cut['landmarks']['light'][1]>cut['landmarks']['shade'][1]+10
  assert cut['landmarks']['nearest0'][1]<cut['landmarks']['nearest1'][1]<451
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='409e719cfc9e30e2ab68438edd6ba5e0dfceaa05494afcb51ed93385302ca949'
 assert player['ended'] and player['decoded']==10315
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
 assert len(shots)==60 and len(continuity['readings'])==60 and len(continuity['joins'])==59
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,61))
 shotFile=P/'trials/038-reference-shots.json'
 assert sha(shotFile)=='e2e05f005dc4c80f8925691cf1c4cba23b4ffd6eea97cc34cea23934d9ae221b'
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
 assert len(runs)==37 and {i for run in runs for i in run['cues']}==set(range(1,61))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/038-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 멀리 있는 하늘의 움직임과 입체 구름을 그리는 과정을 따로 다룬다. 사진처럼 보이는 하늘에 왜 두께까지 계산해야 하는지 한 질문으로 묶었다.',
   actions='호라이즌 제로 던에서 달릴 때와 고개를 돌릴 때를 구분했다. 탑과 하늘 사이에 거리가 생기는지 비교한 뒤, 납작한 판을 옆에서 보고 같은 자리에 두께를 더하는 시연으로 연결했다.',
   recheck='A33의 13구간과 C46의 18구간을 순서대로 대조했다. 서로 떨어진 대응 구간은 나눠 37줄로 연결했다. 실제 게임 다섯 구간은 원본 380장을 757프레임 동안 보여 준다. 마지막에는 구름 뒤에 가려진 산이 다시 나온다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='시험에서 가까운 깃발이 사라졌고, 부드러운 구름 무늬에 사각 경계가 남았다. 25번 녹음에서 첫마디가 잘렸다.',
   actions='카메라의 깊이 값을 초기화하고 반복 무늬의 경계를 맞췄다. 탑이 구름 위로 올라오는 모습을 추가했다. 여덟 문장을 새로 녹음하고 52문장은 원음을 유지했다. 104.017초 직전 문장을 1.4dB 낮추고 두 영상 트랙의 시각과 압축 데이터가 같은지 대조했다.',
   recheck='가까운 깃발과 산이 각각 180픽셀과 18픽셀 움직이는 동안 하늘 표식은 고정된다. 파란 점이 오른쪽 칸으로 넘어가기 전에 이미 오른쪽 점이 더 가깝다. 산에서 오는 빛은 같은 계산식으로 얇은 곳에서 67%, 두꺼운 곳에서 14%가 남는다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='하늘과 배경이 비슷한 색이라 선과 구름의 경계가 보이는지, 빛의 경로와 자막이 겹치는지 확인했다.',
   actions='각 파일을 전부 해독해 프레임 시각과 소리를 대조했다. 375픽셀 화면에서 각 문장과 실험 결과를 확인했고 시작 화면에 실제 게임 표지를 연결했다.',
   recheck='두 파일 모두 1080×1920, 초당 60장, 171.917초다. 한영 자막은 각각 60개다. 파일별 자막 180시점과 실험 2013프레임을 대조했다. 소리는 동일하며 −16.50 LUFS, −1.95 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-038'):run()
