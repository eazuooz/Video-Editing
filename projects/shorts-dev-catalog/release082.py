"""Publish episode 082 only into the local review packet after the viewer and media checks."""
from package082 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'a6b81d0c692ef9f43a9f58885dfcc8a4162c1cc2b735eb6c8f8355ca0531f4f1', 'validation.json': '7797cacc32f3b2352d3e99efd42222030fcf21b73b4f398fd5d3c1c1c99ce010', 'mix-readback/audit.json': '1e1e8684a105dc53acafc62825b562227b4f85a47ed7c880cf80985c28106fea', 'compare.json': '8c448384cd3b3d7c064f934a6c852acb745b223391f962465654ec7838a5c3dc', 'levels.json': '91f29fb751005ad68804681215b299731745a877d8a5e55a0dd69bd5583e902b', 'subtitles.json': '7262b54a131b7d494cdf9f9d004e696e3d536a1d645f24645468e3dc612e77c9', 'compare.jpg': 'e3f2655eb5db86af30d8cd8c34bd0e0288e9097e1b7b87ba1d28a19eaf24f66e', 'continuity.json': '9cb398aa09c8afc917e27b2abf70902e9fce6b53b5ceb4e25a75b5f7740edda9'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/082-viewer-check.json'
 assert sha(viewer)=='875d88580e8a673835b3136ecab35e7ca75833c81133bbcb17e0e4b991c18319'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='ced25bb3a066172a6bb9658f573bcb2bc763af2a71d5e06a3120a934ff371376'
 assert doc['files']['clean.mp4']=='7177e0d381494163776c2591384cdb85d88807f816719d98e1d641bd12c09eca'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('082-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[8, 10, 11, 16, 20, 35, 52, 55, 58, 65]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==5865 and cut['frames']==6809
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  for i,counts in {34:(0,0),38:(8,12),52:(12,12),57:(6,6),58:(6,6),60:(0,0),62:(0,8),65:(0,4),66:(0,0)}.items():
   assert (marks[i]['wet'],marks[i]['detour'])==counts
  assert marks[34]['heroX']==marks[72]['heroX']==3.24
  assert marks[38]['heroX']==1.2 and marks[58]['heroX']==2.3
  assert 1.2<marks[62]['heroX']<3.24
  assert 0<cut['worstPatch'][0]<17 and not cut['lowContrastCompared']
  assert cut['motionFrames']==5865 and cut['colorSamples']==51574
  assert cut['projectedSamples']==5865==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='5aeca3de31b26ebb2ef3da823fb672eb3387d5af63684b02287d193734f71f34'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'082/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==6809
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==72 and len(continuity['readings'])==72 and len(continuity['joins'])==71
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,73))
 shotFile=P/'trials/082-reference-shots.json'
 assert sha(shotFile)=='bdd29f4bcb1219e3fc64bbec61430e6a6e6d4828f7f4f9930a12eac20c01956b'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/082-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B24']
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,73))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/082-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='좁은 다리 앞에서 줄을 바꿔도 어떻게 처음 자리로 돌아갈까?',
   actions='피크민의 다리 진입과 이탈을 보고, 양 열다섯 마리에 줄마다 다섯 자리씩 표시했다. 가운데에서 오른쪽으로 두 칸 떨어진 양을 다시 찾았다.',
   recheck='참고작 15구간을 새 발화 72개에 대응했다. 직접 만든 실험에서 보행면, 무리의 경로, 각 양이 갈 자리를 구분했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='건너편이 풀밭이면 그 자리로 곧장 가도 될까?',
   actions='점선을 물 위로 그어 중간에 막히는 위치를 짚었다. 같은 출발 대열로 다리 폭만 바꾸며 돌아간 양이 열두 마리에서 여섯 마리, 다시 영 마리로 바뀌는 모습을 비교했다.',
   recheck='시험 촬영 330장과 일치했다. 두 영상 각각 시연 5,865장의 색 표본 51,574곳을 대조했다. 빈자리가 물 밖으로 먼저 나오고 여덟 마리가 아직 우회하는 시점도 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='앞줄부터 돌아오는 순서, 고리와 양의 거리, 짧은 말끝과 음량을 확인했다.',
   actions='7개 발화를 다시 녹음하고 영어 자막 23개를 읽는 시간에 맞게 다듬었다. 물 표식과 양 끝의 위치를 점검하고 다시 가운데에서 오른쪽 두 칸인 자리로 돌아오는지 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-082'):run()
