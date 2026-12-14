"""Publish episode 058 only into the local review packet after the viewer and media checks."""
from package058 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '51b45c3f91371c33b7d67e3be76f975b78cfa24fa18cb116b65b66a19357d47a', 'validation.json': '8d38176a8b8ed6c20369a5979c3498d62fde59926050450074c17033bd61dbb0', 'mix-readback/audit.json': '289cdc92f95e266d8a438b272fcdb87d758f0749b6626b66ff32dfb2cc6502a5', 'compare.json': '4918c383a995c40a7fe1202b39ec50d4fd73dcf998cf71c967d0ec49fa5303a9', 'levels.json': 'f42e936d77584a49c479e76dd01748bb208ea16fba9dbde6e9f124dd09ae6b53', 'subtitles.json': 'ae8dfe6d9f39483ee892809bc64bdd232905ae7ca3bf6fed732398082a2da376', 'compare.jpg': '2e8c069a4e32b1016dc2030821f8a1ccde514a0fd5de29de81ce46220dfd13b5', 'continuity.json': '19ce5addcfdd22f5ee82c448831338780d4489030492f46ae7186b35324a968d'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/058-viewer-check.json'
 assert sha(viewer)=='4b9193407d8911ad1dcdcaa8aced0dd75d44984ea986ac16e34569f227091c13'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='1e5425a577aaec1dbe686445828316a83f1a05593ef8dca31a331c58d2729570'
 assert doc['files']['clean.mp4']=='8b6324281165896f6bd125431affb492ae8521c17878090082531faaf52db794'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('058-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[13,16,24,31,42,59,60]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6562 and cut['frames']==8680
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert (marks[20]['pathA'][2],marks[20]['pathB'][2])==(-2,0)
  assert marks[21]['pathA'][3:]==marks[21]['pathB'][3:]==[-1,-2,-3]
  assert marks[40]['lamps'][:5]==[0,0,1,0,0] and marks[42]['lamps'][5:]==[0,1,0,0,0]
  assert marks[59]['lamps']==marks[63]['lamps'] and sum(marks[63]['lamps'])==9
  assert [marks[i]['count'] for i in (59,63)]==[25,5] and cut['lampSamples']==39666
  assert cut['projectedSamples']==6562==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='63674ee07ef318cbd7c1f2ce71e0be1e4ad55d8d3b6b4f0bfaf71c1788b35da1'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'058/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8680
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
 assert len(shots)==65 and len(continuity['readings'])==65 and len(continuity['joins'])==64
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,66))
 shotFile=P/'trials/058-reference-shots.json'
 assert sha(shotFile)=='4b12585e54246fa117a183cabdd232c524fd387095670161858e99d9d6bc9662'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/058-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note']+' → '+pair['extension'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=row['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==22 and {i for run in runs for i in run['cues']}==set(range(1,66))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/058-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='A58의 입력 기록과 명령 위치, 여러 입력을 다루는 개념을 대조했다. 도착점만으로는 눌렀던 방향의 순서를 알 수 없다.',
   actions='트랙매니아의 화살표에서 시작해 다섯 입력을 먼저 차로 읽고 다시 전구로 읽었다. 역사적 시연과 자체 실험의 동작 범위를 구분했다.',
   recheck='참고작 22구간을 새 대사 65개와 대조했다. 실황 여섯 곳의 2,118프레임과 확대 장면은 같은 순간을 쓴다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='도착점만 물어보는 화면에서 이동한 경로가 보였다. 설명판에서 켜지는 위치가 질문보다 앞섰다.',
   actions='첫 질문에서는 입력과 이동 흔적을 걷고 여섯 대목에서 답이 나오는 설명을 늦췄다. 둘째 박자의 차이와 셋째 박자의 합류를 두 차로 보였다.',
   recheck='수정한 시험 촬영 503장이 본촬영과 같다. 판본별 전구 39,666개 상태를 대조했다. 25박자와 5박자에서 같은 아홉 개가 켜진다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='일부 발음과 짧은 말끝을 고쳐야 했다. 영어 자막 49번은 앞 질문 뒤에 주어가 빠졌다.',
   actions='두 차례에 걸쳐 각각 11개, 7개 대사만 다시 받았다. 최종 믹스를 나눠 듣고 전사 차이 7곳과 말끝, 이음을 포함해 11구간을 다시 들었다. 영어 자막 49번에 주어를 넣고 모든 시각을 대조했다.',
   recheck='순서도와 굽이가 앞뒤 문맥에서 들린다. 64곳의 이음에서 최대 음량 차이는 1.273 dB다. 두 판본에서 각각 8,680프레임을 검사했고 음성과 한영 자막 65쌍의 시각을 대조했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-058'):run()
