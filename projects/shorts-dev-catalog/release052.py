"""Publish episode 052 only into the local review packet after the viewer and media checks."""
from package052 import *

def run():
 report=check_master()
 pins={'validation.json': 'fd31ce5a617605da755c03d81ad29f76450acd82def00dfff3f5d9f529e92ed2', 'mix-readback/audit.json': '29096247acd5c0e15ca082ae7272d50989c7f72f42c90eadf046bfeb51565f4f', 'compare.json': '6902aac6b02385a414d58ee813e41beabf8ce4f4a0263759ac8197049361687a', 'levels.json': 'd387f56e53cc582fec200a81cea26bc2e841c8f4ccfa818d9c15da0c5db6cd2c', 'subtitles.json': 'cff3bc716a7e29d4fa9f270afcd8e4f505bc98fbda5bcf7d3dc341002dd428d7', 'compare.jpg': 'f723cfb869597eeab70d518cb5328a957d3737611cd69a9c2a4f6edef75ce2c0', 'continuity.json': '25e21ea420c6e1f2730568fed5135972ea43188e2a33371641739d2d5ebec678'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/052-viewer-check.json'
 assert sha(viewer)=='46dafd431ab2b03fe2a3165b8b95c022344a1999513ef26b2b9413fc8a4ad820'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='7d2dc20570dfc7be555254398301ef6158d469d2b28832f73c2f5a6ae997456c'
 assert doc['files']['clean.mp4']=='57682b525331f4e6897c5c83f04b9aad89ee923aa1ac7ffd7497c8d87c416754'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('052-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[5,6,7,10,11,12,14,15,16,22,25,26,29,30,37,38,39,41]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==6512 and cut['frames']==8762
  marks=cut['landmarks']
  assert [(marks[str(i)]['left'],marks[str(i)]['right']) for i in [6,12,16]]==[(0,0),(0,20),(20,22)]
  assert [marks[str(i)]['progress'] for i in (26,31,34)]==[6,2,-3]
  assert [(marks[str(i)]['jumped'],marks[str(i)]['blocked'],marks[str(i)]['cleared']) for i in (39,40,42,45)]==[(1,2,1),(1,2,1),(2,0,2),(1,2,1)]
  assert cut['projectedSamples']==22777==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='0d0316d1bf654490b3a8b59b0a8e5fc60133a14f13a44759d0ed2725e39c2e33'
 assert player['ended'] and player['decoded']==8762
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
 assert len(shots)==47 and len(continuity['readings'])==47 and len(continuity['joins'])==46
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,48))
 shotFile=P/'trials/052-reference-intervals.json'
 assert sha(shotFile)=='2e9c70bf12b46884121015bbae82dced8f3d92997d3fcd7696e6100ba7481115'
 links=read(shotFile)
 paired=P/'trials/052-reference-shots.json'
 assert sha(paired)=='bd2a3caf3926f71e3b31730abab394f37a633a2d099f2d421b0f145dc279c20b'
 full=read(paired)
 assert full['intervals']==sha(shotFile)
 for j,(row,pair,cut) in enumerate(zip(full['sections'],report['referenceMap'],links['sections'],strict=True)):
  note=pair['note']+' → '+pair['extension']
  assert row==dict(cut,note=note) and note==plan['refmap']['A47'][j]
 assert links['reference']==sha(P/'trials/052-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 runs=[]
 for pair,row in zip(report['referenceMap'],links['sections'],strict=True):
  assert (pair['ref'],pair['note'],pair['source'])==(row['ref'],row['note'],row['source'])
  last=None
  for i,frames,entry in zip(pair['cues'],pair['cutFrames'],row['cuts'],strict=True):
   assert entry==dict(id=i,shot=cues[i-1]['shot'],frames=frames)
   if last is None or i!=last+1:
    runs.append(dict(source=pair['source'],sourceLabel=pair['source'],ref=pair['ref'],note=pair['note'],cues=[],cutFrames=[],shots=[]))
   runs[-1]['cues'].append(i)
   runs[-1]['cutFrames'].append(frames)
   runs[-1]['shots'].append(entry['shot'])
   last=i
 assert len(runs)==20 and {i for run in runs for i in run['cues']}==set(range(1,48))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/052-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='참고작의 난이도 보정과 역전, 재도전 거리를 비교했다. 하데스 실황의 숫자만으로는 설정을 확인할 수 없다.',
   actions='체력이 2까지 줄어든 화면을 확대한 뒤 보정 조건과 두 번 실수했을 때의 차이를 직접 그렸다. 달리기에서는 도움을 너무 오래 준 경우도 보여 준다.',
   recheck='A47의 16구간에 47문장을 연결했다. 여섯 곳의 게임 실황을 원래 속도로 2,250프레임 사용했다. 갓 모드는 직접 켜야 한다고 끝에 다시 짚는다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='시험 영상에서 두 선수의 옷이 어둡고 경과 시간과 눈금이 겹쳤다. 체력 두 칸의 차이가 작았다.',
   actions='선수 색을 구분하고 숫자를 분리했다. 마지막 두 칸에 표시를 넣어 비교하고 점프가 막히는 순간의 대기 막대를 보여 줬다.',
   recheck='시험 표본 238장이 본촬영과 일치했다. 두 판본 각각 시연 6,512프레임에 걸쳐 22,777곳을 대조했다. 3 m에서 한 번, 5 m에서 두 번 넘었다. 출발선만 바꾸자 다시 한 번에 그쳤다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='숫자와 단위 표기에 따른 전사 차이 외에 자꾸가 작고로 잡힌 곳이 있어 장면과 대조했다.',
   actions='원음 11문장을 다시 읽고 그중 세 문장은 한 차례 더 손봤다. 완성 믹스를 끝까지 듣고 전사 차이 18곳이 걸친 11구간과 추가로 네 연결 구간을 다시 들었다.',
   recheck='22번은 자꾸 걸리면으로 들린다. 두 판본 각각 8,762프레임과 한영 자막 47개씩, 복호 음성이 일치했다. 연결부 46곳 중 가장 큰 차이는 0.932 dB였다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-052'):run()
