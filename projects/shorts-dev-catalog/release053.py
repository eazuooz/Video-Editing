"""Publish episode 053 only into the local review packet after the viewer and media checks."""
from package053 import *

def run():
 report=check_master()
 pins={'validation.json': 'b77e3620524267c1147bc0ec00c324a2855ce3180e331081eea6c0c89c52ae24', 'mix-readback/audit.json': '34a0737f2e9ca06bb6d52e997018393d5f1477c1033f046fd543c374c6717b02', 'compare.json': '0e5613accb98e85b2f68d3bb6ed7aeea366ca88e58b7076643b6db13c90760f1', 'levels.json': '58fc96f7053e60728eb36bf14c936dfc73045347a26e0d3f4a2b61b1bca39017', 'subtitles.json': 'bf63fd5a2803cf9bda4ce3cfdfb8b584ca28298d9c9bff2475c95ff3a0f3ccb4', 'compare.jpg': 'dcdae00936ddedfde85f7718235f20794277379346763ea0c7533c2873962f6d', 'continuity.json': '9d4ec0de311aacb73fee3eb0fd5421ca2609b97b9dc41ae030e5f6b1c2d30e30'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/053-viewer-check.json'
 assert sha(viewer)=='e5f49875911ad5551f11f244effd47b37f9e8bfea1dfc8b115cb51d586f11bd2'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='3d69e054707f6eddae05e625a357dc0396b80bc4cff5687934e66768fb096136'
 assert doc['files']['clean.mp4']=='36fd8b498f386879ca4ff719f7b052fbb2a4b2b798df0f4dc578e752e7cf7ead'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('053-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2,4,5,6,8,9,12,15,16,17,20,21,23,27,28,29,30,33,35,40,41,43,44,45,47,48,50,52,53]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7142 and cut['frames']==9752
  marks=cut['landmarks']
  assert [marks[str(i)]['miss'] for i in (9,11,12,28)]==[8,3,0,6]
  assert [marks[str(i)]['left'] for i in (19,20,21,22,23,42,43,44)]==[4,3,2,1,4,16,12,9]
  assert marks['53']['chance']==4 and marks['51']['lines']==1
  assert cut['projectedSamples']==28568==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='791d163a42accffad7cad09e6a5430984b5e85fb4e86fcc9896170d4a49caf09'
 assert player['ended'] and player['decoded']==9752
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores={'comprehension': 24, 'visualEvidence': 18, 'direction': 14, 'continuity': 14, 'demonstration': 9, 'accuracy': 9, 'audioCaptions': 5}
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==55 and len(continuity['readings'])==55 and len(continuity['joins'])==54
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,56))
 shotFile=P/'trials/053-reference-shots.json'
 assert sha(shotFile)=='2e625bf90eef7f6c169b32447059fd1704470e38ff13252195f9d5a1c966e35c'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/053-reference-listening.json')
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
 assert len(runs)==18 and {i for run in runs for i in run['cues']}==set(range(1,56))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/053-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='매번 다시 섞는 추첨부터 넷째를 보장하거나 묶음의 순서만 바꾸는 방식, 실패 보정과 평균 비교까지 원본과 대조했다.',
   actions='발라트로에서는 손패와 더미를 확대했다. 직접 만든 별표로 네 가지 추첨을 구분하고 열여섯 구슬로 첫 당첨이 두 번째인 경우를 설명했다.',
   recheck='A50의 16구간과 55문장을 연결했다. 여섯 구간의 실황을 원래 속도로 2,610프레임 썼다. 실제 게임의 장수 변화와 별 실험의 확률을 구분했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='첫 시험에서는 꺼낸 표에 실패 구슬이 가까웠고 긴 기다림을 나타내는 막대가 작았다. 별을 받은 뒤에도 다음 보장으로 읽히는 문구가 있었다.',
   actions='구슬을 내리고 묶음을 띠로 나눴다. 두 막대는 같은 눈금에서 확대했다. 다시 시작하는 조건, 매번 같은 25%와 두 번째 막대의 뜻을 명시했다.',
   recheck='시험 표본 298장이 본촬영과 일치했다. 두 판본 각각 시연 7,142프레임의 28,568곳을 검사했다. 여덟 번 실패할 확률은 10.01%와 1.39%로 달라도 평균은 모두 네 번이다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='세 장 보충 전 답을 미리 읽던 지점과 자동 전사가 배열, 꽉만으로 적은 곳, 말끝 크기와 연결부를 점검했다.',
   actions='음성을 다섯 차례 부분 수정했다. 완성 믹스를 전부 듣고 전사 차이 29곳이 걸친 문장과 장면 전환을 17구간에서 다시 들었다.',
   recheck='질문 뒤 26장을 읽을 때 더미 숫자가 바뀐다. 별을 받으면, 꽝만으로 들린다. 각 9,752프레임과 한영 자막 55개씩, 복호 음성이 일치했다. 54개 접합의 최대 차이는 1.212 dB였다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-053'):run()
