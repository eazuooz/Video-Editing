"""Publish episode 036 only into the local review packet after the viewer and media checks."""
from package036 import *

def run():
 report=check_master()
 pins={'validation.json': '65987e314a1c4f5f280441e8707ab699a0b1a1c4b1ebe6990b349f5288145581', 'mix-readback/audit.json': '4b2bdbcfd9230061ed054aadc0a77899c311a35ff1237c75cc60030d93c2b706', 'compare.json': '2328daba4f8096227a51f9a35dc879ae8353bf108594a43d6154db6bea94ccab', 'levels.json': '69ee26274e6a14efc471ca5551e9305427bd169dee4eea9f50b1e846f16ad9c2', 'subtitles.json': '55fdc70ae0cfd7a323a044d8c7a3d742b7bc543e65f8ca2bf88ace8bff53b9b0', 'compare.jpg': '46422aa919568ee7d18ed6c71034c2b8adc2dd12f5ccad0c17a2e8e038d01c70', 'continuity.json': '6fc5917d45f46b8961993d79bcaa184aa02a431acba7d34d1683709bdab53ee3'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/036-viewer-check.json'
 assert sha(viewer)=='d614eaef6fcf03c94b57e67feec27181b46727e66742193cec2cded23f7d8a77'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==5 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='77e2f78beaaa39966560d2a17265cce19093fc713d6091dbef490dc1277ac29c'
 assert doc['files']['clean.mp4']=='d26dd5a56562087235e3fadb6bb878af31f283a4466e59ea66c3d51c06baa92b'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('036-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2,29,31]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert not cut['lowContrastCompared'] and cut['sectionFramesChecked']==1066
  assert cut['landmarks']['occluded'][1]==0 and cut['landmarks']['payoff'][1]>8000



 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='f6e6deb1149de83bcc5b48a286ae96aa5672420ae4fa9c4251bfd09dc65a5267'
 assert player['ended'] and player['decoded']==5197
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
 assert continuity['review']==[]
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==32 and len(continuity['readings'])==32 and len(continuity['joins'])==31
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,33))
 shotFile=P/'trials/036-reference-shots.json'
 assert sha(shotFile)=='081f089936730893d0db22d7667d9dd7dff2b69b629a7afec195d1cdf867a41c'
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
 assert len(runs)==19 and {i for run in runs for i in run['cues']}==set(range(1,33))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/036-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 주 경로를 짚고 먼 표식과 빛, 옆길의 보상과 도전, 다시 만나는 길로 이어진다. 가까이서 눈에 띄는 표식이 먼 목적지까지 알려 주는지 따로 확인해야 했다.',
   actions='미러스 엣지의 붉은 발판과 주황색 탑, 관을 놓친 뒤 다시 잡는 시도를 구분했다. 게임 화면 아래에는 같은 순간을 확대했다. 길의 모양과 보상이 눈에 띄는 조건은 자체 정원에서 비교했다.',
   recheck='A30의 14구간을 32문장과 대조했다. 미러스 엣지의 네 구간은 원본 667장을 60fps로 1333프레임 동안 보여 준다. 흰 옥상에서 던진 질문은 마지막에 탑과 발판의 역할을 다르게 짚어 회수한다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='시험에서 수풀 뒤 상자가 보였고 네 출구 중 바깥쪽이 나무와 겹쳤다. 처음 녹음에 발음이 모호한 부분과 6번의 클리핑이 있었다.',
   actions='길을 가리지 않도록 나무와 수풀을 옮기고 깃발, 등대, 보상, 두 사람의 위치를 다시 촬영했다. 네 문장을 다시 녹음하고 나머지 28문장은 유지했다. 18·22·30번의 발화 전체를 각각 1dB 낮췄다.',
   recheck='10.28초에 왼쪽 깃발이 빨갛게 바뀌고 12.70초에 오른쪽으로 색이 넘어간다. 나무가 등대를 가린 뒤 등불과 새가 왼쪽을 짚는다. 상자를 길 입구로 옮기자 검사 영역의 노란 픽셀이 10개에서 2763개로 늘었다. 각자 다른 길로 출발한 두 사람이 한 다리에서 만난다.',
   listenedStarts=list(range(0,87,10)),maxSeconds=10,recheckedStarts=[0,8.8,16.2,28,36.3,45.1,55.15,64.1,77.15,1.97,74.97,80.6],recheckedDurations=[5.5,6.5,6.7,8.8,8.6,9.95,7.4,9.8,9.45,3.55,4.1,3.5],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='음악이 포함된 최종 음성을 10초씩 끝까지 나눠 듣고 12곳을 다시 확인했다. 인식 결과가 어긋난 세 곳은 흰 지붕, 두 길을, 탑은으로 들린다. 31곳의 연결에서 가장 큰 발화 음량 차이는 2.688dB다. 계속 작아지는 구간은 검출되지 않았다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='네 출구의 번호와 보상 표식이 길을 가리지 않는지, 점프할 곳과 방향을 자막 없이도 구분할 수 있는지 살폈다.',
   actions='두 파일을 처음부터 끝까지 디코딩했다. 작은 화면 32곳과 원본 대비표를 보고 각 구간의 자막 양 끝과 가운데를 대조했다. 실제 지붕의 도약 장면을 표지에 썼다.',
   recheck='두 파일 모두 1080×1920, 초당 60장, 86.617초다. 한영 자막은 각각 32개다. 파일별 자막 96시점과 실험 1066프레임을 확인했다. 소리는 동일하며 −16.35 LUFS, −1.85 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-036'):run()
