"""Publish episode 027 only into the local review packet after the viewer and media checks."""
from package027 import *

def run():
 report=check_master()
 pins={
  'validation.json':'b8f6905ca587fcd5cd6e09a315140e52098b2cedba40ca6e7fb22f7f93e3483a',
  'mix-readback/audit.json':'7bcf8a78ad2d49229e5142a0be21aef3bbd95108387c92519d36e3b13a566de9',
  'compare.json':'4ec648b69b278ae3533d0ebb0086ba47a50b0042d5719bab55b872211de38160',
  'levels.json':'f8e8836f7ed470c2062956707ef45fe4720d33a703dbdfdb018c1e80f6d63f7e',
  'subtitles.json':'f3ac16ca4f3c47a5af41113dc433be42998d70f59c303a307fb2ba266ce6fc72',
  'compare.jpg':'56617a946a5d2a20a308161a1d302d352d975447ee2bab4eb931016baa30db8c',
  'continuity.json':'b226563b16b42a21ff6b7119b5567ffa72123c285e61277ce4ace06334f67a9a'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/027-viewer-check.json'
 assert sha(viewer)=='32da0aac08bb1761bb3126a5c4a75fca67c6bd8739092d5aa54bb6ce0895e491'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==4 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='c0c2446cc29cd30b6252c19b94ffa39ab9ac11ed4370ff22e0a7f55083a5f6f9'
 assert doc['files']['clean.mp4']=='b7c39dfab57b76a2db6adc9b78d908af0f03d69c13e1ebbd3bcae3924b9a68f8'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('027-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[6,27]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='0daaa8fd035e11ab05237b3f572ccd27decce7b8e7cdb08e76e6b9db09d4d000'
 assert player['ended'] and player['decoded']==5172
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
   sources=[sha(P/'trials/027-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='벽 앞에서 보이는 흰 연기만으로는 게임이 그 효과를 어떻게 만드는지 알기 어렵다.',
   actions='독립적인 발헤임 실외 장면으로 시작했다. 판을 고정했을 때와 돌렸을 때를 본 뒤 빌보드라는 이름을 붙인다. 지붕은 연기가 실제로 지나가는 경로를 단정하지 않도록 별도 밤 장면으로 표시했다.',
   recheck='참고 영상 열두 구간의 질문과 실험을 대사 32개에 대조했다. 두 시점을 먼저 보여 주고 벽과의 교차를 다음 질문으로 옮겼다. 31.73초에 지붕을 먼저 관찰한 뒤 막힌 공간을 실험하고 79.50초에 처음 모닥불로 돌아간다.',
   comparison=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 시험의 배경만으로는 정면과 사선의 차이를 읽기 힘들었다. 짧은 문장 끝과 빛이 흩어지는 설명도 다시 들었다.',
   actions='규칙적으로 놓인 창살을 추가했다. 벽 한 칸을 연 실험, 통과한 연기의 양과 옆 조명을 따로 바꾼 실험, 빈 통로를 보는 두 시점을 구분했다. 발화 여덟 개와 세 개를 두 차례에 걸쳐 고치고 나머지는 원음을 보존했다.',
   recheck='시험 촬영과 본 촬영에서 일치한 55개 자세를 확인했다. 두 출력에서 각각 200프레임 동안 빈 통로 가운데가 양옆보다 선명했다. 70.57초부터 통로를 그대로 두고 시선만 바꾼다. 75.62초부터 연기를 옮기는 계산을 따로 보여 준다.',
   listenedStarts=list(range(0,81,10)),maxSeconds=10,recheckedStarts=[0,9,29,39,66],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='완성본 소리 전체를 열 초씩 나누어 들었다. 차원과 미스듬이로 인식된 두 곳은 문맥에서 처음 위치와 비스듬히로 들렸다. 첫 안내, 지붕, 벽, 칸의 높이를 말하는 구간의 끝도 들린다. 따라가면 뒤의 짧은 은은 남아 있다. 의미나 다음 말의 전달을 가리지 않는다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='밝은 낮 장면에서 연기가 나무 벽 색과 비슷하며 마지막 시점 전환 직전에는 잎에 가려진다.',
   actions='첫 장면에서 화살표로 흰 연기를 안내하고 돌아올 때는 잎이 지나간 다음부터 썼다. 실제 모닥불과 캐릭터, 벽이 같이 보이는 순간을 표지로 선택했다.',
   recheck='375픽셀 여덟 지점의 자막과 표식을 확인했다. 양쪽 영상 5,172프레임씩 디코딩해 각 117지점과 한영 자막 각 39개를 비교했다. 설명 맨 끝에 음악과 편집 내역이 있고 두 영상의 오디오가 일치한다. −16.53 LUFS, −1.72 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 음소거 1배속 자동 재생을 마쳤다. 브라우저 표시 누락은 {player['dropped']}프레임이다. 영상 파일에는 전 프레임이 있다. 화면 표본과 분할 청취로 검토했다. 사람의 연속 시청과 공개 이용 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-027'):run()
