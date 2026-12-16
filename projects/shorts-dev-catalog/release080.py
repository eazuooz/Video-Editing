"""Publish episode 080 only into the local review packet after the viewer and media checks."""
from package080 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '6107c661773a79de33e440f2db616c56648b4eef0fa068627ce3bfd13a6691bf', 'validation.json': '7b5efba36b9df0d5fdeee16229da3cd4527fa25b82090bc640507e52a8d5fdc8', 'mix-readback/audit.json': '0742e352e9f58ebe80d70ca45896d1e3caf2b9a78fb3eb32b935de6a2cd71a40', 'compare.json': 'a537cb52bfcb5ef4621415bc8e7f12d85152e6c145dab327d6aa5144977c16be', 'levels.json': 'ae91e9e0ca8bf186231d9841065455f8cfa8742ddcdafe5c86a1530a68fef35e', 'subtitles.json': 'b6dac41b8cb60bfa3594817286a49ada0a81bf8a35051d492a57efbd35d73049', 'compare.jpg': '6e2d1a1b796de47bb0fb0099ee9c62307b36932e880670d9a3c014325169c711', 'continuity.json': '1ec939f65e5b7ae761de82fc029f703df50a33db231e82f3277a4ff61e36d19f'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/080-viewer-check.json'
 assert sha(viewer)=='c1f12b11fb01b360fd7b953485a8245bdea811734c0510870184e1653ba85ddc'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='8aa605cf08741eee77ad4819eea9c4cc3c2f23523a2f160741d44dcd87d7fa1a'
 assert doc['files']['clean.mp4']=='6c8687e8bad666d29891755cb06e0028ddc2445b78bb756e99fbea55edce8f83'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('080-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1, 22, 23, 24, 27, 29, 30, 31, 36, 37, 44, 45, 48, 49, 50, 60, 62, 63, 67, 71, 72, 76, 77, 79, 80, 81, 86, 87, 92]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7249 and cut['frames']==8656
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  def data(i):return marks[i]['stats']
  assert data(5)==data(62)==[1.5,2.25,1.,2.,1,.5]
  assert data(49)[3:]==[1.5,1,.25] and data(72)==data(87)==[1.5,2.25,2.25,2.25,6,0]
  assert data(91)[0]<4 and data(92)[:4]==[4.,0.,0.,0.]
  assert [round(x,2) for x in data(80)[-2:]]==[29.63,5.08]
  assert 0<cut['worstPatch'][0]<17
  dark=cut['lowContrastCompared']
  assert len(dark) in (103,104) and all(2951<=i<=3054 and d<2 and rho>.996 for i,d,rho in dark)
  assert cut['motionFrames']==7249 and cut['colorSamples']==10971
  assert cut['projectedSamples']==7249==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='0293ec1cfe1b66cfdc20287d43122c7d5e8f3cf8bd0870eed8e371e8f109c2ee'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'080/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8656
 assert [k for k,_ in player['events']]==['playing','pause','ended']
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
 assert len(shots)==97 and len(continuity['readings'])==97 and len(continuity['joins'])==96
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,98))
 shotFile=P/'trials/080-reference-shots.json'
 assert sha(shotFile)=='1089f2818254bb4f5c425bf0806eb309bdc822e26f44ec9a1931365c9e35b18b'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/080-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B22']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,98))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/080-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='물줄기는 올라가는데 불빛은 왜 늦을까?',
   actions='플래닛 코스터 2의 고리를 지난 뒤 직접 만든 분수에서 물과 조명의 높이를 재고 같은 시각의 표를 확인했다.',
   recheck='참고작 16곳과 발화 97개를 연결했다. 실제 게임의 계단과 경사로를 확대해 지난 칸에 머물 때와 사이를 잇는 차이를 비교했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='가운데에서 높이가 맞으면 나머지 시각도 전부 맞을까?',
   actions='1.5초에 1m, 2m, 2.25m가 나온 이유를 밝히고 간격을 4분의 1로 줄여 241시점을 측정했다.',
   recheck='유니티 시험 촬영 425장이 본촬영과 일치했다. 각 출력 시연 7,249프레임에서 색 표본 10,971개를 확인했다. 최대 차이는 29.63cm에서 5.08cm로 줄었다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='보간과 단위가 들리는지, 어두운 계단에서 디딤면이 보이는지, 조명이 수면에 맞춰 켜지는지 살폈다.',
   actions='26개 발화를 고치고 그중 5개를 다시 녹음했다. 영어 자막 46곳을 줄이고 계단의 명암을 원본과 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-080'):run()
