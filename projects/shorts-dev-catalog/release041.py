"""Publish episode 041 only into the local review packet after the viewer and media checks."""
from package041 import *

def run():
 report=check_master()
 pins={'validation.json': '62516452cbf2237d50baf5daaa430fbddfc566e47fbf9a5fb45d5a53d283a0b0', 'mix-readback/audit.json': '4390a9aa42a98dc6a48149cc7018509ed983af41dd6bb05caee7f6855d836f00', 'compare.json': '3840321809eaee25d56962609c2f62c68637f2b3d75c682cc5a1ce1abdedf01d', 'levels.json': 'b90469878a75143b0bbc6998f40cd957a9459708e3cf5b59468ecb1082eb312f', 'subtitles.json': '7093fbb1b5c6d0cc87065b9ed6287e6e0b3a816a7413101f7e36bf2471765f79', 'compare.jpg': '8faaa204332f439821355b724c845a72b47c908c956704c5a895114717089182', 'continuity.json': '200c13a32917e3edacb74090ea022b9af3e48e3375dddb8c924e519ad24b737b'}
 enc=read(qa/'encoded.json')
 assert enc['remux']==sha(P/'remix041.py') and enc['sameVideo']=={'clean.mp4':5316,'captioned.mp4':5316}
 assert enc['deltaDb']==[[26,-2.2]]
 for name,value in pins.items():assert sha(qa/name)==value,name
 viewer=P/'trials/041-viewer-check.json'
 assert sha(viewer)=='5776a41143aeaa5269ca15d5e41dbe06e87f30d095302afb35427b8f369445c7'
 v=read(viewer);control=read(R/'shared/publishing/video-production-control.json')
 assert v['plan']==h and list(v['checks'])==control['endToEndReviewPolicy']['checks']
 assert len(v['tests'])==7 and all(t['expect'] and t['seen'] for t in v['tests'])
 validation=pins['validation.json']
 doc=read(qa/'validation.json')
 assert doc['files']['captioned.mp4']=='7f893e63f53081fe5c47ef3a169cac98c5b7bb4d62021dc65c09e5b6472859b2'
 assert doc['files']['clean.mp4']=='aa2d181273200a139ebaba0a43ec9c5b9ead84c0d663bc967442af360bc26c1a'
 audit=read(qa/'mix-readback/audit.json')
 assert audit['manifest']==sha(P/'voice-settings'/('041-final-'+key+'.json'))
 differences=[i for i,r in enumerate(audit['records'],1)if not r['same']]
 assert differences==[3]
 for variant in ('captioned','clean'):
  cut=read(qa/(variant+'-audit.json'))
  assert cut['sectionFramesChecked']==4890
  landmarks=cut['landmarks']
  assert landmarks['10'][1:]==landmarks['39'][1:]==[15000,-16500,5000,10000]
  assert landmarks['4'][1:]==landmarks['14'][1:]==[15000,0,15000,0]
  assert landmarks['23'][1:]==[15000,0,49000,10000] and landmarks['29'][1:]==[35000,-16500,59000,18500]
  assert landmarks['36'][1:]==[15000,8600,15000,18500]
  assert cut['lowContrastCompared']==v['evidence']['contrast'][variant]
 for r in audit['records']:
  wav=qa/'mix-readback/chunks'/(r['scene']+'-scene.wav')
  assert sha(wav)==r['audio']
 for t in ['ko','en']:
  assert (dest/('title.'+t+'.txt')).read_text('utf8').count('#')==5
 player=playback('player')
 assert sha(qa/'player-playback.json')=='5f59f9a5b8b1981ad563449867af84a3b02ee55c51875a3cad09147236261d1f'
 assert player['ended'] and player['decoded']==5316
 assert [k for k,_ in player['events']]==['playing','pause','ended']
 shots={}
 for n,expected in v['evidence']['shots375'].items():
  f=qa/f'encoded-{n}.png';assert sha(f)==expected
  with Image.open(f) as im:assert im.width==375
  shots[f.name]=expected
 scores=dict(comprehension=24,visualEvidence=18,direction=14,continuity=14,demonstration=9,accuracy=9,audioCaptions=5)
 policy=control['visualReviewPolicy']
 assert set(scores)==set(policy['weights']) and sum(scores.values())>=policy['candidateAt']
 assert all(0<=value<=policy['weights'][k] for k,value in scores.items())
 continuity=read(qa/'continuity.json')
 assert continuity['review']==v['evidence']['recheckedPauses']
 assert [r['cue'] for r in continuity['joins'] if r['flag']]==[]
 assert len(shots)==39 and len(continuity['readings'])==39 and len(continuity['joins'])==38
 assert set(i for part in report['referenceMap'] for i in part['cues'])==set(range(1,40))
 shotFile=P/'trials/041-reference-shots.json'
 assert sha(shotFile)=='dff1bc0574fccbf2ee6d3818531785473b46bcfbf089c03451124720cc6c7f85'
 links=read(shotFile)
 assert links['reference']==sha(P/'trials/041-reference-listening.json')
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
 assert len(runs)==15 and {i for run in runs for i in run['cues']}==set(range(1,40))
 stages=[
  dict(checkId='viewer-question-and-answer',status='pass',
   sources=[sha(P/'trials/041-reference-listening.json'),sha(b/'reference-survey.json'),sha(viewer),sha(shotFile),rec['panels']['sha256'],pins['compare.json']],
   observations='처음에는 모서리에 머리가 닿는 상황만 보면 왜 점프를 이을 수 있는지 알기 어렵다.',
   actions='셀레스트 실황으로 시작해 옆으로 비킬 자리와 바로 위로 오를 자리를 차례로 확인한다. 발끝이 턱에 걸리면 순서가 바뀐다. 두 예시를 본 뒤 모서리 보정이라는 이름을 붙였다.',
   recheck='참고작 A36의 15구간을 우리 대사 39개와 대조했다. 실황 네 구간 426프레임에서 보이는 지형과 이동만 설명한다. 벽 점프의 두 픽셀과 설명용 모형의 한 칸은 다르게 표시했다.',
   comparison=runs,referenceMapFull=report['referenceMap'],gameWindows=report['sourceWindows'],sourceCut=report['cut']),
  dict(checkId='demonstration-counterexample',status='pass',
   sources=[rec['capture']['sha256'],rec['timing']['sha256'],rec['grid']['sha256'],rec['voiceGate'],rec['blindSha'],pins['levels.json'],pins['mix-readback/audit.json'],pins['continuity.json']],
   observations='시연에서 발밑 노란 점이 점선에 가려 여섯 번째 대사에서 보이는 면적이 96픽셀로 줄었다. 19번 첫말도 두 번 들렸다.',
   actions='점을 마지막에 그려 선 위로 드러냈다. 19번을 포함해 여섯 문장을 다시 녹음하고 33개는 원음을 유지했다. 천장이 길거나 옆에 벽이 있는 경우를 나란히 보였다.',
   recheck='시험 촬영 117장과 본 촬영의 같은 순간이 일치했다. 두 파일 각각 시연 4,890프레임에서 두 표식의 면적이 최소 279픽셀이다. 두 곳 중 하나라도 막히면 같은 위치에 남는다. 19번의 이제는 한 번만 들린다.',
   listenedStarts=v['evidence']['listenFrom'],maxSeconds=10,recheckedStarts=[a for a,d in v['evidence']['extraListens']],recheckedDurations=[d for a,d in v['evidence']['extraListens']],autoReadbackMismatches=differences,decodedAudio=doc['audio'],monitorCopy=audit['copy'],
   listening=v['evidence']['listening']),
  dict(checkId='final-output-and-regression',status='pass',
   sources=[validation,doc['captioned'],doc['clean'],pins['subtitles.json'],sha(qa/'proof.jpg'),sha(qa/'player-playback.json'),pins['compare.jpg']],
   observations='벽에 붙어야 하는지 묻고 답하는 52.17초에서 소리가 갑자기 커졌다. 첫 믹스의 두 문장은 3.763 dB 차이였다.',
   actions='26번만 2.2 dB 낮추고 다시 조합했다. 양쪽 영상 패킷과 표시 시각을 보존했다. 88.6초 전부를 나눠 듣고 열두 구간을 다시 들었다. 두 문장의 차이는 1.925 dB이며 38개 접합 모두 통과했다.',
   recheck='자막본과 클린본 각각 1080×1920, 60fps, 5,316프레임이다. 각 117시점, 375픽셀 표본 39장, 한영 자막 각 39개를 대조했다. 두 파일의 디코딩 음성이 같고 음량 −16.36 LUFS, 최대 −2.03 dBTP다.',
   reducedSamples=shots,automaticPlayback=player,score=scores,scoreTotal=sum(scores.values()),
   limitations=f"개별 Chrome 1배속 음소거 자동 재생을 마쳤다. 표시 누락은 {player['dropped']}프레임이다. 화면은 표본 검수, 소리는 구간을 나눠 전체 청취했다. 사람의 연속 시청 및 공개 확인은 별도다.")]
 release_local(validation,stages)

if __name__=='__main__':
 with reserve('release-local-041'):run()
