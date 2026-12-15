"""Publish episode 076 only into the local review packet after the viewer and media checks."""
from package076 import *

def run():
 report=check_master()
 pins={'en-recheck.json': 'a54f1b0a322c67aa488be1a9d33b755485e0b0c84496f5f1251a6ea5ce2d37e9', 'validation.json': '5b69d6589349d3e0b43c0df25db33e80e1d4011d1bede8bc4c5054e871b2febe', 'mix-readback/audit.json': 'd2d25392f5e1e51de6126dd35fd6c9641cba6d556b0ea4a7634d1307ad96495e', 'compare.json': '6250b376ebccf8a1cb5d09524962460d31ff95ca24382d5aab7fbc9af5f7ee0e', 'levels.json': 'ffefd8c8fb28f9b893b60b75496c9f257ca658ebdf93386c42b3a744b4f63ffd', 'subtitles.json': 'e64beccf109917829ed5b8fe8c7b6c32cd415d8ce7e4c3212c35dc12d9ecf99e', 'compare.jpg': '4e509171645e369bd401d7d8e3cc85a87c88dfeec325228576a2ecb1c3a2f00d', 'continuity.json': 'd5cfa7be433a2fdeead5019c8af6b9bfaa951787ad35e935efce30a8d0c9083f'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/076-viewer-check.json'
 assert sha(viewer)=='253fc54faa13a76d9bc96558190f4e7f78756462b09b6c112f918f77ae80c0a1'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='d38acb154eb52f89cd67419c273583c17e3019b9939db9ae301a412a0b81b135'
 assert doc['files']['clean.mp4']=='cc3847e8aaab0ccfda2a3b7f2d45c8769ad3ea2f0535675102e3ce1be4533ac9'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('076-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 7, 9, 10, 14, 15, 16, 17, 36, 37, 38, 39, 42, 43, 46, 54, 64, 68, 71, 72, 73, 80]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8384 and cut['frames']==10170
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert marks[10]['stats'][-1]==306
  assert marks[15]['stats']==[5000,200,5,5] and marks[23]['stats']==[3,2,2]
  assert marks[39]['stats']==[16,73] and marks[40]['stats']==[72,72]
  assert (marks[43]['stats'][0],marks[46]['stats'][0])==(8,12)
  assert marks[49]['stats']==marks[51]['stats']==[.44]
  assert marks[55]['stats'][0]==3 and marks[66]['stats'][-2]<0<marks[66]['stats'][-1]
  assert [r[:3] for r in cut['pathDrawing']]==[[7850,0,0],[7851,0,0],[7852,1,60],[7853,1,60]]
  assert marks[72]['stats'][0]==3 and marks[75]['stats'][1]==18
  assert marks[79]['stats']==[10,4,6] and marks[82]['stats']==[0,0,4,6]
  assert marks[85]['stats']==[1,0,4,6] and marks[87]['stats']==marks[92]['stats']==[1,6,3.,8.]
  assert cut['motionFrames']==8384 and cut['colorSamples']==54684
  assert cut['projectedSamples']==8384==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='859245ee41f1010ee779a7abd8765370805ec4a3291ae46f0314ea0548c54f57'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'076/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==10170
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
 assert len(shots)==92 and len(continuity['readings'])==92 and len(continuity['joins'])==91
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,93))
 shotFile=P/'trials/076-reference-shots.json'
 assert sha(shotFile)=='24ae016ebf6833c645b898b15347218d500b72c51ad60db85d8f1fbcea0e9599'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/076-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B17']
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
 assert len(runs)==18 and {i for run in runs for i in run['cues']}==set(range(1,93))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/076-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='휴머니티의 긴 줄은 어떻게 방향을 바꿀까? 연못에서 노란 오리는 왜 다 와서 빙빙 돌까?',
   actions='실황 여섯 장면에서 무리의 앞뒤와 표식을 함께 보였다. 유니티에서는 한 마리의 경로와 여러 마리가 공유하는 방향, 곁의 오리를 피하는 규칙을 차례로 분리했다.',
   recheck='참고작 18구간을 92개 대사와 대조했다. 실황은 60fps 원본 1,786장을 한 번씩 썼다. 좀비 수와 소요 시간은 참고작 예시로 표시했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='길만 알려 주면 서로 겹치지 않고 빈자리까지 갈 수 있을까?',
   actions='직선 여덟 칸과 우회 열두 칸을 비교했다. 화살표가 같은 두 마리는 계속 겹친다. 이웃을 피한 뒤에도 자리가 없으면 기다린다. 왼쪽 한 자리를 비워 결과를 바꿨다.',
   recheck='시험 686장이 본촬영과 일치했다. 양쪽 출력에서 시연 8,384프레임의 54,684개 지점을 각각 대조했다. 마지막에는 왼쪽 한 칸과 앞으로 두 칸을 지나 도착한다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='한 장의 시간과 초당 장수, 같은 거리에서 달라지는 행동을 구분할 수 있는지 확인했다.',
   actions='첫 교정에서 15개, 다음 교정에서 2개 발화를 바꿨다. 영어 자막 18줄은 시각을 유지하며 줄였다. 곡선을 그리기 시작하는 네 프레임은 도형이 없는 배경부터 첫 점까지 픽셀 위치를 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-076'):run()
