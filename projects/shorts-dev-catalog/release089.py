"""Publish episode 089 only into the local review packet after the viewer and media checks."""
from package089 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'd007025a24b4eeab49e5dd344e3a275d5149b4b3bce380183f06de384ef823ce', 'validation.json': '627fe6211924917f61698cacc3706232c236c03f9c1dd1e0743ed54ee691fe4b', 'mix-readback/audit.json': '6e613ba37958cf6f366ae075a72d8bdc21918235624db6c12e9e9a1a176eb179', 'compare.json': '4b78f8797ff9807a191904b5f531f86e63f040afdddd15d3e9d1a7fc3ce60f0f', 'levels.json': '2f42809580bb2d2d20ce0083f491cc89b785a6da431cb4774bec00570d5055fa', 'subtitles.json': '58c5f6330e9dc2281ddcf8465a1e72bb505af1c71abc29aa1d3b936127972a98', 'compare.jpg': 'fbf9b16bc0c75381f9c95429852186dd3faef80825f10e119e37fc22ca9a4a11', 'continuity.json': '58a2ba0c028c24bcdff8ca9354e0039b459cc001552289b56e47de1365cb257a'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/089-viewer-check.json'
 assert sha(viewer)=='f99b280cae6c4a0a6a09c0a09a674dfd22554887601bd2a95721f6121ffba462'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='fa9788b7c8c4347a1c4fbb582934c940a96792d70d51029c236f46a86cd5a7d5'
 assert doc['files']['clean.mp4']=='c24e5ba5373d20df12946dd6bd98e883449fd16207d87a89e090f528d37e6971'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('089-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[7, 29, 32, 48, 50, 60, 61, 62, 63, 67, 69, 72, 73]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7607 and cut['frames']==8555
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[12]['filled']>marks[10]['filled']>0
  assert [round(marks[i]['light'])for i in (27,29,31,32)]==[100,61,37,37]
  assert not marks[34]['smooth'] and marks[39]['smooth'] and marks[43]['noise']>0
  assert [marks[i]['cost'] for i in [49,50,61,63]]==[2,3,14,22]
  assert marks[64]['cost'] in range(14,22)
  assert all(marks[i]['filled']==marks[i]['paired']==240 for i in range(67,73))
  assert marks[69]['hall']==6 and marks[72]['aisle']==10
  assert marks[74]['filled']>marks[75]['filled']>marks[76]['filled']>0
  assert marks[77]['filled']==marks[79]['filled']>marks[78]['filled']>0
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==7607 and cut['colorSamples']==45642
  assert cut['projectedSamples']==7607==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='1426da5b5643c3a6cd99aeac8c233dd81a8784ed919d4aac9caaa96496bac12a'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'089/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8555
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8554
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 13, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==81 and len(continuity['readings'])==81 and len(continuity['joins'])==80
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,82))
 shotFile=P/'trials/089-reference-shots.json'
 assert sha(shotFile)=='ab5ced8d3e0507869f654d93f86bcb4fd9fcd99878bacd7c00cb38aaa3d895b3'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/089-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B32']
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  label=' + '.join(dict.fromkeys(entry['shot'] for entry in row['cuts']))
  assert (pair['ref'],label+' · '+pair['note']+' → '+pair['extension'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=row['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==19 and {i for run in runs for i in run['cues']}==set(range(1,82))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/089-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='왜 안개는 담을 통과하지 않고 열린 문으로 돌아올까?',
   actions='발헤임의 안개를 살핀 뒤 온실에서 안개가 갈 수 있는 곳과 눈에 들어오는 빛을 나눠 설명했다.',
   recheck='참고작 19구간과 해설 81줄을 대조했다. 실황 여섯 구간과 Unity 실험 50개를 확인했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='같은 양의 안개라도 바라보는 방향에 따라 왜 더 짙어질까?',
   actions='같은 240칸을 놓고 눈앞에 겹친 여섯 칸과 열 칸을 비교했다. 문을 돌아 도달하는 거리와도 구분했다.',
   recheck='시험 375장이 일치했다. 자막본과 클린본 각각 시연 7,607프레임에서 45,642개 지점과 표시 상태를 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='담을 돌아 도착하는 길과 빛이 지나는 길을 나눠 보고 비어 있던 부분이 다시 차는 모습까지 확인했다.',
   actions='음성 21줄을 고치고 영어 자막 34줄의 표현을 줄인 뒤 전체 음성과 자막 시각, 발음과 경계의 음량을 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-089'):run()
