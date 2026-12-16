"""Publish episode 093 only into the local review packet after the viewer and media checks."""
from package093 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'd0ed23acc9a2b109b84376264dcc3d424b5687aab0cf766e71a5e9b871000382', 'validation.json': 'dab5c64d144d08a5f2c898a4ab836719ed362003d8a26680dd06079172b13630', 'mix-readback/audit.json': 'a4433ffda579cd3b0e7100e339da10513fd1cb03cafa3b031f43a9f62d87c867', 'compare.json': 'c3bdbb54da75d7bd04e4a0bd026d8f61b6d39859579789e9f791ff990535b7c0', 'levels.json': 'ce1dc4db6ca68792ba9935b3344524e26dbe37bc1dc87cf223d5b7baf7294c39', 'subtitles.json': 'e487435c9bff8f318445c72b49afb4c9ee8c622dad3cb6bab8812e8fbcb288d0', 'compare.jpg': '49d5ad34d3c81cbf15997db9583d4c680e3df0668baa9d80696a5fca50c6302f', 'continuity.json': '84e1cd6d87fd6da1fcf0ed69452463d051d4b15b72a63409e23f8a2d47c30914'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/093-viewer-check.json'
 assert sha(viewer)=='8031a73a5ce25353d37a9fed5cad6cb90eecb531fc601de3f2d026682b964035'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='ae4abec7e637d41db79438c725526b507c93c5cbb7c21faa1593b28dc5c445bd'
 assert doc['files']['clean.mp4']=='c6f475ca2fd9623b7a7df8e7e4b4aa9c308e020001995f49dbf010a7ee558a63'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('093-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5, 11, 14, 16, 18, 22, 23, 24, 35, 36, 38, 39, 41, 45, 47, 48, 49, 50, 51, 57, 58, 59, 60, 61, 62]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6576 and cut['frames']==7692
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[3]['score']==marks[5]['score']==1
  assert marks[7]['step']==marks[9]['step']==250
  assert marks[7]['history']==marks[17]['history']==40
  assert marks[9]['history']==marks[19]['history']==200
  assert marks[22]['x']==marks[24]['x']==-1 and marks[24]['alt']==1
  assert marks[29]['x']==-1 and marks[30]['x']==1 and marks[32]['score']==0
  assert marks[35]['step']<marks[38]['step']<marks[36]['step']
  assert marks[38]['step']==150 and marks[38]['score']==0
  assert marks[40]['score']==marks[42]['score']==marks[43]['score']==1
  assert marks[48]['press']==marks[51]['press']==180
  assert marks[48]['limit']==20 and marks[48]['score']==0
  assert marks[51]['limit']==40 and marks[51]['score']==1
  assert marks[57]['common']==180 and marks[59]['common']==210
  assert marks[61]['offset']==60 and marks[61]['provisional']==1 and marks[61]['confirmed']==0
  assert marks[62]['score']==1 and marks[64]['score']==0 and marks[64]['commit']
  assert marks[66]['score']==0 and marks[67]['score']==1
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==6576 and cut['colorSamples']==39456
  assert cut['projectedSamples']==6576==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='565cc208987d77c2f881b1f860583584f4927262de0137989bcb4f5f30bb2fdc'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'093/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==7692
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=7691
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
 assert len(shots)==67 and len(continuity['readings'])==67 and len(continuity['joins'])==66
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,68))
 shotFile=P/'trials/093-reference-shots.json'
 assert sha(shotFile)=='2f8f1af77280d8fd993eba6370b159f9aa69e99d7ec10d926433c4d037dee511'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/093-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B37']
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
 assert len(runs)==13 and {i for run in runs for i in run['cues']}==set(range(1,68))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/093-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='빛이 남으면 점수도 두 번 오를까?',
   actions='실제 오스에서 숫자가 남는 순간을 본 다음 다섯 건반에서 보이는 빛과 점수를 따로 바꿨다.',
   recheck='참고작 13구간을 질문과 설명 67줄, 오스 여섯 구간과 독립 Unity 실험 43개에 대응했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='두 위치에서 보이지 않는 가운데 박자를 언제 한 번 세야 할까?',
   actions='두 확인 시점을 잇고 경계에 있는 150밀리초를 앞 구간에서 세는 모습을 다시 보여 줬다.',
   recheck='시험과 본 촬영 305장이 일치했다. 두 영상 각각 6576프레임에서 39456개 지점의 투영과 색을 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='예상과 확정의 차이를 보여 주는 180, 210, 150을 살폈다.',
   actions='시계 차이와 박자 차이를 별도로 표시했다. 해설 33줄을 고치고 영어 23줄을 다듬었다. 66개 연결부와 인식 차이 25곳을 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-093'):run()
