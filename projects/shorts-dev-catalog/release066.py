"""Publish episode 066 only into the local review packet after the viewer and media checks."""
from package066 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '20868f03366a068e9393f2c0fd8edc970d32d20c887dffc28c38520e1bed1f27', 'validation.json': '05d0cce76c53d1ea7878ce7eeb3aa2b44f929a3ff5b48a06152767e2bb65c023', 'mix-readback/audit.json': 'b42e60c69b1f37bc06b7d966644e5015c6529a8a0b403c50f012191bbddb2e6a', 'compare.json': '48c95d705950fe149687a0ca9f17d929e49269dd26408ecab4c488201ad88302', 'levels.json': 'facddf44067eb16d39d41a2443fd331aa0e8a47b6443dcbed6fb9eb9bb84e34d', 'subtitles.json': 'c8ed681c6aea6f5e9af51519be429ab941dbeff00e691879b8a379a98d12bfb8', 'compare.jpg': '66c7bc4711071d9ee934aeedd7f872bef12aa94fcfeae12a0e0f1b9bdb0ba09b', 'continuity.json': '031050499537bdbc943f82830a7ebc17d536b5ea447cb2d254bf32a47e574292'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/066-viewer-check.json'
 assert sha(viewer)=='f1e27c49e67b778f57b8ef28e05a831fc761e41444100a67cf0a14356579ce3c'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='f5368c0899d0d179dcb88cffa50727bdd7f2744c36264716d8882a06d6ced03a'
 assert doc['files']['clean.mp4']=='e6d295db97bc2e0aeb334d52cf38ba767c2bbae7d907fdb521be637230aa42a6'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('066-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[6, 19, 23, 38, 41, 46]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6744 and cut['frames']==8364
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[4]['parts']['wall'][:2]==marks[27]['parts']['wall'][:2]
  assert marks[36]['hand']==marks[38]['hand'] and marks[36]['fov']==55 and marks[38]['fov']==90
  assert 'other' in marks[48]['parts'] and marks[52]['overlap'] and not marks[53]['overlap']
  assert marks[67]['body']==marks[67]['hand']
  assert cut['motionFrames']==6744 and cut['colorSamples']==13091
  assert cut['projectedSamples']==6744==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='521d14530d4e502cf65d37952f806f38de5e32e713cc2e97ae4cd91248d9007f'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'066/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8364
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
 assert len(shots)==67 and len(continuity['readings'])==67 and len(continuity['joins'])==66
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,68))
 shotFile=P/'trials/066-reference-shots.json'
 assert sha(shotFile)=='71ce96f7c75f9e26b08118fd0530a2fddc19ffa9319704b873e7408993cc8ffb'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/066-reference-listening.json')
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
 assert len(runs)==11 and {i for run in runs for i in run['cues']}==set(range(1,68))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/066-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='B04의 첫 의문은 화면의 손과 그림자가 서로 어긋나는 이유다. 실제 게임의 옥상에서 그림자를 찾기 어려웠다.',
   actions='옥상에 원을 두고 손과 그림자를 같은 시각에 확대했다. 빵집에서 한쪽 팔만 올린 뒤 손님이 보는 몸과 내가 보는 팔을 구분했다.',
   recheck='참고작 11구간을 67문장에 대응했다. 실제 게임 여섯 구간은 원속도 그대로 27초다. 실험 수치와 내부 구현 설명은 자체 시연에 한정했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='손에 든 빵이 커지는 원인을 구별하기 어렵고 그림자가 둘이거나 팔이 겹치면 어느 쪽이 움직이는지 모호하다.',
   actions='손을 당길 때와 손의 시야각만 넓힐 때를 나눴다. 그림자 두 개와 손 두 개를 따로 재현하고, 마지막에는 하나의 신호로 두 동작을 맞췄다.',
   recheck='시험과 본촬영 399장이 일치했다. 두 버전에서 각각 시연 6,744프레임과 색 표본 13,091개를 대조했다. 55도에서 90도로 바뀌면서 빵의 가로 폭은 화면의 28.90%에서 15.04%로 줄었다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 표시가 고양이와 닿고 영어 자막 세 곳은 문장이 끊겼다. 27번 말끝과 숫자, 팔을 뜻하는 단어를 확인했다.',
   actions='도입부 원을 104프레임에서 끝내고 영어 10·50·52번을 같은 시각에 고쳤다. 원음 17줄 교체 후 최종 139.4초를 14구간에 나눠 듣고 9구간을 더 들었다.',
   recheck='음량 차이는 연결부 66곳에서 최대 1.181 dB였다. 두 영상의 음성 일치, 한영 자막 각 67개와 게임 표지, 설명 끝 음악 출처를 확인했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-066'):run()
