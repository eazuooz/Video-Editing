"""Publish episode 078 only into the local review packet after the viewer and media checks."""
from package078 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '2499ec1b9018c3f649b9773f385cd3110ac4e0c3240c41cb8d2b63d83f19a51b', 'validation.json': '66271bba88faf6e4271bdb2e1b3701ba6d1fd861ba95efdf8f4220959941047c', 'mix-readback/audit.json': 'e459ad22dcce027970d3e79c1caaaef3b7796c2c690a4babedce9221b608d467', 'compare.json': '129aed0528b4c9eef8d0c7b22b73335aff8c33db36133c843b65e8e5ebc2c924', 'levels.json': '0291538dc7f7dbad0c7234b79078b8f62f4b11c606fd52a00724aebdae862a61', 'subtitles.json': '5ad7e600ed74fd2e2397f7be0780dcbc846ed3937f313dcf6a2e9b8ad5d2c5b4', 'compare.jpg': 'c264bcf6b7d7edb6190ef35befc515203120babe05248271a3b75dcd2114419a', 'continuity.json': '2de999c973f22c4ab35f47c11e6aab65878fe855f9fa7084d639bc312f6a1b6b'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/078-viewer-check.json'
 assert sha(viewer)=='ef6c0cfa0e4a189ceb50a032e35abdf7d7b37983495355ff41b49cb985d0d4fb'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='4198c71844a5933ac2b0ae2be8313b82af5d38257a36fa651111a8fcde8d9562'
 assert doc['files']['clean.mp4']=='abfd14a0dcd59d23f4ac6df68566a1f4a88c9f72bad3b0025bf6d86b7a75c369'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('078-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[1, 19, 39, 53]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6574 and cut['frames']==8303
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  def data(i):return marks[i]['stats']
  assert data(5)==data(7)==data(55)
  assert data(55)[2:4]==[3.,0] and data(55)[-1]==3
  assert data(60)[0]==2.05 and 3<data(60)[2]<3.25 and data(60)[3]==0
  assert data(65)[2:4]==[6.,1] and data(65)[6]==0
  assert data(68)==data(70) and data(74)[6]==1
  assert data(74)==data(84)
  assert engine['depth']['heights']==list(range(160,311)) and engine['depth']['targetChecks']==302
  assert cut['motionFrames']==6574 and cut['colorSamples']==19076
  assert cut['projectedSamples']==6574==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='5d0e7f5d00ab69ff7ce26d2158115afc40e396b4ac1d65d08c86d96eb9b31cb1'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'078/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8303
 assert [k for k,_ in player['events']]==['playing','pause','ended']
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
 assert len(shots)==84 and len(continuity['readings'])==84 and len(continuity['joins'])==83
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,85))
 shotFile=P/'trials/078-reference-shots.json'
 assert sha(shotFile)=='b4fbd46d5aa67c8c05ec2ff19f22df5ef8d3e3255d6210573601c976936e885b'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/078-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B20']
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
 assert len(runs)==13 and {i for run in runs for i in run['cues']}==set(range(1,85))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/078-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='위에서는 복도를 내려다보는데, 왜 캐릭터가 문을 열고 들어가야 복도가 보일까?',
   actions='프로젝트 좀보이드의 여섯 구간에 같은 시각의 확대를 붙였다. 관찰한 가림 현상을 쥐, 상자, 치즈로 풀어 보고 같은 높이에 전등을 놓았다.',
   recheck='참고작의 13구간을 84개 대사와 연결했다. 눈높이를 바꾸는 실험을 먼저 보여 주고 빛으로 이어 갔다. 실제 게임의 내부 구현은 단정하지 않았다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='상자 앞 모서리를 넘으면 노란 점이 보일까? 노란 점이 보일 때 바로 밑의 파란 점도 보일까?',
   actions='앞 모서리 너머에서 선이 윗면에 닿는 모습을 확대했다. 전등을 올리면 치즈와 바닥의 점에 서로 다른 순간 빛이 닿는다.',
   recheck='시험 촬영 765장이 본촬영과 일치했다. 각 출력의 시연 6,574프레임에서 19,076개 지점을 대조했다. 151개 높이에서 두 표적의 가림 판정을 확인했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='시점과 대사가 일치하고 작은 화면에서 점과 숫자가 구별되는지, 두 번 손본 대사가 자연스럽게 이어지는지 확인했다.',
   actions='24개 발화를 바꾸고 그중 2개를 다시 녹음했다. 영어 자막 37줄은 같은 시각을 유지하며 가독성을 다듬었다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-078'):run()
