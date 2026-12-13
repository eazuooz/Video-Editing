"""Publish episode 029 only into the local review packet after the viewer and media checks."""
from package029 import *

def run():
 report=check_master()
 pins={
  'validation.json':'9d2576907c07289a8a0a6c37f6f45d3cb14a67415df26d5f3145d6eab23aad83',
  'mix-readback/audit.json':'d52c1320f1247cffba5e64bbd83f4b898aabc95e012ccd9939242a6bc418e9f5',
  'compare.json':'89ae354101460bbe7106cd6e9c19b85720bcf93520d6d4eb7986e3578592f961',
  'levels.json':'cadc3207e13d5e6ccb79d7b0419d41cffdbb9464a001031cc5b3c364d4e8666e',
  'subtitles.json':'95be6c0457ad3196c7fac349ee5642e7664c662b47d0378ee2cf92b37bf6bdc8',
  'compare.jpg':'d6dda38044377b547cf4f0aa27025ac3679852eae0b60bacdd4c0f9bcd0f6d11',
  'continuity.json':'18fa398bd210f1f3553da0c284d0b8cf60b60e5b680ed673d90e5a71e8a1db35'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/029-viewer-check.json'
 assert sha(viewer)=='ae324ca19f6b69cb911121afdad7af11359b17d355ff37e4040392215e9a30c0'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==4 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='2d99d735b3dc4237bb0fca6ee7a545b09319271dca4c82cb599eed33d6fff701'
 assert doc['files']['clean.mp4']=='5fc2a4a1ec03dbdd94b2a8fcb1c372fb999409ea987df89663e790331090dc47'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('029-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2,19,23,27]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='3427afb43db2f6563ae6c0f209e661340f80f2802f9daceef702c8072fbb0c1d'
 assert player['ended'] and player['decoded']==5185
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
   sources=[sha(P/'trials/029-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 짧은 머리에서 출발한다. 이 편에서는 파란 어깨를 넘는 머리카락을 먼저 보여 주고 개발 중 왜 단발 얘기가 나왔는지 묻는다.',
   actions='초반의 덩어리와 얇은 판을 보여 준 뒤 어깨 단면에서 끝과 중간을 따로 움직였다. 눈가 확대에서 보이는 가닥 수와 움직임을 계산하는 기준선을 구분했다.',
   recheck='참고작의 11구간을 32줄에 대응했다. 27.87초와 32.03초에 빨간 부분이 남고 39.68초에는 사라진다. 77.97초부터 실제 게임에서 긴 머리를 유지한 이유와 어려움으로 마무리한다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='끝점은 밖으로 나왔는데 중간은 여전히 어깨를 뚫는다. 화면 멀리에서 가닥만 줄이면 빈틈이 늘어난다. 최초 원음에서 8번과 16번이 모호했다.',
   actions='어깨를 돌아가는 중간 마디와, 가닥 수가 같은 상태에서 굵기만 바꾸는 대조 실험을 추가했다. 헤어 카드의 정의를 분리하고 파란 어깨를 먼저 짚는 두 줄만 다시 읽었다.',
   recheck='시험 자세 69개 중 본 촬영에도 쓴 52개가 일치했다. 자막본과 클린본에서 각각 어깨 단면 459프레임을 확인했다. 18.23초와 47.58초 구간 및 27.87초 접합을 음악과 함께 다시 들었다.',
   listenedStarts=list(range(0,81,10)),maxSeconds=10,recheckSeconds=5.8,recheckedStarts=[1.3,16.2,26,35.6,44.3,55.2,68.1,80],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='혼합본 전체를 10초씩 나누어 들었다. 두 번째 줄은 혼합 음성 자동 인식에서 제발로 적혔다. 첫소리가 가볍지만 원음과 문맥에서는 개발 중에로 들린다. 19번은 헤어예요의 표기, 23번은 이만의 숫자 표기, 27번은 게임명의 모음 차이다. 8번 두 문장 사이와 19번 호흡 뒤 다음 설명이 들리고 12번 진입은 강조되지만 음성이 잘리지 않는다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='밝은 그림자가 아닌 바깥 가닥을 짚으려면 카메라 이동만큼 화살표를 옮길 수 없었다. 원본에 게임 내 대화 자막이 남는 구간도 있다.',
   actions='80프레임에서 11줄의 밝은 가장자리를 읽고 그 중앙값 왼쪽에 화살표를 두었다. 교육용 자막은 아래로 분리했다. 그림을 든 다이애나가 어깨와 함께 보이는 실제 게임 장면으로 표지를 만들었다.',
   recheck='375픽셀 표본 15곳에서 자막과 화살표, 고양이와 어깨가 가려지는지 확인했다. 양쪽 5,185프레임씩 디코딩했다. 각 111지점과 한영 자막 각 37개가 맞았다. 오디오는 서로 같고 −16.52 LUFS 및 −1.81 dBTP다. 양쪽 설명 끝에 음악과 편집 내역이 있다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 음소거 1배속 자동 재생을 마쳤다. 브라우저 표시 누락은 {player['dropped']}프레임이다. 영상 파일에는 전 프레임이 있다. 화면 표본과 분할 청취로 검토했다. 사람의 연속 시청과 공개 이용 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-029'):run()
