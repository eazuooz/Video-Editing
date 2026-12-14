"""Publish episode 047 only into the local review packet after the viewer and media checks."""
from package047 import *

def run():
 report=check_master()
 pins={'validation.json': '3eb024950d971a123fa587241b573887a15c919168f78f5a90e29964964a90a1', 'mix-readback/audit.json': '331a598b51ba98e2008ccd463d91887ca94e3f74f70a5febd4be99919e97e64c', 'compare.json': 'e6e1b062b4a306a34abed7bf9602ed75573f281f02e8c4354dfac2c6b6ab4619', 'levels.json': '2cd2f7b956710ec4a6e02bfff1c809d4aa80b5b8d1650f8f5d85560d4f404667', 'subtitles.json': 'f49d1760b6779412c802cda4d358595bedf8367d47565000730ffd1e401a9674', 'compare.jpg': 'd9c2f33df83ae5f3b27a8b95b77a01493810752c551188f58f5a42f037737090', 'continuity.json': '920bcdee046b6f6cae9c4da1eead872f13c433c3765436acc797c261c642f94a'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/047-viewer-check.json'
 assert sha(viewer)=='e8c1a443d5bcb0cdf10a005c275a3cc3035227160efff046d6edf15b081adcbf'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='011c6defda35b9b1bccda4a5df8df1b2b0e4fe8df9fc6d1a88749d3b8f4202e8'
 assert doc['files']['clean.mp4']=='4f173843e38b76e51db839419b80c7512b68870b8ff02167231d6bb89f9f2765'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('047-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[3, 9, 15, 16, 21, 22, 23, 24, 26, 27, 28, 33, 34, 37, 41, 44]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8561
  landmarks=cut['landmarks']
  assert [landmarks[i][2:4]for i in ('16','26','33')]==[[68,13],[31,13],[60,15]]
  assert landmarks['35'][2]==10 and landmarks['38'][3]==14 and landmarks['45'][4]==3
  assert cut['actorSamples']>8561 and all(row[1]<13 and row[4]>.94 for row in cut['walkPixels'].values())
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='80d00e53687f9deaeff10d483f3a9c8d2cd2938323dcd92c6673de431b5bd6c9'
 assert player['ended'] and player['decoded']==9275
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
 assert len(shots)==48 and len(continuity['readings'])==48 and len(continuity['joins'])==47
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,49))
 shotFile=P/'trials/047-reference-shots.json'
 assert sha(shotFile)=='c8660ba3643fcfab5fa0a1c4f29423ce8b33c79cf675f3cee91830dd4fe2b8ef'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/047-reference-listening.json')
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
 assert len(runs)==27 and {i for run in runs for i in run['cues']}==set(range(1,49))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/047-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='경비병이 바위를 돌아오는 화면에서 직접 확인되는 움직임과 내부 알고리즘에 관한 추론을 구분했다. A42의 16구간과 B94의 11구간에서 설명과 관찰 순서를 대조했다.',
   actions='세 구간 모두 원래 속도와 같은 순간의 확대 화면을 유지했다. 물음표를 따라간 뒤 직접 만든 지도에서 벽을 세우고 지워 본다. 수레 옆의 한 사람을 보여 주고 여러 명이면 어떨지 묻는다.',
   recheck='원본 두 편의 27구간과 새 대사 48개를 연결했다. 첫 지도에서 같은 열세 걸음의 경로를 확인하고 여럿이 쓸 방향 지도로 돌아간다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='앞벽이 발을 가렸고 남은 칸 수의 첫 눈금이 인물과 겹쳤다. 왼쪽과 오른쪽 거리를 세는 중에 보이는 값이 최종 거리로 읽힐 수 있었다.',
   actions='벽을 낮추고 발 아래로 눈금을 내렸다. 21과 23에서 세는 중인 값과 합계를 함께 쓰고 47에서 두 방식이 같은 길을 찾았음을 표시했다.',
   recheck='시연 137장과 최종 촬영의 같은 자세가 일치했다. 두 판본 모두 시연 8,561프레임의 인물 위치와 375픽셀 표본을 대조했다. 68칸과 31칸, 새 길 12걸음과 기존 14걸음의 차이가 보인다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 녹음에서 좌우 한 칸이 흐려지고 일부 어미가 빨리 닫혔다. 수정 후 음악이 섞인 파일의 인식 차이와 인접 음량을 다시 확인했다.',
   actions='대사 여덟 곳을 새로 읽고 원음과 최종 음성을 끝까지 나눠 들었다. 화면 눈금을 다듬은 뒤 믹스 해시를 다시 확인했다.',
   recheck='두 영상에서 각각 9,275프레임을 디코딩했다. 한영 자막 각 48개와 두 판본의 음성이 일치하고 연결 47곳의 발화 레벨 차이는 최대 1.147 dB였다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-047'):run()
