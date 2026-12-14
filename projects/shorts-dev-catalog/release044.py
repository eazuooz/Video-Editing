"""Publish episode 044 only into the local review packet after the viewer and media checks."""
from package044 import *

def run():
 report=check_master()
 pins={'validation.json': '16147071d7ef171194d3ef893139db6c7253be1bd9d7517c1abc6ba2127e3575', 'mix-readback/audit.json': '11fe78b8d3700e7add2af3d6c712f504403d634a7a7cb5f870f2739f383fcc2d', 'compare.json': 'aa1f4f9fc52d9d8f822d7ab017130c97febf030616e4d243da9e16833d24b448', 'levels.json': '778f062c68979f86f9ba19938ff4e9e7a4b53790eacbdd04787fe0d33b53e289', 'subtitles.json': '3ec5bdd28736ac28eaa59a1ac1499ee1fbfac25296ad79a7acf5ede9ffa94410', 'compare.jpg': '7413a032e81284da036938931a86d734aa15d069e38f1a1fcdb005834c547649', 'continuity.json': '844a695aad76bf583dbc6c7bad9fb7918bb0c6c190fdc19fd72e127691cd01d4'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/044-viewer-check.json'
 assert sha(viewer)=='2a8505702ff8d5edd437276aa49d8e5a8e57c3148f59677b1d5099f8db36d443'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='55bed0002cd7cd5b51480d0931ddf06496422dc0947d27489d2ff75db6d5971b'
 assert doc['files']['clean.mp4']=='91464a99808a6dbc4e40f96d1eea48299db12d46d804fa3db2677996fbd9559c'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('044-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1, 2, 10, 11, 12, 15, 16, 18, 19, 21, 22, 23, 24, 25, 29, 36, 41, 42, 43, 44, 45, 46]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6125
  landmarks=cut['landmarks']
  assert landmarks['17'][4]<landmarks['18'][4]<landmarks['19'][4]
  assert landmarks['23'][3]>landmarks['23'][1]>landmarks['24'][3]>landmarks['25'][3]
  assert landmarks['33'][1]>landmarks['33'][3]>540>landmarks['34'][3]>landmarks['34'][1]
  assert landmarks['41'][2]<landmarks['40'][2] and landmarks['43'][4]<landmarks['42'][4]
  assert landmarks['46'][1]==landmarks['46'][3]<landmarks['45'][1]
  assert all(r[1]<10 for r in cut['carChecks'].values())
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='eb11c0b90b375e2a9f23d690732ff0d1929a464fe08374bfaabd354e47e30bbe'
 assert player['ended'] and player['decoded']==6714
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores=dict(comprehension=24,visualEvidence=18,direction=14,continuity=14,demonstration=9,accuracy=9,audioCaptions=5)
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==47 and len(continuity['readings'])==47 and len(continuity['joins'])==46
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,48))
 shotFile=P/'trials/044-reference-shots.json'
 assert sha(shotFile)=='7256e35f610360d2c5760fa4e0e5231eab16cc9ec5bdf8ea94cef64ab6c7d1f4'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/044-reference-listening.json')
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,48))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/044-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='트랙매니아의 실제 경주를 본 뒤 네 명이 있는데도 마지막 한 자리가 비는 이유를 묻는다.',
   actions='공개된 2대2 조건에서 출발해 가상 대기실의 응답, 점수, 팀 조건을 나눴다. 똑같은 후보가 들어오는 두 방에서 25초 대기와 10초 대기를 비교했다.',
   recheck='A39의 15개 설명 구간을 47개 대사에 빠짐없이 대응시켰다. 실제 캠페인 주행 4구간 589프레임을 원속도로 사용하고 매칭의 수치 실험은 Unity로 표시했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='39번에서 다른 팀이라는 글이 움직이는 차와 겹쳤다. 25번의 감점 수치도 가장자리와 가까웠다.',
   actions='두 팀 표식을 출발선 위에 모으고 −15는 차 아래로 옮겼다. 세 명으로는 두 경우 모두 출발할 수 없다는 반례를 넣었다.',
   recheck='Unity 7개 시연의 115개 시험 시점과 본 촬영을 대조했다. 자막본과 클린본 각각 시연 6,125프레임을 검사하고 승리 +5, 무승부 −5, 패배 −15와 서로 다른 합류 시점을 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='34번 발음이 모호하고 39번 말끝이 작았다. 40번에서 다시 어느 차를 봐야 할지 불분명했다.',
   actions='세 문장을 다시 녹음했다. 전체 111.9초를 나눠 듣고 숫자와 고유명사 등 자동 전사가 달랐던 곳과 73초의 접합을 다시 들었다.',
   recheck='1080×1920 60fps 자막본과 클린본 각 6,714프레임, 375픽셀 화면 표본 47장과 한영 자막 각 47개를 대조했다. 음량은 −16.42 LUFS, 최대 −1.86 dBTP이며 46개 접합 중 최대 차이는 0.715 dB다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-044'):run()
