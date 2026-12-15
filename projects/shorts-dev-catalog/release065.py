"""Publish episode 065 only into the local review packet after the viewer and media checks."""
from package065 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '471e30188eecc4fec7929cb86643c73dcdf6492e71d58cda6771de2258f2de32', 'validation.json': 'dbe0af7f8a25427bf042cef04132b1b63b37c61ad72dbc5a89b605edd90df557', 'mix-readback/audit.json': '9d8cf0d28e488bf94324ddc8e9c38a6a01d00fd50c57498cc46e067ebda538f4', 'compare.json': '03efc2de1cb0b6ac89c3b408f6dbb3b159a8708fee44698a19aaa32b902b1cc1', 'levels.json': '6a602882a0fcdf7ddf38a22180896332fefdabbd0defcfce1950133cce8dbaa8', 'subtitles.json': '8c526cc66d2150cac617b622e1f39d07a9b30860c8dbd0788cdbc2140c65075f', 'compare.jpg': '1ac251c444c2606528bd6839cc80135cae1cbbdfa13e60ce47d876d00d80b5c4', 'continuity.json': 'c43ad6c2fd4efa3465fb26f836d5b5e90edb75496868f8991778b9395e800e90'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/065-viewer-check.json'
 assert sha(viewer)=='41a53d35da164729f6b4993ae4e4a04438f7e6aa32449d89d82421177b2f6bf5'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='493c9763f39c485d054ae11bb35ed71cf7073822031ca55112497a5f02a2a3f7'
 assert doc['files']['clean.mp4']=='90eea1f0d8b1b8468480d2be1ca33f91a91660aea10b0dafd1c20b16701d7ded'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('065-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[6,9,11,17,20,21,22,23,31,43,45,46,54]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7389 and cut['frames']==9159
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[4]['parts'][1]['gapMm']==80 and marks[27]['parts'][0]['gapMm']==72
  assert marks[53]['parts'][0]['gapMm']>80 and abs(marks[54]['parts'][0]['gapMm'])<.02
  assert marks[61]['miss']>.08 and marks[62]['body']==.11
  assert marks[69]['landed']
  assert cut['motionFrames']==7389 and cut['colorSamples']==9438
  assert cut['projectedSamples']==7389==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='422e70d384421f07d525a1b4ee8c82d73500a6b93e3fd56ab9ca49b58159cb06'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'065/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==9159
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
 assert len(shots)==69 and len(continuity['readings'])==69 and len(continuity['joins'])==68
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,70))
 shotFile=P/'trials/065-reference-shots.json'
 assert sha(shotFile)=='a4b1709a6d1cb474b9da020ec5bf97e83cf6c10f8fd74ad3631ce0ecba36d65d'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/065-reference-listening.json')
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,70))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/065-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작 B03의 첫 질문을 GTA 산 안드레아스 사다리 모드에서 손을 놓는 순간과 연결했다. 한 손이 두 칸을 오르는 동안 얼마나 차이가 날까?',
   actions='칸 간격과 인물 크기를 따로 바꾸고 재질만 바꿀 때와 비교했다. 실황에 없는 수치와 구현 방식은 자체 실험에서만 설명했다.',
   recheck='참고작 15구간을 69줄과 대조했다. 실황 여섯 구간의 1,770프레임과 부분 확대는 같은 순간이다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='잡는 순간에 손을 옮기면 왜 움직임이 튈까? 목표가 너무 멀면 어떤 자세로 잡을 수 있을까?',
   actions='두 원의 교차점을 보여 주고 마지막 한 장만 옮길 때와 미리 보정할 때를 비교했다. 팔을 늘리지 않고 몸을 올려 닿는 경우와 기둥을 잡고 미끄러지는 동작을 따로 보였다.',
   recheck='시험과 본촬영 418장 일치. 두 버전에서 각각 시연 7,389프레임과 좌우 표식 9,438개를 대조했다. 마지막 한 장의 이동량은 약 80.50mm와 0.73mm였다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='게임 이름과 모드 설명을 나누고 41번의 위팔과 아래팔 길이를 분명히 했다. 28번 끝부분이 작게 들려 주변 대사와 함께 다시 들었다.',
   actions='두 차례에 걸쳐 14줄과 3줄을 수정했다. 음악을 섞은 뒤 152.65초를 16구간으로 나눠 듣고 10구간을 더 들었다. 인식이 달랐던 13줄과 28번 어색해져요의 말끝을 확인했다.',
   recheck='문장 사이 68곳의 발화 음량 차이는 최대 1.854 dB였다. 두 영상의 음성이 일치하고, 한영 자막 각 69개와 게임 표지, 설명 끝 음악 출처를 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-065'):run()
