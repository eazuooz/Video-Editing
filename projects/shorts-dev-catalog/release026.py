"""Publish episode 026 only into the local review packet after the viewer and media checks."""
from package026 import *

def run():
 report=check_master()
 pins={
  'validation.json':'9587c44bb68e83f05d17725f7ba468849f8d28ebcf595d5954d4b2cc8a842835',
  'mix-readback/audit.json':'f18bcddbc0a7cd053ed68cdd6649eb8a2ee8f5682cb3744a4c665ac9de9af7c1',
  'compare.json':'1c656d420950e4f5566370a6b47eb354e0e14c78922296d4bc1b16e542b7812e',
  'levels.json':'fa4300151eb2397bcd79653d5ad97e2cc69e09bf8e2f996f260491ca1b302ace',
  'subtitles.json':'ed53140d19c51f08abddcc47bf2a91fe55681854646d25174393da794be5e930',
  'compare.jpg':'bd1ab3a02175729b1af78be260dd968335f7bd861335ce6faa47e6a7557a125a',
  'continuity.json':'a369097a2dfce95a34040b2d1406dfb0c4925f886de5146db12ee7597b14037c'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/026-viewer-check.json'
 assert sha(viewer)=='5721cb493bf916a2d132057482189c841a82bc73e9d30ccf48562ed4cea020fa'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==4 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='5d8ab1e610d67600716c54887527f3704cbe57dc45f7cf5c57816cf8cd9cb113'
 assert doc['files']['clean.mp4']=='21c6e23da6a7eded72216f27716e6ed7f652eea9eb142f2a02672783928ba78e'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('026-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[3,16,20,21,22,31]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='86980f32845ce046269dfff061a5e167b79ffad5ddb221efc9fc402f5ad76a68'
 assert player['ended'] and player['decoded']==5431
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
   sources=[sha(P/'trials/026-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='운을 좋은 운과 나쁜 운으로 나누면 똑같이 받은 2 한 장도 어느 순간에 결정을 하느냐에 따라 역할이 바뀐다는 점을 놓치기 쉽다.',
   actions='발라트로의 두 쌍을 먼저 보여 주고 같은 눈 4가 나온 두 문에서 결정 순서만 바꿨다. 패를 버리고 다시 받은 2를 노란색으로 따라간다.',
   recheck='참고 영상 10구간을 대사 35개에 대응했다. 51.43초부터 2 두 장에 한 장이 더 들어오고 59.40초부터 시연에서 그 한 장을 짚는다. 마지막에는 조커 두 장을 보고 고를 수 있다는 답으로 돌아간다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 시험에서 10의 앞자리와 버릴 두 장이 겹쳤고, 주사위의 어느 면을 읽는지 모호했다. 처음 녹음의 작은 결승선 설명과 뭉친 낼 패를 재검토했다.',
   actions='두 자리 숫자의 폭과 이동 경로를 바꾸고 흰 앞면을 명시했다. 불분명한 대사만 순차적으로 다시 녹음했다. 결승 바로 앞에서 두 경로의 평균과 한 번에 도착할 확률을 비교했다.',
   recheck='시험과 본 촬영의 35개 자세가 일치했다. 노란 2와 양옆 숫자를 각각 137프레임씩 두 영상에서 검사했다. 45.28초의 4를 질문으로 표시했다. 확률이 같아도 다음 눈을 모른다는 설명과 마지막 한 칸에서 100%와 50%로 갈리는 이유를 확인했다.',
   listenedStarts=list(range(0,91,10)),maxSeconds=10,recheckedStarts=[19,42,60,73,81],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='완성본 전체를 모노 사본으로 나눠 들었다. 첫 문장 게임명이 들린다. 23.57초 부근에 ‘고르죠’를 말한 뒤 잠깐 쉬고 24.27초에 다시 또렷하다. 47.02초와 78.48초의 문장 전환에서 강조가 달라지지만 뒷말은 들린다. 인식 차이 여섯 곳은 숫자와 어미 표기다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='작은 화면에서 새 2가 기존 두 장에 섞인다. 고정 표식이 패가 들어오기도 전에 뜨면 다른 카드를 가리키게 된다.',
   actions='클럽 2가 나타난 짧은 구간에만 화살표와 테두리를 붙였다. 표지는 게임에서 5와 3 두 쌍이 보이는 순간을 골랐다.',
   recheck='375픽셀에서 두 패의 숫자와 열쇠의 위치, 화살표와 자막을 확인했다. 두 영상을 각각 5,431프레임 디코딩하고 123지점씩 비교했다. 한영 자막 각 41개와 설명 끝 음악 출처를 확인했다. 오디오가 일치하고 −16.57 LUFS, −1.94 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 음소거 1배속 자동 재생을 마쳤다. 브라우저 표시 누락은 {player['dropped']}프레임이다. 영상 파일에는 전 프레임이 있다. 화면 표본과 분할 청취로 검토했다. 사람의 연속 시청과 공개 이용 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-026'):run()
