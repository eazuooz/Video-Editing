"""Publish episode 098 only into the local review packet after the viewer and media checks."""
from package098 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '53922575d24f62150462acab6be4d142862e2812fc8db5a9249f2a6e0aee3317', 'validation.json': 'e01b5a2c24d149793125da26d4cc5344d5d18274bfe0049ea53f30f87d080cad', 'mix-readback/audit.json': '16d89a07009acc56d1909088c7814eb759f4fcd866ad2ec64b23d21afa00dc38', 'compare.json': 'b3a68f49fefadf23c2707d1c50d242451ae59d8911a688f6c67e05c51e79fd36', 'levels.json': 'ad9d4cd834b8c9a5882b38bc8307b29281bb8bfa124eb4f9c11b26b99b2b9ade', 'subtitles.json': 'e1d9222646a5e7ee43be2faf6be6fb8d6d0337e090c2b8573aae210bbf5d9d77', 'compare.jpg': '250dd95a518469a9ead1beefc2c1c108e58f4ee62a2429b9e98ec75fc99ff695', 'continuity.json': '1e81d86124f8d0c1578aa9d6a73f013051b0f66235625e37f66596bb7e4bec61', 'stereo.json': '6e9e06e6e8f81df4ac7c1e388fc4789a96bcf3b8535af021a6abf5e4db75d46b'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/098-viewer-check.json'
 assert sha(viewer)=='e78633cc2af8287c24f8a4bded4ef5e27084cd45031e08bfadc983e09f6a9be0'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='a25c0d1740998bff52622bebe996aaf84de4deb8048e88401830563f7cbec898'
 assert doc['files']['clean.mp4']=='649a7e458abe114ed5e813abaecf9961c5e430d536cf72b04590dfdcb080741e'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('098-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[7,28,33,35,37,43,44,52]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7114 and cut['frames']==8266
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  check_passages(lambda i:marks[i])
  assert len(marks)==63 and all(z['markers']==6 for z in marks.values())
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==7114 and cut['colorSamples']==42684
  assert cut['projectedSamples']==7114==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='437668d7b4c673cdaeca2eb70091e03cd3a76dac1a119eba9a0ee464a042175c'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'098/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8266
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8265
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 23, 'visualEvidence': 19, 'direction': 14, 'continuity': 14, 'demonstration': 10, 'accuracy': 9, 'audioCaptions': 4}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==69 and len(continuity['readings'])==69 and len(continuity['joins'])==68
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,70))
 shotFile=P/'trials/098-reference-shots.json'
 assert sha(shotFile)=='14ba91f827b97ef452ff6434c065c0ffdf79e4bbc061c9d77070b3813e2a548e'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/098-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B43']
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
 assert len(runs)==19 and {i for run in runs for i in run['cues']}==set(range(1,70))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/098-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations=v['viewerQuestion'],
   actions='실제 집의 벽과 문을 보고, 직접 만든 방에서 건반을 고정한 채 소리 크기만 바꾸거나 고음도 줄여 차이를 들려줬다.',
   recheck='참고 영상 19구간과 69줄을 대응했다. 심즈 4의 실황 여섯 구간은 공간의 예로만 쓰고 소리 실험은 자체 Unity 장면 41개로 설명했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='방향을 고정하고 소리만 줄이면 문이 어디에 있는지 알 수 있을까?',
   actions='낮은 음과 높은 음의 회절 그림을 비교하고, 문에서 꺾이는 길로 거리와 방향을 정했다. 사람이 문을 지나면 피아노가 왼쪽으로 들린다.',
   recheck='자막본과 클린본에서 각각 7114프레임과 표시 위치 42684곳을 대조했다. AAC에 남은 건반 19개를 발음이 끝난 자리에서 찾아 좌우 채널과 높낮이를 검사했다.',
   stereo=pins['stereo.json'],
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='입구에 도착해야만 길이 곧아질까? 마지막 두 소리는 다시 들어도 구별될까?',
   actions='문을 통과하기 전이라도 시야가 열리면 직선으로 바꿨다. 해설 19줄과 영어 4줄을 고친 뒤 믹스의 인식 차이 여덟 곳과 65번 끝소리를 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-098'):run()
