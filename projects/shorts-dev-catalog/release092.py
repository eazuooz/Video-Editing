"""Publish episode 092 only into the local review packet after the viewer and media checks."""
from package092 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '88304db995f550bac16525e32639cf0fc19e917046120979d2a7dba48f84c5c7', 'validation.json': '41bde510439ecaaaacae9d936b06a2b5f27c0d3029343cd774302b6c795ea575', 'mix-readback/audit.json': 'cbfb04d5327ff37504e87552fe50bf52c3214e83d2d23671b1d20bb303595404', 'compare.json': 'a425e4a33138be2cf9becaa3c5eda93c9ff90a9102ffeba42cd07d833b8dc1ad', 'levels.json': '59a618793f03ecafbd44c9d7d034dd20018ada98a9ce72817304701eb76f9005', 'subtitles.json': '00bc3c7fd4dd89490766ee166337a30ef685323cbba3d55436abc7ff1b97e33d', 'compare.jpg': 'd004a8ed0dedd3b8d94dda8ec61ec8099b461142a8e885b28bb00c5d876c9e19', 'continuity.json': 'e3ad694a76efe49f9287ec7401627e3e9c828783aea2df2b3cce995bd5cf77e2'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/092-viewer-check.json'
 assert sha(viewer)=='8bea8aa88dc4bdf7c08340e24373ab5bd5fd954c4a32b12a74bbd5665e8ff3cc'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='f2ae2a940112ab19088748108b42a26e3c5356de39e0b7863a91279805b86f91'
 assert doc['files']['clean.mp4']=='0a486c3ae58170358db17d8fbbfef0e4a60af608dddbc274976b1d87620529b0'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('092-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[2, 28, 36, 38, 40, 43, 47, 57, 62, 66, 67, 68, 69]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7307 and cut['frames']==8201
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[4]['kind']=='upright'
  assert marks[5]['cell']['cross']>220
  assert all(marks[i]['cell']==dict(upright=228,cross=0) for i in (6,7,8))
  assert marks[23]['sample'][1]>marks[24]['sample'][1] and marks[23]['sample'][4]<marks[24]['sample'][4]
  assert marks[25]['sample'][3]==0 and marks[26]['sample'][3]>0
  assert marks[28]['arrows']>marks[27]['arrows']>marks[26]['arrows']>0
  assert marks[32]['sample'][2]>marks[30]['sample'][2]>.05
  assert marks[41]['cell']['cross']==0 and marks[41]['arrows']>0
  assert marks[45]['cell']['cross']>marks[43]['cell']['cross']>0
  assert all(marks[i]['kind']=='pot' and marks[i]['arrows'] for i in (48,49,50))
  assert all(marks[i]['kind']=='steak' and marks[i]['arrows'] for i in (52,53))
  assert all(marks[i]['points']==72 for i in (58,59,60,61))
  assert marks[63]['lamp'][0]>marks[64]['lamp'][0]>0>marks[62]['lamp'][0]
  assert marks[74]['light']>marks[73]['light']<marks[72]['light']
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  review=read(qa/'flags.json')
  assert sha(qa/'flags.json')==v['evidence']['flagReview']=='40694e6b96aee14db8d59dae00e5f7c26a45b8b9c4027e2579efc198dd849d9c'
  assert review['impl']==sha(P/'patches092.py')
  rev=review['cuts'][variant]
  assert rev['metrics']==sha(qa/(variant+'-audit.json')) and rev['video']==cut['file']
  assert rev['sha256']==sha(qa/(variant+'-flags.png'))
  assert rev['samples']==[r[1]for r in cut['rawFlags']]==[1610,1611,1612]
  assert all(r[3:5]==[451,345] and r[-2:]==[0,0] and r[-3]>.99 for r in rev['readings'])
  assert cut['motionFrames']==7307 and cut['colorSamples']==43842
  assert cut['projectedSamples']==7307==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='47f05f5eb28ef78ebb57f06e26f6a14e30ca84b151438735666ea1da011d3c61'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'092/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8201
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8200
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
 assert len(shots)==74 and len(continuity['readings'])==74 and len(continuity['joins'])==73
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,75))
 shotFile=P/'trials/092-reference-shots.json'
 assert sha(shotFile)=='4711f1df48925ecd5e8da9e0e3dfa3a5942481d3164d70e8cf961e07a1412036'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/092-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B36']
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
 assert len(runs)==17 and {i for run in runs for i in run['cues']}==set(range(1,75))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/092-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='공이 지나간 자리에서만 잠깐 불이 끊기는 이유를 묻는다.',
   actions='발헤임의 불과 연기를 본 다음 같은 공을 불 그림과 열을 옮기는 칸에 각각 통과시켰다.',
   recheck='참고작 17구간에 해설 74줄, 실황 여섯 구간과 시연 52개를 맞춰 봤다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='공이 가린 열과 냄비 아래로 흐르는 불이 보일까?',
   actions='막대와 단면을 함께 보여 주고 기울인 고기로 바꿔 양끝의 높이도 비교했다.',
   recheck='시험과 본 촬영이 340장 일치했다. 두 영상 각각 7,307프레임에서 43,842개 지점을 대조했다. 색 변화가 큰 세 장도 격자선의 위치가 같다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='조명이 불을 따라가지 않을 때의 어색함과 바꾼 뒤의 차이를 확인했다.',
   actions='불을 가린 비교 장면을 넣어 돌에 비치는 빛을 분리했다. 원음 21줄을 다시 녹음하고 73개 연결부와 인식 차이 13곳을 확인했다. 69번 자막에서 수치와 단위를 묶고 영어 35줄을 다듬었다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-092'):run()
