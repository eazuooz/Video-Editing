"""Publish episode 028 only into the local review packet after the viewer and media checks."""
from package028 import *

def run():
 report=check_master()
 pins={
  'validation.json':'2ec4acfa3a29aa6b5867df7c07710359cada22fb75fefab35729301fc0e91c7a',
  'mix-readback/audit.json':'2e27dd9745ec762b5a8521d93c082712f8b45d18bd79db6e841e392f9c82a091',
  'compare.json':'5e29b9c5d50b2496a219e4147f000961a15be3877829d92754d4bb58ed19e383',
  'levels.json':'26e8813c7f8a75bdf682280f58bd17aac0a6ebefbf00ea2ba3adc923fd098b50',
  'subtitles.json':'072d30c377a3564499d73627cb1a3c8802b5ab310481b9b0b450cbdebaef2260',
  'compare.jpg':'8cc7264772d16c7e72daa72a53bbf988d5375ef6f8f1879c4a2ac3fd7de39400',
  'continuity.json':'07cfa201dcf8eb2ad1eb7daefce78d9596892eedd523f3f3af2a274623fdc22c'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/028-viewer-check.json'
 assert sha(viewer)=='ce11e53026003ff16854af4727798a6141703452c8ea8916d56c9955165d59b8'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==4 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='f9d11d0dfca5fe8291569de10cf17200941754c3d9117b575a171c4840f3bbbf'
 assert doc['files']['clean.mp4']=='82236b825aeb31001685f2b9ad86c7618436dc4ea2cc33072fbf8aad0e81f1be'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('028-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[3,4,5,7,8,9,16,22,23,24,25,26,30,31]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='5a0ff65fb6d8b8308406e30639c9cea8df8e34b38b102803382eb7ec2aa5ea9e'
 assert player['ended'] and player['decoded']==5679
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores=dict(comprehension=24,visualEvidence=18,direction=13,continuity=14,demonstration=10,accuracy=9,audioCaptions=4)
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/028-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='지도의 크기와 실제로 이동하는 길이, 다음 풍경이 보일 때까지의 시간은 서로 다르다.',
   actions='말이 숲을 빠져나올 때 질문했다. 등대를 그대로 두고 길만 꺾은 뒤 같은 길에서 산의 폭을 바꿨다. 돌아가는 시간이 길어도 볼거리가 없으면 어떨지 질문을 이었다.',
   recheck='참고작 14개 구간과 발화 35개를 대응했다. 41.30초에 나무 뒤의 바위를 보여 주고, 51.98초에 표지를 세운다. 교토와 런던 사례 뒤 87.07초부터 다시 숲길에서 답한다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 시험에서 시선이 산에 닿는데 등대가 보인다고 표시했다. 둘째 표지를 당길 때 바뀌는 두 간격을 모두 설명해야 했다.',
   actions='시선이 접하는지 계산하는 정밀도를 높였다. 같은 속도에서 10초씩이던 두 간격이 4초와 16초로 갈라지는 과정을 보였다. 발화는 9개, 5개, 2개, 1개, 1개씩 다섯 번 고쳤다.',
   recheck='시험 촬영 93개 자세 중 본 촬영에도 쓰는 58개가 일치했다. 두 영상 각각 260프레임에서 위아래 등대 색을 대조했다. 23.30초와 25.10초, 30.40초의 음량 차이를 앞뒤와 함께 들었다.',
   listenedStarts=list(range(0,91,10)),maxSeconds=10,recheckedStarts=[5,16,22,27,33,38,51,59,70,76,84.5],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='완성된 혼합본을 10초씩 나누어 전체 청취했다. 자동 전사와 다른 14개 중 11개는 수치 표기다. 한가운데의 조사 차이와 어쌔신, 굽이를 다시 들었다. 23.30초의 산이 바꾸는 건 또 있어요가 잠시 작아진다. 35초 부근의 보이죠도 끝이 짧다. 위아래 비교와 시간 수치, 마지막 답은 분명하게 들린다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='정사각형으로 자르면 봉우리가 사라졌다. 두 번째 후보에는 갑자기 어두워지는 부분이 있었고 마지막 후보 왼쪽에 게임 표시가 걸렸다.',
   actions='나무를 지나면 보이는 바위를 화살표로 짚었다. 어두워진 구간 뒤부터 썼다. 마지막에는 좌우 여백을 맞췄다. 표지는 첫 숲길의 실제 기수 장면에서 골랐다.',
   recheck='375픽셀 아홉 표본의 자막과 표식을 확인했다. 두 영상 5,679프레임씩 디코딩해 각 120지점과 한영 자막 각 40개를 대조했다. 음악과 수정 내역은 설명 끝에 있다. 디코딩한 소리가 서로 일치했다. −16.54 LUFS, −1.84 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 음소거 1배속 자동 재생을 마쳤다. 브라우저 표시 누락은 {player['dropped']}프레임이다. 영상 파일에는 전 프레임이 있다. 화면 표본과 분할 청취로 검토했다. 사람의 연속 시청과 공개 이용 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-028'):run()
