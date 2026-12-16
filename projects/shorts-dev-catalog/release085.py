"""Publish episode 085 only into the local review packet after the viewer and media checks."""
from package085 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '314405e65e3a7e7103c1eda41569ea55a741be632e23cd3111dc699afdc56157', 'validation.json': '9db914c37c7a60cec364e6f1e6c1d636008646e29923964d022a92bcfa7b9812', 'mix-readback/audit.json': '2dffbf0899e0f8206c70155d72edf377108af532de4d9b6ebfe03664b11476f7', 'compare.json': 'a1bec75953ea28b64f2f2eec7055959ef8a91cc434c38a3c9a22072a1894af33', 'levels.json': '84134c610b8ca890904a5a4499190a8555eeed3e6d2a32a5047a9b1e1013ac2b', 'subtitles.json': 'b4edbd998e8cb0e173f1b00b8af2a7251e45b79973cc4ccfb6f0423e145a7c71', 'compare.jpg': '0df22c825234c40eb89811b4b4e383c5c7726fab81f04ff884599e836626e1ff', 'continuity.json': '619ed3446f7c4ca97828de71a2a12ebb0912a670d9e631fa2c6000c10ffdb222'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/085-viewer-check.json'
 assert sha(viewer)=='0e86f7695c511c6516ead1c6f4825e81809f8a8ca649344e0327ac0e6e46191f'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='31e2727cdadf228cf57f654f8a6d3d3cf99ac68b43ad8f9f7638edc28819bd05'
 assert doc['files']['clean.mp4']=='a46c4da5fed5b521cdc7fae295468e493ab5e1cc5f540e9a80ad46c43e07d704'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('085-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 12, 22, 29, 30, 42, 49, 53, 58, 60, 65, 73, 74, 78, 82]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7591 and cut['frames']==8527
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[4]['step']==59 and marks[29]['step']==59
  assert marks[25]['nearest']<1 and marks[26]['nearest']>1
  assert marks[36]['checks']==24
  assert round(marks[49]['nearest'],2)==.49 and round(marks[61]['nearest'],2)==1.22
  assert abs(marks[53]['nearest']-1)<1e-12 and marks[54]['nearest']<1
  assert marks[56]['checks']==6 and marks[60]['checks']==3
  assert marks[65]['checks']==30 and marks[65]['active']==21 and marks[67]['active']==20
  assert marks[65]['trees']==marks[67]['trees']==24
  assert marks[69]['trees']==marks[72]['trees']==59
  assert [marks[i]['active']for i in (69,70,71,72)]==[3,1,1,0]
  assert marks[74]['step']==marks[75]['step']==56
  assert marks[79]['dots']==marks[81]['dots']==marks[83]['dots']==100
  assert marks[81]['nearest']<.15 and marks[83]['nearest']>1
  assert marks[84]['dots']==200 and marks[86]['trees']==118
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['rawFlags'] and not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert cut['motionFrames']==7591 and cut['colorSamples']==14278
  assert cut['projectedSamples']==7591==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='5a6a185cfcef82fa450013e0f634485595e6af87946fd30118f026d28964926e'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'085/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8527
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8526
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
 assert len(shots)==86 and len(continuity['readings'])==86 and len(continuity['joins'])==85
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,87))
 shotFile=P/'trials/085-reference-shots.json'
 assert sha(shotFile)=='2a2d9e647b60eb5a135fd4ad8d12124bb1f727019abfbd72d688bd1170a0c027'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/085-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B27']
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,87))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/085-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='무작위로 심으면 왜 나무 두 그루가 붙을까?',
   actions='실황 속 줄기 사이를 지나 직접 만든 숲으로 들어간다. 같은 넓이에 같은 수를 심고 일 미터보다 가까운 쌍을 세었다.',
   recheck='참고작 15구간과 86개 대사를 연결했다. 마인크래프트 여섯 장면과 유니티 33개 시연에서 나무 간격과 출발점 간격을 비교했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 나무에서 충분히 떨어져 있으면 항상 심을 수 있을까?',
   actions='다른 이웃과 49센티미터만 떨어진 후보가 걸러진다. 30번 실패해도 실제 나무는 남겨 둔다.',
   recheck='59그루 사이에 가까운 쌍은 56쌍과 0쌍, 출발점 100곳에서는 63쌍과 0쌍이다. 시험 촬영 400장이 일치했다. 각 영상 7,591프레임의 14,278곳을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='최소 간격, 가까운 두 줄기, 판정 원, 이웃과의 거리와 마지막 섬의 출발점이 보이는지 확인했다.',
   actions='음성 38줄을 고치고 이 중 7줄을 한 번 더 녹음했다. 영문 자막 27줄을 다듬었다. 음량 검사에 잡힌 끝 문장을 다시 들었다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-085'):run()
