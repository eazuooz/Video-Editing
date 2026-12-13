"""Publish episode 031 only into the local review packet after the viewer and media checks."""
from package031 import *

def run():
 report=check_master()
 pins={'validation.json': '32dc7422d1fca278f2e5050e2a3e27e1495b9523ffa0d167e9fd304ec81f7d8e',
 'mix-readback/audit.json': 'db1471d5d9d0ebbbbcf9b7400d4a19ec2450f739b36b168c7b34322dbe8b903f',
 'compare.json': '1a13efe0221fc666a60f08f5807958064968b61f0feea48adfcc4f6c685dd9e8',
 'levels.json': '8323985ed8f3bbde027d9ce653c2627e6a48a78f4cddd6982819894dbe20bbf1',
 'subtitles.json': 'ee2ff70e2597a70d7e87f6d2998479c672a378576953688b1a4285bc24f3aae8',
 'compare.jpg': '235ccd52574a230017a766dc2391eb13a3bcb476eb99cdac06bf531bad2fa603',
 'continuity.json': 'b0c96dcb88149d6ae928304a3ca2f1f494c85810d4554d78155244707be04852'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/031-viewer-check.json'
 assert sha(viewer)=='192c55aee8bb35d6a08232a8e3c708bb78b6a269b906e3592dfcc9f9ac3ad243'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==4 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='9b242f0dc4c829f38c5710f4ac093efe5ab2e1fe2a22b04d2a6799511f784ce0'
 assert doc['files']['clean.mp4']=='ea77482998ea39d7ce785efb35d7ba60fd8b36af75bbe22496ebfcb244b88b51'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('031-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 7, 8, 9, 14, 15, 17, 28, 34, 35, 39]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='b849d542efbb5d4f322158e1331b7693378d2622415c452fd45b8b17755fd85f'
 assert player['ended'] and player['decoded']==7540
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
 assert continuity['review']==[[6,14.45,15.25]]
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[16]
 assert len(shots)==24 and len(continuity['readings'])==39 and len(continuity['joins'])==38
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,40))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/031-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 두 방향을 비교한 뒤 시야, 지역 이동, 빛의 순서로 설명한다. 실제 게임에서는 수레 옆을 설명할 때 초록 영역이 이미 지나가 버려 경계가 어디였는지 알기 어려웠다.',
   actions='같은 길이 왜 한쪽만 초록색인지 먼저 물었다. 앞서 지나간 초록색 경계를 작은 화면에 남기고 수레와 바위 사이를 표시했다. 실험에서만 쓰는 수치와 게임 속 관찰을 구분했다.',
   recheck='참고작 A24의 12구간과 발화 39줄을 대조했다. 독립된 게임 원본의 서로 다른 1,090프레임을 세 구간으로 배치했다. 62.65초에 수레 옆의 앞 장면을 비교할 수 있고 마지막에는 같은 길 위로 경계가 돈다.',
   comparison=[dict(pair,sourceLabel=pair['source']) for pair in report['referenceMap']],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='두 방향만 맞으면 항상 보인다고 오해하기 쉽다. 범위 밖이라는 말이 범위가 바뀐다는 뜻으로도 들렸다. 뒷걸음이라는 말에 앞서 화살표가 돌아가면 시선과 발걸음을 구별하기 어렵다.',
   actions='거리를 먼저 바꿔 길이를 맞추는 이유를 보였다. 손님이 경계를 벗어난다고 다시 읽었다. 벽과 거리 조건을 분리했다. 정원에 도착했을 때의 화살표를 118프레임 더 유지했다. 빛이 퍼지는 폭을 숫자로 보였다.',
   recheck='50.13초에 60도는 포함하고 53.13초에 64도는 제외한다. 56.95초에는 벽이 가린다. 82.53초에 뒷걸음과 화살표가 함께 바뀌고 문턱만 밟으면 방이 유지된다. 60도에서 빛이 닿는 폭은 0.36에서 0.72로 늘고 직접광 비율은 절반이 된다.',
   listenedStarts=list(range(0,121,10)),maxSeconds=10,recheckedStarts=[11.9,37.8,41.7,48.35,70.4,79,85.6,106.5,118.2],recheckedDurations=[6,5,8,9.2,4.3,6.9,4.1,5.4,7.5],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='믹스를 처음부터 끝까지 10초씩 나눠 듣고 아홉 곳을 다시 들었다. 14.45~15.25초는 보세요와 밑변 사이의 쉼이다. 45.58초 다음 말이 조금 낮아져도 경계와 절반이 선명하다. 18·24번 끝의 벗어납니다와 다가갑니다는 작아지지만 구분된다. 자동 인식과 다른 11줄은 숫자와 예요 표기의 차이다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 편집본의 1,193번, 1,401번, 1,485번 화면에서 내적 눈금 주변의 밝기 편차가 20 이하였다. 작은 화면에서 음수와 양수를 분명히 구분할 필요가 있었다.',
   actions='음수, 영, 양수에 부호와 서로 다른 색 바탕을 넣고 같은 음성과 자막으로 두 영상을 다시 뽑았다. 시험 촬영에서 가려졌던 화살표도 확대 화면으로 분리했다.',
   recheck='같은 세 위치에서 밝기 편차가 26을 넘었다. 375픽셀 화면 24곳과 실제 게임 표지를 살폈다. 두 파일 각각 7,540프레임과 자막 48구간의 처음, 중간, 끝을 검사했다. 디코딩한 소리는 일치하며 음악 포함 −16.48 LUFS, −1.91 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 음소거 1배속 자동 재생을 마쳤다. 브라우저 표시 누락은 {player['dropped']}프레임이다. 화면 확인은 표본, 청취는 전체 구간을 나눠 진행했다. 사람의 연속 시청과 공개 이용 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-031'):run()
