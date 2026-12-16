"""Publish episode 097 only into the local review packet after the viewer and media checks."""
from package097 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'f4d1016ccf96fd7f4ddce5880c85134107fb87cf7a9d962b480047fb06eeeee1', 'validation.json': '32d9a548e5f82dfc81d9226d8054b77d2ae8984beb6c30c7713c9dba2dab4ed5', 'mix-readback/audit.json': '6385679b3f87e3a60ee061964f8f9d7c0535820ae861b7941adcfd56b05bfbac', 'compare.json': 'a31aa626adede6b408c1901bc7ec0d782de39f562ef1a58263d4c29fe01c818b', 'levels.json': 'bbed873157977459e2fa1458e8d9b6fe61a08636751c52010ee0719baf0634c4', 'subtitles.json': '29733f46c65275ab60d0851bf18b7ce3be9d1874ff0c1a5c59785e61146e806c', 'compare.jpg': 'f018ea1a563cff95431e86254a6f82d1cd0813a374f1510e3c6e5db71d6381a6', 'continuity.json': '014809cd121e7e039971e646c26bf744b29d3bdcd75a61bf5b5a2200a499b551'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/097-viewer-check.json'
 assert sha(viewer)=='6da426bbb7afa52fef1fbe5764afc463da586f8a863da7a93f1686304e5250a2'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='77de3ebf107c3432a540ed87dfd3087dad5457f04e1eb6680d2409ba0dd41ffa'
 assert doc['files']['clean.mp4']=='925ccbd2f300ad4adcca37dbe8e6d6e984b3c9a876d32aec6e07524c9f648fa3'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('097-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 10, 23, 32, 40, 41, 48, 50, 64, 70]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7368 and cut['frames']==8448
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[7]['span']==2.4 and len(marks[11]['status'])==6
  assert [marks[k]['status'][0]for k in [16,17,19,26,27]]==[0,1,2,0,2]
  assert marks[24]['actors']==7 and marks[27]['guests'][0]==6
  assert marks[32]['status'].count(3)==2 and marks[32]['actors']==4
  assert marks[38]['guests']==[-1,-1,0,1,-1]
  assert [marks[k]['width']for k in (46,48)]==[1.2,2.15]
  assert marks[57]['guests']==[0,2,1] and marks[61]['guests']==[0,1,2]
  assert marks[66]['guests']==marks[74]['roles']==marks[76]['guests']==[1,0,2]
  assert marks[81]['status']==[2]*6
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==7368 and cut['colorSamples']==44208
  assert cut['projectedSamples']==7368==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='4b313a15f21a41b811a7d687eb2cde73d3e1d2a0006c0802dfb33441775fd6e9'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'097/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8448
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8447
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
 shotFile=P/'trials/097-reference-shots.json'
 assert sha(shotFile)=='18eab26f036d9a3f27c1bb3272e753150829507f7d6ef94e2fdc1cea0593091f'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/097-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B42']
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
 assert len(runs)==17 and {i for run in runs for i in run['cues']}==set(range(1,82))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/097-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='같은 공사장에 모인 일꾼이 한곳에 겹치지 않는 이유가 뭘까?',
   actions='실황의 일꾼에서 출발해 자체 모닥불에서 같은 점으로 몰릴 때와 여섯 자리에 나눠 설 때를 비교했다. 출발할 때 선점하고 도착하면 색을 채웠다.',
   recheck='참고 영상 17구간과 81줄을 대응했다. 0 A.D. 실황 여섯 구간을 자체 Unity 시연 45개와 대조했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='벽이 두 자리를 가릴 때와 긴 탁자 앞에서는 어디에 설까? 줄을 선 뒤 간격이 바뀌면 어떨까?',
   actions='벽에 걸린 두 곳을 제외했다. 탁자는 앞줄만 허용했고 다섯 사람의 대형에서는 사람 수를 고정하고 간격만 넓혔다.',
   recheck='시험과 본 촬영의 375개 시점이 일치했다. 자막본과 클린본에서 각각 시연 7368프레임과 표시 위치 44208곳을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='길이 교차하지 않으면 전체 거리도 가장 짧을까? 실황만으로 내부 계산은 알 수 없다.',
   actions='자체 예시에서 세 사람의 배치와 거리 표를 함께 비교했다. 해설 23줄과 방향이 바뀌는 실황 확대 다섯 장을 수정했다. 최종 소리의 접합 80곳과 인식 차이 열 곳을 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-097'):run()
