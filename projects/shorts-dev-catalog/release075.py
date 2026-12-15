"""Publish episode 075 only into the local review packet after the viewer and media checks."""
from package075 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'b3718a834f662807ad49e33f1c15b191974f218c6ecffbf51902cdb370a6a651', 'validation.json': '7b3a36ff9ab2049737fdb19fb0ad821ee9dc9ba61f65809faf9f8bd34f318805', 'mix-readback/audit.json': '76e3c87317cf3418a7b97c229c2b31f8c44b06dd5cadea89d37c792c6a87ceb4', 'compare.json': 'e38eb37a4a9367eb9dfa34e8f083cc21cf357ac1188960c1c3ed55576e33e090', 'levels.json': 'f043233ecfaa5ed59fe311c2ab993b21f326cf78dd2d1b3d9d115510010a34d6', 'subtitles.json': 'a84a168b07ac2be28849f9c25938ae403c278b46e7f73ba08a3102398f907042', 'compare.jpg': 'a8e96d734dff6d242e4bef864ae7cd8f0211578c2d9917465fd37918c1a4c078', 'continuity.json': 'ad3caa7056454080026869a6393b855266c1144bd5abdead95de20554b7c075c'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/075-viewer-check.json'
 assert sha(viewer)=='04e26cd39a30121de2705694f0d3be0f9a241bc881546c5f5672c8acf68cb109'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='1e12dd1f24344af0a5995d9b3a459f9369da4c22bd1619c1204e52a306c6af23'
 assert doc['files']['clean.mp4']=='3be6d557caa20f91794401a3a3dfcae6c2f5e06c954e746a006b6febdd849b73'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('075-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5, 25, 41, 43, 44, 45, 46, 48, 49, 53, 57, 58, 66, 71, 72, 77, 78, 79, 80, 86, 88, 91, 92, 93, 94]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7887 and cut['frames']==9559
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[5]['stats'][:2]==[-3.68,.39] and marks[6]['stats'][:2]==[0,.14]
  assert marks[19]['stats'][2:4]==marks[34]['stats'][2:4]==[.82,1.04]
  assert marks[32]['stats'][4]==1 and marks[39]['stats']==[5]
  assert marks[49]['stats']==marks[57]['stats']==[5,7,9] and marks[59]['stats'][4]==0
  assert marks[67]['stats'][5]==0 and marks[68]['stats'][5]==1.2 and marks[71]['stats'][2]==1.6
  assert marks[75]['stats'][-1]==11.99 and marks[76]['stats'][2:4]==[.82,1.04]
  assert marks[80]['stats']==[12] and marks[87]['stats'][2]==1.
  assert marks[90]['stats'][-1]==3.93 and marks[92]['stats']==[10]
  assert marks[93]['stats'][2]>marks[93]['stats'][5]==.99
  assert marks[94]['stats'][-1]==11.99 and marks[97]['stats'][-1]==3.93
  assert cut['motionFrames']==7887 and cut['colorSamples']==33617
  assert cut['projectedSamples']==7887==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='c215849b35d90503bc9775a707369ddc871e7600a502fd954b4a955ff5c757f5'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'075/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==9559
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
 shotFile=P/'trials/075-reference-shots.json'
 assert sha(shotFile)=='c9989e8bd31aba82f2ece2b2ebc08eaccb150386d950e4f21eeb6a6df4d12b42'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/075-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B16']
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
 assert len(runs)==17 and {i for run in runs for i in run['cues']}==set(range(1,98))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/075-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='정문을 두고 돌아가는 로봇은 어디로 가라는 지시를 받은 걸까?',
   actions='무빙 아웃에서 물건을 옮길 길을 먼저 보였다. 자체 창고에서 상자를 제자리에 놓는 목표부터 되짚은 다음 문 열기와 진입을 순서대로 실행했다.',
   recheck='참고작의 17구간과 97개 대사를 연결했다. 독립 실황 6구간의 원본 836장과 60fps 표시 1,672장을 대조했다. 게임에서 사람이 내리는 선택과 로봇의 계획을 구분했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='정문 손잡이를 돌리지 못하면 어떨까? 옆문이 열려도 짐이 더 높다면?',
   actions='잠긴 문과 멈춘 셔터를 차례로 확인했다. 상자를 낮추는 동작 한 가지로 길이 달라진 뒤 입구를 99cm로 바꿔 같은 해법이 막히는 과정도 보였다.',
   recheck='시험 629장이 본촬영과 같았다. 양쪽 출력에서 시연 7,887프레임의 33,617개 지점을 각각 대조했다. 돌아가면 12점, 120cm 입구에 100cm로 낮춰 들어가면 10점이다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='세 문과 점수, 입구 높이가 빠르게 바뀐다. 숫자와 장소, 행동 순서가 잘 들리는지 확인했다.',
   actions='첫 교정에서 18개, 다음 교정에서 5개 녹음을 바꿨다. 최종 영어 자막 12곳은 시간을 유지하며 줄였다. 58과 77의 손잡이, 90의 마지막 음절과 94의 단위를 추가 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-075'):run()
