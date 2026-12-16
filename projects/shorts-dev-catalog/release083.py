"""Publish episode 083 only into the local review packet after the viewer and media checks."""
from package083 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '8aaa5cd39b8ae448b94550ac2b9af1ceee2072e080b552b03f4c446769807342', 'validation.json': '870e1fabc7a58c771d520d622c8959e47c289d8c3f3de8035a2fcb9d36010992', 'mix-readback/audit.json': '7be51c194e60689f25ed77421e43a5c93943fb39f129339a09fd8a7e57238431', 'compare.json': '14bd9c3e83823df5cdac4b7d77724086ea5ccaa519fc0843b506ca34662b5572', 'levels.json': 'f2ad435408bdb65c80b9dfad6f323a97c9b42583661d9d7d7e8a34458afee6a2', 'subtitles.json': '20ef9abe3c46e0c877e5917a78fdcafa6174f44f21c37422a9e9a8f827f9a901', 'compare.jpg': 'e65b3bcf0101bb087f6b4bda32aedddb19a5d4e019f2d4a0fdf1f175b8eaa97d', 'continuity.json': 'e5617f06a39b55620d59e91c2b4eb52d6819050ee392721035997c0d593a28ce'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/083-viewer-check.json'
 assert sha(viewer)=='24f3f9619436819f823b78553c0987608741c0e206fbdaf2471d413ac76de8fb'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='64a1933932016d5fe39b934d2f77a0b13aa2cb519cca6f5514debabb90e7c76d'
 assert doc['files']['clean.mp4']=='30c5082945bbf90f1c9c41b03f5ce3634c39d39bcc91bbe8068166f641c697b8'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('083-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 8, 14, 19, 22, 24, 28, 30, 31, 33, 39, 44, 46, 51, 58, 62, 67]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==5698 and cut['frames']==6514
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert [marks[i]['dots'] for i in (14,27,34,37,49)]==[4,7,9,10,5]
  assert np.allclose(marks[39]['gems'],[[-1.746,3.73,0.]])
  assert [marks[i]['gems'][0]for i in (44,47)]==[[-4.,1.,0.],[4.,1.,0.]]
  assert len({p[1]for p in marks[60]['gems']})==len({p[2]for p in marks[62]['gems']})==3
  assert marks[6]['gems']==marks[70]['gems']==[[4.,1.,0.]]*3 and not marks[71]['gems']
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  flags=read(qa/'flags.json')
  assert sha(qa/'flags.json')==v['evidence']['flagEvidence']
  assert sha(P/'patches083.py')==flags['impl']
  assert flags['cuts'][variant]['sha256']==sha(qa/(variant+'-flags.png'))
  assert sorted([r[1]for r in cut['rawFlags']]+[r[0]for r in cut['lowContrastCompared']])==flags['cuts'][variant]['samples']
  assert cut['motionFrames']==5698 and cut['colorSamples']==36436
  assert cut['projectedSamples']==5698==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='a81f43f0d3b291113c1ebd09669ac5fe6f53f80ae1ce27604fc796eff67539d4'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'083/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==6514
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 desktop=read(qa/'player-desktop.json')
 assert sha(qa/'player-desktop.json')=='c3fe7479f0fe9d78602da04e8a1d44f764dbcc02fc0dfe389d3bca32540a5ce1'
 assert desktop['viewport']==[1366,860] and desktop['ended'] and desktop['rate']==1
 assert desktop['method']==sha(P/'probe083-desktop.cjs') and desktop['sha']==sha(dest/'captioned.mp4')
 assert desktop['decoded']==desktop['callbacks']==6514 and desktop['dropped']==0
 assert desktop['events']==player['events'] and desktop['src']==player['src']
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
 assert len(shots)==71 and len(continuity['readings'])==71 and len(continuity['joins'])==70
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,72))
 shotFile=P/'trials/083-reference-shots.json'
 assert sha(shotFile)=='e78787ea23c9bd77f443d8000687f89922777761a97e65335cae091099d7edcd'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/083-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B25']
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,72))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/083-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='한 상자에서 같은 순간에 출발한 보석 세 개를 어떻게 각각 보이게 할까?',
   actions='매직 마그넷 매니아의 조각을 보고, 같은 길을 따라 겹쳐 보이는 보석부터 시작했다. 양끝을 고정하고 두 손잡이로 위치를 바꿨다.',
   recheck='참고작 15곳을 71개 발화에 연결했다. 실제 게임 화면은 여섯 구간을 사용하고 곡선 계산은 직접 만든 실험에서 설명했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='같은 비율로 진행하면 항상 속력도 같을까? 도중에 손잡이를 바꿔도 될까?',
   actions='선 위의 35%를 세 번 찾아 금빛 점을 구했다. 두 손잡이를 출발할 때만 정한 경우와 중간에 바꾼 경우를 대조했다.',
   recheck='같은 시간에 움직인 위치 간격이 2.57, 2.85, 2.85, 2.57이었다. 시험 촬영 325장이 일치했다. 완성본 각각 5,698개 시연 프레임의 36,436곳을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),sha(qa/'player-desktop.json'),pins['compare.jpg']],
   observations='보석 세 개가 겹치는 순간과 갈라지는 순간, 높이와 깊이의 차이, 첫말과 끝말을 살폈다.',
   actions='발화 10개를 다시 녹음하고 영어 자막 12줄을 다듬었다. 두 영상에서 색이 달라진 부분과 배경 비중이 큰 마지막 부분을 원본에 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,desktopPlayback=desktop,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 첫 재생에서 {player['dropped']}장을 표시하지 못했다. 데스크톱 재검사에서는 6,514장을 모두 표시했다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-083'):run()
