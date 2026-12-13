"""Publish episode 034 only into the local review packet after the viewer and media checks."""
from package034 import *

def run():
 report=check_master()
 pins={'validation.json': 'ee80c4d2994e7ecca15e3ea49b2fd49f45afa798b54f33e5fa5971aed6d8ce51', 'mix-readback/audit.json': '5385eb1e926afa07516586963b43cef5ba085fae4fbd501b9ac206e2cf7f98d2', 'compare.json': '16568d989eac34a4094ea9cdd0b5cd61058911ac36e5c7ad6df340b8692fe262', 'levels.json': 'f452083b5635434c1e64be2a52a2f9b223ceb5c387d4e9eadb44d0bff4b82045', 'subtitles.json': 'e0e6664766744552d01bba78a610c1056a4fcfd0f844e410b8e81c9d93cd3145', 'compare.jpg': '5696703490b80e6309ea050ab442fefdfe32ed9c15cb132f7f73bd728b11da63', 'continuity.json': '992b6fe1539b6913681d1460d85f7c64a8a0a23d6ce724adf280ee10983a8cbd', 'signals.json': '173c6d90fa1fbcbe5e2ac593a456548479942462007ccfbf856c1f6db9a16bf4'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/034-viewer-check.json'
 assert sha(viewer)=='ce8fa48257c7edee7107c34a5ac9ae81da1343d9db47b6221c6b4ae8d90c38f1'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==5 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='fc177d8587dd461efb951319f57a5a6b54edb1dc0f5c40c81b06540a26ceed99'
 assert doc['files']['clean.mp4']=='ed1a51b38f7e61ec2ed036e4bc61f5a94834f6f92d4346c5de432d0a73dd0c39'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('034-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[19,26]
 assert len(audit['records'])==33 and min(r['voiceOverResidual'] for r in audit['records'])>=17
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sideFrames']=={str(i):v['lengthFrames']for i,v in lab.slots.items()}
  assert len(cut['lowContrastCompared'])==40 and all(err<10 and detail>.96 for _,err,detail in cut['lowContrastCompared'])
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='434c73379949ec1566344f10a286cbb629560dec7d9f8d932a7fa7bd025896f0'
 assert player['ended'] and player['decoded']==6655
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
 assert continuity['review']==[[3,7.317,8.117]]
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[6,7,26]
 assert len(shots)==24 and len(continuity['readings'])==33 and len(continuity['joins'])==32
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,34))
 mapping=[dict(pair,sourceLabel=pair['source']) for pair in report['referenceMap']]
 assert mapping[4]['ref']==[17.3,27.55] and mapping[4]['cues']==[10]
 mapping[4].update(cues=list(range(5,11)),cutFrames=[[c['start'],c['start']+c['count']] for c in cues[4:10]],note='5~9번에서 원근에 따른 선명도 차이를 먼저 들려준다. 10번의 게임 장면은 다음 차 실험으로 넘어가는 질문이다.')
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/034-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='A28의 악기, 추월, 동굴, 벽 너머 소리는 각각 다른 장면이다. 크기만 작아져도 먼 곳처럼 들릴 수 있다.',
   actions='같은 발소리로 크기와 고음의 차이를 먼저 들려준다. 미러스 엣지 옥상에서 실내를 지나 다시 밖으로 나와 복도 쪽의 소리가 더 오래 남는 이유를 확인한다.',
   recheck='참고작 12구간과 대사 33개를 대조했다. 참고작 17.30~27.55초의 원근 비교를 13.12~30.98초 실험으로 옮겼다. 실제 게임 네 구간은 원본 522장을 60fps로 배치했다. 소리는 별도 시연이다.',
   comparison=mapping,gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json'],pins['signals.json']],
   observations='발이 닿기 전 수신 고리가 커졌다. 차가 다가올 때 음이 얼마나 높은지 비교하려면 기준음이 필요했다.',
   actions='접촉 구간만 다시 촬영하고 정지한 차의 음을 가운데 두었다. 대사 3, 6, 21, 33번을 다시 녹음하고 시연음만 나오는 여덟 구간을 확보했다.',
   recheck='39.2초부터 접근, 정지, 이탈 순서로 479, 440, 407Hz를 확인했다. 흡음재를 붙이자 울림의 뒷부분이 24.15dB 줄었다. 92.97초부터는 거리 변화 없이 벽만 세워도 소리가 먹먹해진다.',
   listenedStarts=list(range(0,111,10)),maxSeconds=10,recheckedStarts=[3.45,10.6,17.3,30.8,38.9,55.9,62.6,77.8,92.5,103.4],recheckedDurations=[7.5,8.9,8.6,5.6,5.6,6.9,8.7,9.6,4.5,7.52],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='최종 믹스를 10초 단위로 끝까지 듣고 10곳을 다시 들었다. 19번은 안에선으로 들린다. 26번은 복도예요와 흡음재의 자동 표기 차이가 있으나 재와 제를 소리만으로 구별하기 어렵다. 자막과 시연은 흡음재다. 3번 7.32~8.12초는 만들었어요의 끝과 다음 문장 사이의 쉼이다. 6, 7, 26번 첫머리에서 강세가 바뀌지만 끊김, 말 겹침, 두드러지는 잡음을 듣지 못했다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg'],sha(original),pins['signals.json']],
   observations='첫 AAC에서 비교음과 원신호의 최소 상관이 0.9873이라 0.99 기준에 못 미쳤다.',
   actions='화면을 보존하고 오디오만 다시 인코딩했다. 두 파일 모두 영상 패킷을 원본과 대조하고 소리와 자막 시각을 다시 검사했다.',
   recheck='최소 상관 0.9969, 두 파일의 디코딩 음성 일치, −16.68 LUFS와 −2.01 dBTP를 확인했다. 각각 6,655프레임, 한영 자막 각 51구간, 기준 화면 198장과 저대비 40장, 자막본 375px 표본 24장을 대조했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"Chrome에서 개별 영상을 음소거로 1배속 자동 재생했다. 표시 누락은 {player['dropped']}프레임이다. 소리는 별도로 구간을 나눠 들었다. 사람의 시청과 공개 승인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-034'):run()
