"""Publish episode 035 only into the local review packet after the viewer and media checks."""
from package035 import *

def run():
 report=check_master()
 pins={'validation.json': '82933930b09f6771a471cc32e1afc4b68be7d8bedba14323aedc6f69203e8c6a', 'mix-readback/audit.json': '76c77e136e02228bb150e0ab84c4818b867ee658a76f200b4899f85c67519618', 'compare.json': '7ed1329683793ecc24874a6e84a3f61979af978f0fb62f8d7bd50c81e927fa17', 'levels.json': 'b17ef18fe4af68a03552fb48babf1d464f47b31c2cc1faf87f9d23b671fc0b1c', 'subtitles.json': 'a353ce38dfae818354045053a79cc949dcf428026598f5ee91d6740cb413b8d3', 'compare.jpg': 'abb1aad02ca118cbd0dd213623a7e1a10803802985a5df76b4da241633a55ae5', 'continuity.json': '1f8e744539271bb686346061d10817659d5c6a3a4de23e44a59bfc4b514d53f4'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/035-viewer-check.json'
 assert sha(viewer)=='beea6f01b5f3204c1dc0bc3c7cc0b52401338e181be6179947430854c38a9f63'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==5 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='74b8b68fef282961ee2a227cc7f8f3908afe6e6da1c96492513e1d73d3932440'
 assert doc['files']['clean.mp4']=='6a479f87f791ef66f1b8cd983526732d2e9d39de17a5e0f6e2ea6f0c0f52f50f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('035-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 5, 6, 7, 8, 10, 11, 14, 18]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert not cut['lowContrastCompared'] and cut['sectionFramesChecked']==931
  assert cut['greenPixels']['100']==0 and cut['greenPixels']['112']>5000
 audioChange=read(qa/'encoded.json')['change']
 assert audioChange['driver']==sha(P/'remux035.py') and audioChange['voiceDeltaDb']==-1.65
 assert audioChange['identicalVideoPackets']=={'captioned.mp4':5613,'clean.mp4':5613}
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='343c16d46e6836cc12c82b0c6dca5d38be7d080bc2e256cae8d81d1e1b78505d'
 assert player['ended'] and player['decoded']==5613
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
 assert len(shots)==33 and len(continuity['readings'])==32 and len(continuity['joins'])==31
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,33))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/035-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작은 가운데에 둔 주인공의 앞길을 재고, 시야 이동과 방향 전환, 방 공개, 두 대상을 남기는 구도로 넘어간다. 게임 화면만 보면 자전거 속도와 시야 변화의 영향을 구분하기 어렵다.',
   actions='다리와 움직이는 발판을 전체 화면과 같은 시각의 확대 화면으로 보였다. 자전거 속도와 화면 폭을 일치시키고 아래 카메라의 위치만 바꿨다. 측정값은 별도 Unity 실험의 수치로 표시했다.',
   recheck='A29의 13구간과 32문장을 대조했다. 셀레스트 네 구간의 원본 시각 949개에 중복이 없다. 시야를 앞당겨 다음 발판을 일찍 보여 준다는 처음 질문을 88.02초부터 실제 여러 발판으로 회수한다.',
   comparison=[dict(pair,sourceLabel=pair['source']) for pair in report['referenceMap']],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 자전거 시연의 손 위치와 방향, 문 안의 화살표를 수정할 필요가 있었다. 발판과 함께 보이는 부분의 발음이 모호했다. 첫 믹스에서 짧은 두 번째 문장의 전후 발화 레벨 차이가 +3.631, −3.162dB였다.',
   actions='손잡이와 손발 접촉, 화살표 방향과 길 밖 나무를 고쳤다. 두 문장을 고치고 30개 원음을 보존했다. 두 번째 문장만 1.65dB 줄였다.',
   recheck='표지가 초속 6m에서는 30프레임, 초속 9m에서는 20프레임 먼저 보였다. 0.5m 후진할 때 아래 시야는 안 바뀌며 1m 후진하면 바뀐다. 아래 초록색 방은 앞바퀴가 닿은 뒤에 보인다. 마지막 아래 화면에는 울타리와 두 표지가 남는다.',
   listenedStarts=list(range(0,94,10)),maxSeconds=10,recheckedStarts=[0,6.8,17,23.56,36.33,49.6,63.6,74,84.4],recheckedDurations=[7.7,9.99,8,7.4,8.15,7.28,7.8,8.9,9.15],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening='최종 믹스를 10초씩 끝까지 듣고 9구간을 다시 들었다. 8건은 숫자와 단위 표기 차이다. 14번은 룩어헤드가 루거헤드로 이어져 들리며 사전에 뜻이 나오고 자막과 표제에서 맞춤법을 확인했다. 도입 두 연결부 차이는 +2.711, −2.239dB로 작아졌다. 31곳에 3dB 이상 급변이 없고 32문장에 지속 하강 경보가 없다.'),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='음량 수정이 자막과 게임·시연 시점을 바꾸지 않았는지, 작은 화면에서도 앞바퀴와 표지가 가려지지 않는지 확인했다.',
   actions='영상 스트림을 복사해 새 믹스만 연결하고 양쪽의 압축 영상과 시각 5,613개씩을 대조했다. 전체 디코딩과 375px 자막 중간 표본 33개를 다시 대조했다.',
   recheck='두 파일 모두 93.55초다. 한영 자막은 각 33개이고 자막 시작·중간·끝 99곳, 핵심 비교 931프레임씩을 확인했다. 두 파일의 오디오가 같고 −16.49 LUFS, −1.97 dBTP다. 실제 다리 위 장면을 표지로 골랐다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-035'):run()
