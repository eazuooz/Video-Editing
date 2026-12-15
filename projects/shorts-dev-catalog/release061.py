"""Publish episode 061 only into the local review packet after the viewer and media checks."""
from package061 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '589914ac413dfde55c963db4743341617b5352758d8a2e81fff7d8d9fe7f0856', 'validation.json': 'e32a3b80e263771a95ad1f82c2cf315db325d0e707e68d137d8d9a82e072c04c', 'mix-readback/audit.json': '43cf760ff829fc7bc8412eb215d07edb287419a5a52de305c4ec9e7c9436a106', 'compare.json': 'b59801998dd455625aeeaa7906c46c0e9fd187c7b11317ae4402b3bacf8e6e33', 'levels.json': 'bec26aa7bd6a7166f4d03cc6838d0b00ea788826490ebadb5f6c6a4b7845b70a', 'subtitles.json': 'e57a997b1166f06903542b3bc40d38c469fa432bb1707db8efa7ca9ddde6bf99', 'compare.jpg': '68b9e1e7d3ce32ed48725eb41ab96050ef1bebbeab703605d522fd466ffb6ffc', 'continuity.json': 'f816ed87e19f397ac4d47a586491e08ccdd77a98ad6b7cb6f2c18e30b605e781'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/061-viewer-check.json'
 assert sha(viewer)=='cd94e558e7963a5a9f72cdfd1b1b2cb865f729f1de99e4d8f4512f55f8124125'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='18837fc6ff035aed28bed9061759ae2167ff0388370d19af1be337d48b12b043'
 assert doc['files']['clean.mp4']=='4b1ba73662649f3b2dee8791715bed7d052f802ac04f49f839c3db3d930efa69'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('061-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[3,5,11,13,26,50,53,57]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6944 and cut['frames']==9116
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert [len(marks[i]['trail']) for i in (35,43,45)]==[6,5,4]
  assert marks[35]['halls']==marks[45]['halls']==marks[50]['halls'][:5]
  assert marks[50]['trail']==[0,1,4,7,8] and marks[57]['hallCount']==8
  assert marks[53]['halls']==marks[59]['halls']!=marks[65]['halls']
  assert len(marks[65]['seen'])==9 and len(marks[65]['halls'])==8
  assert cut['avatarFrames']==4384 and cut['passageSamples']==7888
  assert cut['projectedSamples']==6944==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='756f268a14c19e1abb00c5f9862256028f9f7ef323580bb26e21bfc9fd7aca06'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'061/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==9116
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
 assert len(shots)==67 and len(continuity['readings'])==67 and len(continuity['joins'])==66
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,68))
 shotFile=P/'trials/061-reference-shots.json'
 assert sha(shotFile)=='7721aa8981c735e5ffd9e4c46f29ee1e69bdd8f3909a15a1e4133b6dd46dc1a4'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/061-reference-listening.json')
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
 assert len(runs)==22 and {i for run in runs for i in run['cues']}==set(range(1,68))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/061-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작 A62의 방과 통로, 방 안의 미로를 나눠 설명했다. 섀터드 픽셀 던전에서 보이는 이동과 직접 만든 실험을 구별했다.',
   actions='첫 방에 이르는 복도를 기억하게 하고 가운데 방을 확대했다. 여섯 번째에서 막힌 뒤 네 번째로 돌아가 새 갈래를 연다.',
   recheck='참고작 21구간과 대사 67개를 22개의 연속 구간으로 대조했다. 실제 게임 여섯 장면의 2,172프레임과 확대 위치를 확인했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='방을 확대할 때 바깥 연결이 사라지면 층과 방을 혼동하기 쉽다. 선을 지운 뒤에는 바닥만으로 열린 길을 알아볼 수 있어야 한다.',
   actions='방 테두리 밖 연결을 남겼다. 지우는 것은 번호와 이동선뿐이다. 남은 바닥에서 통로를 하나씩 강조했다.',
   recheck='시험 촬영 569장 중 63장을 고쳤고 본촬영과 대조했다. 판본별로 인물 4,384프레임과 통로 표본 7,888개를 검사했다. 6에서 4로 돌아가는 동안 통로는 다섯 개다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='막다른 길과 그쪽 벽만을 다시 들었다. 칸에의 모음은 비슷하게 들려 화면과 자막을 같이 확인했다.',
   actions='처음 열 줄을 고친 뒤 세 줄을 더 손봤다. 완성본 전체를 나눠 듣고 전사 차이 여덟 곳과 끝 질문을 재청취했다. 영어 자막 13곳을 다듬었다.',
   recheck='아홉 곳에서 여덟 통로를 확인했다. 이음 66곳의 최대 차이는 1.855 dB다. 두 판본 각각 9,116프레임과 한영 자막 67개씩을 대조했다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-061'):run()
