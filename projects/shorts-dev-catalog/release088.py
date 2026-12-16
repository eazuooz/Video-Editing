"""Publish episode 088 only into the local review packet after the viewer and media checks."""
from package088 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '0f8d997fb8f7f31b4fd82c6532474943fe0abf219ab137b219239e4d50dde293', 'validation.json': 'cdbe63e3656a0bdb217332a183cc9fd102b21ca7ba0fe4d13d5854886107eb6f', 'mix-readback/audit.json': '7431bd35e0cefbe8ed152b2ce0d779eb014ec076b75551f501014cb3a734e612', 'compare.json': '0420ed02dd33fcb10f1e55ce5f70e8293c268f39632c2d900bb4896ef4973b5c', 'levels.json': '11b03fcc53f730c6a047371ec3ac0d3343731b4a9b8190d0e2e4e50891e514e6', 'subtitles.json': '4fc55039319bba5cae69e2c7e3f81edfcfcb3496b3f789a66e7d8bf9d938645f', 'compare.jpg': '4237a2415ebb91bbac14f8b4b8bae7481d5f7385411719bc2ca963ac402b19e2', 'continuity.json': '52441c8324e07c8aaf261b4b2327420dbaa32601d1f0ff8bb698901562466487'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/088-viewer-check.json'
 assert sha(viewer)=='00254b9566b6c557c8a5b6d3984356b21378ced0d03f90e106382a92a13a93b8'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='73cc762664e20586da3cb0481f8d47c5ce653d410f8bc5deea7e826872605439'
 assert doc['files']['clean.mp4']=='faa55f5aa74e4738a0d382cebf27132420313af9ffef49c96e53d5832408e27e'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('088-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[9, 23, 51, 72]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==7231 and cut['frames']==8215
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  assert .108<marks[9]['reachError']<.110
  assert marks[12]['clearance']<0<marks[14]['clearance']
  assert marks[14]['reachError']<.001<marks[16]['reachError']<marks[20]['reachError']
  assert marks[30]['reachError']<.001 and marks[35]['swing']>1.5
  assert marks[37]['stick']==marks[39]['stick']==-1 and marks[37]['applied']==marks[39]['applied']==0
  assert marks[41]['applied']==-1
  assert marks[51]['reachError']<.001 and marks[53]['reachError']<.001<marks[54]['reachError']
  assert marks[60]['clearance']<0<marks[62]['clearance'] and marks[62]['swing']<0<marks[60]['swing']
  assert marks[63]['other']>0>marks[64]['other']
  assert marks[68]['swing']>1.65 and marks[70]['contact']>0
  assert marks[74]['swing']>marks[73]['swing'] and marks[74]['contact']==marks[73]['contact']==0
  assert marks[77]['swing']>marks[77]['paired']+.28
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==7231 and cut['colorSamples']==43386
  assert cut['projectedSamples']==7231==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='44d4fa534dbb7170ee1aa4cbc06378651ba7ca9371e3fb8fcf38c8d08b16c338'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'088/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==8215
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=8214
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
 assert len(shots)==82 and len(continuity['readings'])==82 and len(continuity['joins'])==81
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,83))
 shotFile=P/'trials/088-reference-shots.json'
 assert sha(shotFile)=='2a153801886e0b5a66b7d3e0dd44754f1a4d87ae05c2be92d519eed80e69d1a4'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/088-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B31']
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,83))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/088-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='달려가며 문을 여는 동작이 왜 어려울까?',
   actions='문을 통과하는 실황에 이어 손끝과 손잡이가 벌어지는 이유를 거리가 너무 멀고 가까운 두 경우로 나눴다.',
   recheck='참고작 15구간과 해설 82줄을 대조했다. 실황 여섯 구간과 Unity 실험 44개로 손과 발, 몸통의 문제를 분리했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['pickup'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='미리 정한 걸음으로 문을 열 때 왜 바로 뒤로 돌아갈 수 없을까?',
   actions='뒤로 가는 입력과 실제로 이동하는 순간을 구별했다. 계속 걸으며 손을 맞추는 예에서는 같은 시각의 팔꿈치 각도를 비교했다.',
   recheck='시험 380장이 일치했다. 자막본과 클린본 각각 시연 7,231프레임에서 43,386개 지점과 표시 상태를 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=6,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[min(6,player['duration']-a) for a in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='같은 방향으로만 열면 반대편에서 다가온 몸과 부딪힌다. 같은 속도로 밀어도 회전이 느려지는 정도에 따라 문이 다르게 열린다.',
   actions='음성 20줄을 고친 뒤 그중 4줄을 다시 다듬었다. 영어 자막 67줄의 표현을 고치고 같은 시각에 표시되는지 확인했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-088'):run()
