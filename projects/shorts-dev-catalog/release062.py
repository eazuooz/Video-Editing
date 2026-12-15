"""Publish episode 062 only into the local review packet after the viewer and media checks."""
from package062 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '7ea0a58d6986fab3d595b8da3e4170ff1be75b9de197bcd69585b01c2b0d983b', 'validation.json': 'e2292a3d4f40b22991ba70dcd5b711f4b6162c8cf6e100ec9aae26847dcb1fb4', 'mix-readback/audit.json': '0e2bce48d5419cb377f635fca54a22ab47c93c86cc74d8c18c97d564e934eaba', 'compare.json': '71ecf8917fa672252aef1b2b614be1e1a0205f318de3440cac9c6164e34b8f1a', 'levels.json': '5cc5c5bd6561ed65ef10eb2c8fcd44dec6fb978de8d8f86a206c940e1773ffac', 'subtitles.json': '5ae854af19d8323fa0ad227d78672b2498619427e2863c2e0ee87d588886bd2e', 'compare.jpg': 'a28505c019556a82febf96eaf3d599ef7dbae8bd399d839450ab056fb9d84802', 'continuity.json': '24624e458e2d33c081e68db9ca69a36a4719368c71e7ed2ca96aa02a22da36d1'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/062-viewer-check.json'
 assert sha(viewer)=='e920ba0bb2dae75be1fd826f34a4349035f91af90771305bb62dec910ae74c1e'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='afff8407e3b1a7ba2fd82b95a8b5a05878fc0a719feee3b6419570737df2ed3f'
 assert doc['files']['clean.mp4']=='dae9d2b93a9604a47ee29ec5443fa2de2493652a2eaf0662453f69c32476b0cf'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('062-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1, 13, 26, 29, 30, 38, 41, 44, 47, 48, 54, 57, 58, 59, 63, 70]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7905 and cut['frames']==10065
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[7]['travel']==7 and marks[12]['scale']==.6
  assert marks[25]['corners'][:2]==[1.5,1.5]
  assert marks[43]['sweep']==6 and marks[59]['nearRow']==[-2,2,2,2] and marks[59]['farRow']==[-6,6,6,6]
  assert marks[64]['heading']>0>marks[65]['heading'] and marks[69]['height']==0 and marks[74]['height']==1
  assert cut['roadFrames']==5620 and cut['widthSamples']==3298
  assert cut['projectedSamples']==7905==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='e5bf8183f03511bfd51288fed481704ac87ebf143fe57af5604e97a4b47d224b'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'062/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10065
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 5}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==76 and len(continuity['readings'])==76 and len(continuity['joins'])==75
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,77))
 shotFile=P/'trials/062-reference-shots.json'
 assert sha(shotFile)=='35183f36bba984ba788b7d88649166be7758b163f8fee8b00ab33f1c43532751'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/062-reference-listening.json')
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
 assert len(runs)==18 and {i for run in runs for i in run['cues']}==set(range(1,77))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/062-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작 A63의 지도 축소, 타일 좌표, 이동과 회전, 줄마다 다른 폭이라는 순서를 에프제로에서 확인할 수 있는 질문에 연결했다.',
   actions='파란 기체 쪽으로 출발선이 오는 장면을 우편차의 실험으로 바꿨다. 실제 회전과 도로의 원, 마지막 점프를 각각 시연과 대조했다.',
   recheck='원본 18구간에 새 대사 76줄의 시각을 연결했다. 실제 게임 6구간의 2,160프레임과 같은 순간의 확대 영역을 확인했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='전체 지도를 줄이면 아래쪽 길까지 좁아진다. 양옆을 모으는 효과와 배경 회전의 차이를 나눠 봐야 한다.',
   actions='같은 폭의 도로 두 칸을 네 칸과 열두 칸 속에서 비교했다. 줄마다 읽는 범위를 늘리는 과정을 지도와 도로에 동시에 표시했다.',
   recheck='시험 촬영의 480개 위치와 본촬영이 일치했다. 판본마다 도로와 차량이 있는 5,620프레임을 분류했고 폭 3,298개를 검사했다. 게임 점수 일부는 고양이와 겹치지만 출발선과 점프 장면은 보인다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='자동 인식이 윗변을 이 뼈로, 아핀을 앞핀으로 기록했다. 최종 믹스의 해당 발화와 지도 네 칸, 브라운관, 에프제로를 재청취했다.',
   actions='원음 11줄을 바꾼 뒤 그중 4줄을 다시 녹음했다. 전체 믹스는 17개 구간으로 나눠 들었고 인식 차이 16곳과 결말을 포함해 12구간을 다시 들었다. 영문 18곳을 다듬었다.',
   recheck='이음 75곳의 최대 차이는 1.341 dB였다. 두 판본 각각 10,065프레임과 한영 자막 각 76개, 실제 게임 표지와 설명 끝 음악 출처를 대조했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-062'):run()
