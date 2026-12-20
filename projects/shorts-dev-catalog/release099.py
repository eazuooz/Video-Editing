"""Publish episode 099 only into the local review packet after the viewer and media checks."""
from package099 import *

def run():
 report=check_master()
 pins={'en-recheck.json': '55b6829bfc1686acadad42e354b59491d3a6f326cee984704f7eea3eb031b4fc', 'validation.json': '852f90421617995d18961ad46f41f8af6d0a6dbdd053fb1f63a637b94418e2dc', 'mix-readback/audit.json': 'cfd3b0b49498846b8dce32f4c9094fdf35e32c85e547eec8d37b817891624416', 'compare.json': '39eff27214a24d24561ead3fead6e575cf1a0cd89fd8c58d01d02c049d672e0f', 'levels.json': 'e76147a45b0358bd5de536f881dbe0e1644ec5794399a83046f99bf39aa6b51e', 'subtitles.json': 'c242adaf63b541f5d12795b05001b0b49421394fddea2cf419a0b5a94ee76575', 'compare.jpg': '7b723dc2d2972825e200506b97ca3e092f8cf5bb9eb15d5a7a922e7b85cd003a', 'continuity.json': '754911dc4263a077ca608abd1509fdca0a3f5038008776b64677de1b8558083c', 'listening-source.json': 'c93cc31befebd9a0e1308e738bc0c47da327f2187809420becb81cb5162d76ff'}
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/099-viewer-check.json'
 assert sha(viewer)=='de3461e027dc952bccee17a74f67b316d93d2d95d7a49000fbf1f3baafbafcc1'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==6 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']=={'captioned.mp4': '60d0791d4c02053f454cc7943ae4b59593269b2d64e43c8b3613716726e36a47', 'clean.mp4': '81cc8778593adb3108a78899405d8d6177958cb4d2d1d6e214ea74891f8642fc', 'cover.jpg': 'e688287a20de42b21c33949eaaf5cdd7d1ab52a92cdaa2ab4d23f7a1643f26db', 'description.en.txt': '8c41aa80a7ef91b1f86a9908b33cafb13c3e4d61c0b53d2914c2e48386705e97', 'description.ko.txt': '1331f5a294cf5b8818cc81ce1a37c308a2ee35206777698e99f29155d9f6f72a', 'en.srt': 'f9b50041a828b4abd8f833850bf286e18d730ebcc4dbae2515831031305208fd', 'ko.srt': 'aadab1c7881ac4cdee69bfc89b2efc8b5d9c61e54b652ad23bca232dc15ca2b1', 'title.en.txt': '880e59267cf56b9e77a98c26b63227e3c1b075a9fae0a1673aeb08bc6c0752cc', 'title.ko.txt': '0b22c5d0fb28469de8224765387dc83257782fb26e216ba94a303d248553aa4f'}
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('099-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[4, 6, 12, 13, 14, 15, 19, 21, 28, 29, 31, 32, 33, 34, 38, 39, 41, 42, 50, 54, 55, 56, 57, 58, 60, 63, 68, 69, 70, 71, 72, 73, 74]==v['evidence']['readbackDifferences']
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==8038 and cut['frames']==9118
  marks={int(i):v['measurement']for i,v in cut['landmarks'].items()}
  check_passages(lambda i:marks[i])
  assert len(marks)==71 and all(z['markers']==6 for z in marks.values())
  assert 0<cut['worstPatch'][0]<13 and cut['directLuma'][0]<10
  assert not cut['lowContrastCompared'] and not cut['captionMismatch']
  assert not cut['rawFlags']
  assert cut['motionFrames']==8038 and cut['colorSamples']==48228
  assert cut['projectedSamples']==8038==v['evidence']['projectedSamples'][variant]
  assert all(row[1]<13 and row[4]>.94 for row in cut['projectedPixels'].values())
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='88b277c0929a26b0e82afbf145404ee4a2fbb0a8dff2cb27a3f804b2978ff2ba'
 assert pins['en-recheck.json']==v['evidence']['englishCorrection'] and sha(english_sidecar())==sha(O/'099/en.srt')==read(qa/'en-recheck.json')['post']
 assert player['ended'] and player['decoded']==9118
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 assert player['dropped']==0 and player['callbacks']>=9117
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
 assert len(shots)==76 and len(continuity['readings'])==76 and len(continuity['joins'])==75
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,77))
 shotFile=P/'trials/099-reference-shots.json'
 assert sha(shotFile)=='35fce268c1e1572fb24e3ced03baefd403cb0ed3ff07fab4cc6377ed7b932327'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/099-reference-listening.json')
 assert links['comparison']==pins['compare.json'] and links['plan']==h
 # The PC table renders the first through last cue of each entry. Keep disjoint ranges separate.
 assert [r['note'] for r in links['sections']]==plan['refmap']['B44']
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
 assert len(runs)==14 and {i for run in runs for i in run['cues']}==set(range(1,77))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/099-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations=v['viewerQuestion'],
   actions='낚시에서 물건 종류가 달라지는 원인과 채굴에서 한 개가 또 나올 수 있는 이유를 시연한 뒤 두 번 뽑기를 비교했다.',
   recheck='원본 14구간과 해설 76줄을 대응했다. 게임 다섯 구간은 낚시 동작을 보여 준다. Unity 시연 41개에서 표를 바꾸고 같은 번호를 다시 뽑는다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[v['evidence']['cueReview'],rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='보물이 열한 장이면 뽑힐 확률도 11%일까?',
   actions='처음과 같은 94번을 찾아본 뒤, 없어진 칸까지 세어 전체 97장 중 11장임을 보여 준다. 보물 수는 그대로 두고 쓰레기만 빼는 경우와 비교한다.',
   recheck='자막본과 클린본에서 각각 8038프레임의 시연과 표식 48228곳을 확인했다. 평균 2.2개와 한 번에 하나가 나올 확률 40%를 같은 다섯 장으로 대조했다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=12,recheckedStarts=v['evidence']['extraListens'],recheckedDurations=[d for a,d in v['evidence']['additionalListening']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='첫 질문의 답을 들을 수 있을까? 두 번 뽑을 때 보물끼리 겹친 부분도 보일까?',
   actions='해설 17곳과 영어 자막 3곳을 수정했다. 혼동하기 쉬운 4, 6, 70번과 짧은 쉼이 있는 51번을 다시 듣고 5×5 확대 칸과 수식을 대조했다.',
   recheck=v['evidence']['inspection']+' '+v['evidence']['listening'],
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-099'):run()
