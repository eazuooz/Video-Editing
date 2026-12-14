"""Publish episode 048 only into the local review packet after the viewer and media checks."""
from package048 import *

def run():
 report=check_master()
 pins={'validation.json': '912a356f5cef6a44ad654b1279e8eb50389cd1a0f3e615d9635498584f51f6c5', 'mix-readback/audit.json': 'c0ddd89b834464468934b6896ea250ade221b0143e7566e02392c4f66752b905', 'compare.json': '7f67dd36697a283b479cf160752053ce6a0bd82fd72277158274823e05d450fe', 'levels.json': '694798928ec9e91f5d2e8a1fa5ac9cfefec8a9b96198ca9c7bbfab9ba123e762', 'subtitles.json': '8bfa854b900a945b27a3888bfde1841f4fa7c3a17bfdd63a969f6069b45321a9', 'compare.jpg': '4bd492e6ee7a9a736dd75652edfdce78da809d9112bf9fe37653abe8812cb464', 'continuity.json': '7b502901db4f528bb4141adb06a47d2614b727c7e0aca24d9afb241df0588329'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/048-viewer-check.json'
 assert sha(viewer)=='e766bc6734f28f88ea6af429057f41bf38cbfb3569098fd37c2f3d5cc546d8cc'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='30e28c5841fac655ad89d076c7b1470eaa11ae6df3f9c5cdb88f3b1b329ef393'
 assert doc['files']['clean.mp4']=='546a02bd86c000062925954a653a818eaa7a94593ec7db10bfb2b13eddaad3e4'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('048-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1,13,18,20,30,31,37,40,44,48]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8982
  landmarks=cut['landmarks']
  assert landmarks['6'][2]>.168 and landmarks['7'][2]<-.16 and abs(landmarks['47'][2])<.003
  assert landmarks['44'][2:5]==[.00064,0,12]
  assert cut['contactSamples']==26160==v['evidence']['contactSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['contactPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='0148d1ef21b28726905096a90eae02a9dbbf9846a4b7509350e9cd9bf28d2080'
 assert player['ended'] and player['decoded']==9444
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 24, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 9, 'accuracy': 9, 'audioCaptions': 5}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==48 and len(continuity['readings'])==48 and len(continuity['joins'])==47
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,49))
 shotFile=P/'trials/048-reference-shots.json'
 assert sha(shotFile)=='5bb1f452e07ade02decc4b4095cf703193b0bd56f5ef35c12c45e5e903ffcb51'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/048-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=pair['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==39 and {i for run in runs for i in run['cues']}==set(range(1,49))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/048-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='경사로에서 발목 높이만 맞춘 경우와 아예 양발을 고정한 경우를 구분해야 한다. 두 참고작의 화면과 소리를 16구간과 13구간으로 나눠 대조했다.',
   actions='실제 계단에 다가가는 모습, 두 신발이 닿는 높이, 돌아 내려오는 모습을 짚었다. 같은 걷기를 멈춘 시연에서 계단만 내리고 올린 뒤 밑창까지 맞춘다.',
   recheck='참고작 29구간을 새 대사 48개에 연결하고 떨어진 장면은 나눠 39개 구간으로 표시했다. 원작의 구현을 단정하지 않고 처음과 끝의 같은 자세를 비교했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='시험 촬영에서 단에 신발이 가려졌다. 골반을 얼마나 내렸는지와 발목이 몇 센티미터 모자랐는지를 구분해야 했다.',
   actions='단의 폭과 카메라를 바꿔 밑창을 보였다. 아래쪽 발목의 오차를 표시하고 양쪽 무릎이 어떻게 달라지는지 보여 줬다. 두 원이 이미 떠 있는 장면은 효과음을 등장 시점에 맞췄다.',
   recheck='시험 화면 171장이 본 촬영과 일치했다. 각 판본의 시연 8,982프레임에서 관절과 접점 26,160곳을 대조했다. 앞발 밑 16.9센티미터 틈이 보정 뒤 3밀리미터 안으로 줄고, 난간과 손의 마지막 간격은 0.64밀리미터다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='처음 녹음의 빠른 숫자와 마디 표현, 발화 사이의 쉼을 점검했다. 마지막 음성에서 인식 차이가 열 곳 남았다.',
   actions='대사 아홉 곳만 새로 읽었다. 최종 파일을 구간별로 끝까지 들은 뒤 인식 차이와 긴 쉼이 있는 대목을 이웃 문장과 함께 다시 들었다.',
   recheck='두 판본 각각 9,444프레임, 한영 자막 각 48개와 같은 복호 음성을 확인했다. 대사 연결 47곳의 발화 레벨 차이는 최대 0.918 dB였다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-048'):run()
