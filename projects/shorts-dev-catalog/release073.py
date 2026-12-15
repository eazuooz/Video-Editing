"""Publish episode 073 only into the local review packet after the viewer and media checks."""
from package073 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '894c73a15975ced750cbfcbb1fa7fcbee69d8e294978ebccbefa8b7ccd16430e', 'validation.json': '8fc48e8436ea67e6a5e55aa29ea42f09f99328c7405d4f5c80761bee369a0756', 'mix-readback/audit.json': '1708ca53bcf9742096d98abbc1c5a611e2f151e5d89029b3b430b81f40ccc35a', 'compare.json': 'd3b4b036d96fb9c8a91fd680e709e3db08e4faa63f6379546f1c02fc4961d2c8', 'levels.json': '04ff7e829a6446846f7a1a6dff0a0a7d2378f3b915c234851acdcb7f46bbd9f1', 'subtitles.json': '3128a888c3cd66f917cfaddf3bf2e511b80b65f390f393188344518e6f4750b6', 'compare.jpg': 'a661729317e330ebee20e44a34bdbd049206ffd74a1408ddce0756b9a1ee7fbc', 'continuity.json': '7a540fb82d27052ba831fa57e0a5f70f37079944d2d5369e24fdada67c9f56b8'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/073-viewer-check.json'
 assert sha(viewer)=='5047a789cdbf6071bc96bf9540ad2a7ed6678d8f743f02804735827e18a736c8'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='b382e718070f217046ddf446d4020e247181f641395da3814229d456ae711eca'
 assert doc['files']['clean.mp4']=='1010f09eb1b34cf5f49e092b536988c5ad56340eda5b46c92e6ced139486e00f'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('073-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1, 7, 10, 11, 14, 15, 17, 18, 19, 22, 29, 40, 54, 56, 58, 61, 63, 64, 65, 66, 68, 69, 70]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==9049 and cut['frames']==10647
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[5]['triangles']==56 and marks[6]['triangles']==72
  assert marks[10]['step']==12 and marks[15]['stats'][1]==60
  assert cut['replaced']==108 and cut['worstPatch'][0]<17 and marks[22]['stats']==[4,6,3,5]
  assert marks[19]['stats'][-1]==28 and marks[32]['triangles']==112 and marks[37]['triangles']==56
  assert marks[43]['count']==3 and marks[43]['step']==4
  assert all(marks[j]['triangles']==72 for j in (48,53,54,57))
  assert marks[50]['triangles']==90 and marks[55]['stats']==[12,0,1]
  assert marks[61]['stats'][0]==14 and marks[66]['stats'][:7]==[14,10,10,10,16,13,15]
  assert [marks[j]['stats'][-1]for j in (67,68,71)]==[28,16,17]
  assert marks[79]['stats']==[34] and marks[88]['step']==12
  assert cut['motionFrames']==9049 and cut['colorSamples']==83381
  assert cut['projectedSamples']==9049==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='c47db3228d6a626c6dff4c65d5624f188788e3f00156305c2e70ca2c976ad0ba'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'073/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10647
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
 assert len(shots)==88 and len(continuity['readings'])==88 and len(continuity['joins'])==87
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,89))
 shotFile=P/'trials/073-reference-shots.json'
 assert sha(shotFile)=='80574866fd346b98df99e1e758359648cd5347cd4749e2550d5e4ffb2996e94d'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/073-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B14']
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
 assert len(runs)==16 and {i for run in runs for i in run['cues']}==set(range(1,89))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/073-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='다리가 무너질 때 화면까지 멈춘다면 어떻게 할까?',
   actions='다리의 붕괴를 먼저 보여 주고, 장식 천을 나누는 별도 실험에서 모양이 잠깐 고정된 동안 무엇을 할 수 있는지 추적했다.',
   recheck='참고작 16구간과 88문장을 대조했다. 게임 원본 799장을 순서대로 1,598프레임에 맞췄다. 배는 열린 틈을 지나며, 예시 시간과 천 실험은 실제 게임의 측정치나 구현이 아니다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['retake']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='끝이 두 갈래인 천을 한 번 자르면 왜 두 조각이 아니라 세 조각일까? 한 장에서 할 일을 나누면 시간이 얼마나 남을까?',
   actions='원래 모양과 현재 모양을 겹쳐 보고 두 꼬리를 같이 잡아당긴 경우와 따로 움직인 경우를 비교했다. 10밀리초에서 11밀리초로 다른 작업이 늘어나면 같은 분배도 한도를 넘는다.',
   recheck='시험 630장과 첫 본촬영을 대조하고 막대 61장을 다시 촬영했다. 두 영상에서 각각 9,049프레임의 중심점 83,381개와 예시 최대 시간 28, 16, 17밀리초를 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='초판 2602프레임에서 막대 두 개가 같은 면을 차지해 줄무늬가 생겼다. 낭독에서 숫자와 용어도 놓치기 쉽다.',
   actions='네 색 막대를 먼저 가로로 벌려서 내려놓은 뒤 각 시간을 표시했다. 발화 열 개를 다듬고 한 문장을 한 번 더 녹음했다. 짧게 보이는 영어 표현 24개를 원래 시각에 맞게 줄였다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-073'):run()
