"""Publish episode 030 only into the local review packet after the viewer and media checks."""
from package030 import *

def run():
 report=check_master()
 pins={
  'validation.json':'e26d07b925ac5f202443bad3bd57a85477119083084096596c0948e5a3201d92',
  'mix-readback/audit.json':'a4059eadcd8a0a384171c54d43ccbd1daf692e2e8726a409519ef810fb7999b8',
  'compare.json':'18c1f08a78338679757223529ef44853fe8eb35eb80ccc40049503f41f514102',
  'levels.json':'873cd2f68e2eebeff3806e23661aaf0148371664f4c7df9f54c3052f928f91b2',
  'subtitles.json':'fdeea4c57aa7276755fd6d46e6b13e5beacc42b32c29a565583cc0e69160cfa1',
  'compare.jpg':'ea64882f746dc4ed67b5f871dabec6c855b51099a681c60bf44e9d4bfb38eace',
  'continuity.json':'397f4391752cda47edd821f31356773de646c5754ce73e7a6b8bcaccd1a5363b'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/030-viewer-check.json'
 assert sha(viewer)=='c74f044f6fd5641074a124df39e98a8258083233fc149cf771c5a6ed8dec458d'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==4 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='26e34cad7c69df8f61716b6803f5474fbd9e06b82e01edbb2b7458571d9709b0'
 assert doc['files']['clean.mp4']=='49a690c221e39d2f3c3a3e88791e8ce7361883422454d65f68416ea9859973d2'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('030-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[12, 13, 25, 31, 38]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='e18857fd44633d8394fb6a56402b0b3920a73a471245cf8f911acfbcf5a05782'
 assert player['ended'] and player['decoded']==7521
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores=dict(comprehension=23,visualEvidence=19,direction=13,continuity=14,demonstration=10,accuracy=9,audioCaptions=4)
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/030-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='두 참고작은 거울이 보여 주는 화면의 차이와 처리 부담에서 시작한다. 첫 시험에서 반사상이 뒤집혔고, 카메라가 바뀔 때 가방의 이동 방향을 알아보기 어려웠다.',
   actions='세 차례 시험에서 위아래와 인물 방향을 맞추고 위에서 본 방에서도 오른쪽을 유지했다. 가방을 담은 거울 카메라, 가방을 놓치는 화면을 같은 순간에 비교했다.',
   recheck='두 참고작의 23구간과 44줄을 대조했다. 본편에서도 시험과 같은 자세 62장이 픽셀 단위로 일치했다. 게임 6구간의 원본 334장에 기록된 시각을 따라가며 672프레임으로 표시했다.',
   comparison=[dict(pair,sourceLabel=pair['source'])for pair in report['referenceMap']],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='장면마다 실제 게임에서 확인한 부분과 원리 모형을 구분해야 한다. 원음 1번과 35번 첫말이 사라졌다. 12번의 음량이 크고 13번의 조사가 뚜렷하지 않다. 가방 색을 설명하는 말이 세 개로도 들렸다.',
   actions='개발진 발표는 보이는 거울마다 조명 목록을 다시 만든 부분에 연결했다. 갱신 간격과 해상도는 따로 바꿔 시험했다. 39줄은 그대로 두고 다섯 줄만 다시 읽었다.',
   recheck='노란 등이 47.32초에는 네 번째 칸이고 51.05초에는 세 번째다. 68.62초의 계단과 75.13초의 위치 차이를 구분했다. 다시 녹음한 다섯 줄과 음악을 넣은 뒤의 연결을 들었다.',
   listenedStarts=list(range(0,121,10)),maxSeconds=10,recheckSeconds=5.8,recheckedStarts=[0, 15.1, 23.4, 35.2, 40, 43, 50.1, 62.9, 72.1, 82.7, 94.8, 104, 107.1, 115.5, 119.8],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='최종본을 10초씩 끝까지 들은 후 열다섯 곳을 다시 들었다. 12·13번은 사 미터, 25번은 네 개, 31번은 여섯 방향을 숫자로 인식했다. 38번은 반사예요의 표기 차이다. 17.08초와 41.55초에 소리가 조금 낮아지고 44.08초에 회복된다. 37.05초의 평면 반사와 19번의 작은 칸으로 나눈다는 설명이 들린다. 음악이 커진 뒤에도 35번과 41번을 식별했다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 영어 자막이 거울 안 인물과 다른 대명사를 썼다. 화면 밖 가방을 보여 줄 때 거울 쪽에서 여전히 보이는지와 자막이 가방을 가리는지도 확인할 필요가 있었다.',
   actions='첫 영어 자막을 바로잡았다. 화살표를 얼굴 왼쪽에 두고 세 번째 대사에서 거울 쪽을 잠깐 가렸다가 비친 손을 보여 준다. 화면 밖 비교에서는 좌우에 같은 시점을 배치했다.',
   recheck='375픽셀 화면 21곳과 두 영상의 반사 비교 프레임을 각각 836장 확인했다. 양쪽 7,521프레임씩 디코딩하고 자막 각 52구간의 처음과 중간, 끝을 대조했다. 두 파일의 음성이 같다. 음악 포함 −16.47 LUFS, −1.81 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 음소거 1배속 자동 재생을 마쳤다. 브라우저 표시 누락은 {player['dropped']}프레임이다. 영상 파일에는 전 프레임이 있다. 화면 표본과 분할 청취로 검토했다. 사람의 연속 시청과 공개 이용 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-030'):run()
