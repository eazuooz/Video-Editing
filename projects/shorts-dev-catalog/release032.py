"""Publish episode 032 only into the local review packet after the viewer and media checks."""
from package032 import *

def run():
 report=check_master()
 pins={'validation.json': 'ef4f00b13d865c134fe256bef6ac91fb2f33e0c39bffe94f4848f087fdac813b', 'mix-readback/audit.json': '188ad25d460be09f74380151141b1ade5a151716092dc88307bc59a5146e5e7a', 'compare.json': '86dd5ab4107743c1bfbe64abdc38263dfdf56c89c003644edec530dec01705de', 'levels.json': 'bfefc0921b907cb78c447ff14a539347b05b06c91f45fd00c1a88b13b644fc8f', 'subtitles.json': '6afa887936c4f19f12c0bb08d172a2e52fba5ed706f9b2647cd70dffbb86f006', 'compare.jpg': 'a8629fef08c36609fdbca32f39a4386ee676e64a94ed202e655ef8ef5ab1892b', 'continuity.json': 'a8e77a4d0e8852fe38b1f80c795a4fffa46b79e9c478a0259552cdea06006f41'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/032-viewer-check.json'
 assert sha(viewer)=='345d9e2b2ac8a34a06b60afcd10f8e5c88d7923bf09d654916d480566d330a39'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==5 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='42dd75da58e491bfcda7c63f3a8524c4793f340e19a8be78e1fc60b558cc7e78'
 assert doc['files']['clean.mp4']=='df2da63f3f9f8099709233741ff3e8acdb29d3024ced305646fe62f617e9d77c'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('032-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5, 6, 7, 10, 12, 13, 14, 18, 23, 24, 27, 32, 33, 35]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='4a352cf7147e3f3e4c1f5160f15920b22cab916b7f0727ac00009dcac72aea96'
 assert player['ended'] and player['decoded']==6445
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
 continuity=read(qa/'continuity.json')
 assert continuity['review']==[]
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[18,26,34]
 assert len(shots)==18 and len(continuity['readings'])==38 and len(continuity['joins'])==37
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,39))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/032-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 풀밭의 밀도에서 출발해 보이는 범위, 거리, 바람, 교차면과 반복을 설명한다. 첫 게임 후보는 눈과 밤 장면이 많아 밝은 풀밭에서 발치와 언덕을 함께 찾기 어려웠다.',
   actions='다른 녹화에서 두 깊이의 풀에 화살표를 붙였다. 같은 땅에 심기 전후를 보여 주고 카메라를 위에서 본다. 실제 게임의 화면과 수치를 정한 시연을 구분했다.',
   recheck='참고작 A25의 14구간과 38문장을 대조했다. 독립된 원본 세 구간에서 432장의 시각을 60fps 865프레임으로 옮겼다. 언덕에서 물가까지 실제 게임이 세 번 보인다.',
   comparison=[dict(pair,sourceLabel=pair['source']) for pair in report['referenceMap']],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='벽에 걸친 한 포기, 옆에서 사라지는 그림, 식물이 땅 밑에 묻혀 보이지 않는 문제가 있었다. 처음 녹음한 도입도 발화가 원본보다 길었다.',
   actions='시야 바깥, 거리, 가림을 한 단계씩 적용하고 남길 풀을 노란 원으로 짚었다. 옆면을 화살표로 표시했다. 새싹을 바닥 위에 놓고 여덟 문장, 이어 두 문장을 다시 녹음했다.',
   recheck='18.20초에는 20포기가 남고 20.28초에 경계의 한 포기를 짚는다. 두 파일 모두 90도에서 한 장은 56프레임 동안 잎이 사라지고 세 장은 33프레임 동안 보인다. 93.85초에 20곳을 한 번에 요청한다.',
   listenedStarts=list(range(0,107,10)),maxSeconds=10,recheckedStarts=[8.8,18.6,28.1,44,62,69.6,87.4,94,101.8],recheckedDurations=[10,9,9.8,6.6,7.6,9.1,7.9,7.5,5.616667],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='압축한 소리 전체를 10초씩 나누고 아홉 구간을 다시 들었다. 18, 26, 34번의 크기 차이는 짧은 문장 사이의 강조로 들리고 끝이 음악에 묻히지 않는다. 자동 인식 차이 14곳 중 그릴 대상과 스무 포기는 문맥과 수량으로 확인했다. 포기와 폭이의 유사한 소리는 기록에 남겼다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='잎을 작게 줄이자 두 잎의 위치와 삼각형 개수를 놓치기 쉬웠다. 스무 포기에서 그리기 요청이 줄어도 포기 수는 그대로여야 한다.',
   actions='작은 두 잎을 괄호로 묶고 양쪽의 개수를 적었다. 포기 수를 위에 두고 요청 수만 아래에서 바꿨다. 실제 게임을 표지로 골랐다.',
   recheck='375픽셀 출력 18곳에서 표식, 자막과 시야를 대조했다. 두 영상 각각 6,445프레임과 한영 43구간, 자막의 첫 중간 끝 129곳을 검사했다. 두 소리가 같고 반주를 합쳐 −16.44 LUFS, −1.87 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-032'):run()
