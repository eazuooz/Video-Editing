"""Publish episode 033 only into the local review packet after the viewer and media checks."""
from package033 import *

def run():
 report=check_master()
 pins={'validation.json': '7d9699096d5e427ad5c2db81656bd2f1d3b4ccfadfc0696d866c2b24db5aa2c8', 'mix-readback/audit.json': '45e9b70136f44e263b372f55cbd3a16bf7fdab6a46f0b762f11b13b5099ef7a0', 'compare.json': '348a6267fef3f03b087ebbeab56df07b5c7fdc417fa08a2dfdf5ec1aab76a248', 'levels.json': 'e96e28c7aae0d582db3da0c93f27b38dcd4389e953431a22c97400d802507942', 'subtitles.json': '270357bf4c7d56636591b791f7e2c184ec24d8c058806703e0a6c1e4980c16b1', 'compare.jpg': 'eced91ab825e8c62f8c7d0f0471d9dbc77aec6b76997424f03645ffcc861566b', 'continuity.json': 'dd85ce18eb5d62638e15db2c847a0a58f9e9cc04f9f674113ecf3d77aee42cbe'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/033-viewer-check.json'
 assert sha(viewer)=='fbb272e5349a1cf793079d1875101896ee8259c3239c5c0a91a61cfcbb76af83'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==5 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='198a0e73b037e8d133f166b276b084f3569afc50ecd652e6bfcae7c12b5ac2fa'
 assert doc['files']['clean.mp4']=='8193f497120e123fae449d7bef2b6297a38f03d304b9791d06edc5b78431d4c8'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('033-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[11,12,13,15,18,29,33,34,35,38,39]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sideFrames']=={'35':1,'36':142,'38':152,'39':72}
  assert len(cut['lowContrastCompared'])==92 and all(err<2 and detail>.99 for n,err,detail in cut['lowContrastCompared'])
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='0478b4cbc307a7f556b6bf2f030547581073c82c81124328ba56472ab1d4e475'
 assert player['ended'] and player['decoded']==7028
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
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==26 and len(continuity['readings'])==41 and len(continuity['joins'])==40
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,42))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/033-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='A27은 픽셀에 깊이를 주고 지형과 곡선, 최적화로 넘어간다. 돌 벽에 구멍이 날 때 어디를 봐야 할지 놓치기 쉽다.',
   actions='독립 녹화에서 벽의 왼쪽 안쪽 면이 보이는 동안만 화살표를 붙였다. 채우는 장면과 빼는 장면을 바꿔 가며 내부 면을 생략하는 이유를 묻는다.',
   recheck='참고작 14구간과 41문장을 대조했다. 게임 네 구간의 944프레임은 중복이 없고 원래 시각과의 차이가 각 구간에서 1ms 미만이다. 실제 마인테스트와 Unity 원리 시연은 구분했다.',
   comparison=[dict(pair,sourceLabel=pair['source']) for pair in report['referenceMap']],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='붙일 두 토막 외에 작은 상자가 한 개 더 보였다. 격자의 부호와 접선이 작았고, 계산식의 빼기 기호가 빈 사각형으로 나왔다.',
   actions='비교 상자를 구분선 아래로 분리하고 접선과 부호를 확대했다. 표시가 빠진 13, 18, 37, 38번을 고쳤다. 2, 8, 26, 38, 41번은 대사를 다시 녹음했다.',
   recheck='30.37초에 맞닿은 두 면이 빠진다. 88.82초에 경계 왼쪽의 새 옆면, 91.55초에 양쪽 밑판이 보인다. 103.87초 빨강 세 면, 108.20초 청록 세 면, 반대쪽의 24면 합계를 확인했다.',
   listenedStarts=list(range(0,118,10)),maxSeconds=10,recheckedStarts=[0.5,9,17.2,26.4,39.6,59,69,78,95.3,104.7,110],recheckedDurations=[3.5,8.5,4.5,10,9.7,8.4,6.8,7.5,9.4,7,7.13333],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='완성 음성을 10초씩 끝까지 듣고 11구간을 다시 들었다. 자동 인식 차이 11건은 수량의 숫자 표기, 안쪽의 발음, 꼭짓점 표기와 어미를 대조했다. 29번은 저장해요로 들린다. 마지막 문장이 작아져도 됩니다까지 들리고 연결 40곳에 급변 경보가 없다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='갈색 나무 가장자리 일부가 빨간 면으로 검출됐다. 돌과 흙이 가득 찬 구간은 화면 대비가 낮았다.',
   actions='빨강과 나무색의 녹색 및 청색 성분 차이를 구분하고 강조 전 프레임을 추가했다. 대비가 낮은 92프레임은 해당 원본 구도와 픽셀을 추가 대조했다. 실제 돌 옆면이 보이는 표지를 선택했다.',
   recheck='각 영상 7,028프레임과 한영 45구간을 검사했다. 자막 시작과 중간, 끝 135곳과 375px 표본 26곳에서 안내와 대상의 위치를 대조했다. 두 파일의 음성이 일치한다. 믹스는 −16.42 LUFS, −1.95 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-033'):run()
