"""Publish episode 039 only into the local review packet after the viewer and media checks."""
from package039 import *

def run():
 report=check_master()
 pins={'validation.json': 'f90dcd8d0f7f3a1e986223007320cea303286a893c0a3d5aa3003293f15270aa', 'mix-readback/audit.json': 'f5f223cd836a227442381b261c5a557aa95e905cb895368a5adb37810a61e82b', 'compare.json': '1abc343b787289653c3f0f7637b1794e6b07b81ca5e7e89125f91fa6cfb43a7c', 'levels.json': '7641b77600c6d5f2699cd130efab00f05a18497def141d2d386976bf930f278a', 'subtitles.json': '8dfdb12ce151b1d153174889516665e8a7949b6808bb355d93d8b9c35f8769b6', 'compare.jpg': 'c0cd4307ddfba6f99744042bdc1450a3209afb53172d1de8e9632437ab30eb38', 'continuity.json': '5f0e9e2bf7563371186c2cb864f8d1a817258f4f2b7ed0263d94df3e106a0372'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/039-viewer-check.json'
 assert sha(viewer)=='9ac86d13e635b39e588ceb2dab88c3b21e72f2f7cece319c8ffd503159297ed9'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='d69598380973bd190f2754634353cf4632a295e230a0bf07ca386e66f632c380'
 assert doc['files']['clean.mp4']=='373064def5f967453f2b8d84b9b2caa4ff580e7fc852b09c35eb3eee400bead8'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('039-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[14, 23]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==2649
  landmarks=cut['landmarks']
  assert landmarks['clocks']==[652.32,565.92,393.12]
  assert [landmarks[k][1] for k in ('20','24','33')]==[0,1,0]
  assert landmarks['wall20'][1:]==[0,-1] and landmarks['wall21'][1:]==[1,-1]
  assert landmarks['wall99'][2]==-1 and landmarks['wall100'][2]==1
  assert landmarks['late66'][1]==199 and landmarks['late67'][1]==200
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='d5c8ea9747f712c053af6ba5284756e22e65666efadb6a8c17f2ab0c8827d927'
 assert player['ended'] and player['decoded']==5616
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
 shotFile=P/'trials/039-reference-shots.json'
 assert sha(shotFile)=='037114ffce3a76d7d088f27f8af950bda5b7b45e8422f6fc57114c27b0bcf7a9'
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
 assert len(runs)==14 and {i for run in runs for i in run['cues']}==set(range(1,36))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/039-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 상대 위치가 늦게 전해지는 과정부터 시작했다. 이번에는 폴가이즈에서 꼬리를 잃은 장면을 먼저 보고 다른 화면에는 무엇이 보였는지 묻는다.',
   actions='게임의 꼬리 알림과 대사를 맞추고 술래잡기로 바꿔 세 시각의 차이를 설명했다. 먼저 결과가 바뀌는 것을 보여 주고 지연 보상이라는 용어를 소개한다.',
   recheck='A34의 14구간을 35문장과 대조했다. 실제 게임은 원속도 네 구간 536프레임이고 중복과 결과 띠를 제외했다. 같은 입력으로 두 판정 방식을 비교하고 마지막에 버튼을 늦게 누르는 반례를 넣었다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 촬영에서는 오른쪽으로 달리는 주자가 잘렸다. 설명에서 원 밖이라는 말이 불분명하고 마지막 말이 짧았다.',
   actions='시야를 넓히고 달리기 방향을 바로잡았다. 여덟 문장을 다시 녹음했다. 21번의 기록 그림을 옮기고 29번은 방울이 모퉁이를 도는 사실에 맞게 문구를 바꿨다.',
   recheck='같은 방울의 위치가 60·40·0센티로 벌어진다. 서버에 도착했을 때만 보면 놓치고 과거를 비교하면 잡는다. 0.1초 늦으면 같은 방식으로 검사해도 놓친다. 두 파일에서 각각 방울의 위치를 2649프레임 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='주자와 술래의 색과 방울 표시가 구별되는지, 모퉁이에서 원 안과 밖이 보이는지 확인했다.',
   actions='375픽셀 표본 35개와 실제 게임 표지를 확인했다. 전체 소리를 듣고 인식 차이와 문장 사이 쉼을 포함한 열 곳을 다시 들었다.',
   recheck='두 파일 모두 1080×1920, 초당 60장, 93.6초다. 한영 자막은 각각 35개다. 파일마다 105시점을 대조했고 두 파일의 소리는 동일하다. −16.44 LUFS, −2.00 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-039'):run()
