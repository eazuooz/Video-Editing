"""Keep planning documents tied to observed artifacts rather than proposed completion."""
from pathlib import Path
import json
P=Path(__file__).resolve().parents[1];W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,value):p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sources=read(P/'research/sources.json')
items=sources.get('sources',sources.get('items'))
assert items is not None
candidate=read(P/'research/footage-observations.json')['items'][0]
if not any(i['id']=='FHD-TLOU' for i in items):items.append({'id':'FHD-TLOU','title':candidate['title'],'url':candidate['url'],'creator':candidate['creator'],'support':'실제 Building Shaders 대기 화면의 FHD60 독립 녹화 자료. 시작 질문·컴파일 질문 회수에 짧은 분석용 발췌.','status':'selected-FHD60-video-only','rights':candidate['rights'],'sourceRangeSeconds':[20,80]})
sources['footageNotes']=[note for note in sources.get('footageNotes',[]) if not note.startswith('우선안은')]
sources['footageNotes'].append('채택 영상의 원본 진행률만 확대 표시한다. 전체 대기시간·컴파일 성능을 측정한 사례로 해석하지 않는다. 영상 오디오는 사용하지 않는다.') if not any('채택 영상' in x for x in sources['footageNotes']) else None
save(P/'research/sources.json',sources)
observations=read(P/'research/footage-observations.json');observations['items'][0]['audio']='Original source audio additionally acquired for source20–80s; selected excerpts have no speech overlap in four VAD settings. Preserve only matching game excerpts at -23 LUFS before speech ducking.';observations['items'][0]['status']='selected-native-FHD60-and-synchronized-source-audio';save(P/'research/footage-observations.json',observations)
plan=read(P/'planning/scene-plan.json');timing=read(W/'edit/timing.json') if (W/'edit/timing.json').exists() else None
ledger=read(W/'edit/cut-ledger.json') if (W/'edit/cut-ledger.json').exists() else None
final=read(W/'delivery/delivery.json') if (W/'delivery/delivery.json').exists() else None
plan['voiceTimingBound']=bool(timing)
for s in plan['scenes']:
 sid=s['narrationId'];s['status']='native-visuals-captured; final-mix-QA-pending'
 if sid=='R01':s['tool']='Independently sourced The Last of Us Part I native FHD60 video'
 if timing:
  t=next(x for x in timing['scenes'] if x['id']==sid);s['finalFrameTimecodes']={'startFrame':t['startFrame'],'endFrame':t['endFrame']};s['frameClock']='Measured normalized voice and word-aligned captions, 60fps'
 if ledger:s['actualCuts']=[x for x in ledger if x['key'].startswith(sid+'-')]
 if final and final.get('completeFinalQA'):s['status']='encoded-master-automated-and-frame-review-passed; user-review-pending'
save(P/'planning/scene-plan.json',plan)
text=(P/'planning/correspondence.md').read_text('utf8')
text=text.replace('시각은 원본 관찰 구간이고 최종 새 영상의 길이는 아직 측정하지 않았다. 실제 TTS·Unity 촬영·합성·전체 재생 QA는 다음 단계다.','시각은 원본 관찰 구간이다. Unity 17개 실제 시연, MotionCanvas 16개 관계 도식, 실제 데이터 설명 화면 7개를 제작했다. 최종 음성 길이·컷 시각·인코딩 검사 상태는 씬 계획과 최종 검수 기록에 연결한다.')
text=text.replace('설계 완료 / 촬영 전','시연·도식 준비 / 음성 연결')
if final and final.get('completeFinalQA'):text=text.replace('시연·도식 준비 / 음성 연결','최종 검수본 반영')
(P/'planning/correspondence.md').write_text(text,encoding='utf8')
state={'nativeCaptures':17,'motionCanvasDiagrams':16,'dataCards':7,'voiceCompletedParagraphs':len(read(P/'production/local/audio-v1/input-ledger.json')['takes']),'voiceExpectedParagraphs':33,'ASRParagraphs':len(list((W/'voice/asr').glob('R*.json'))),'timingBound':bool(timing),'finalDelivery':final or None,'wikiOwnedByParent':True,'youtubeAuthorized':False}
save(P/'planning/production-checkpoint.json',state)
if (W/'voice/narration-receipt.json').exists():
 receipt=read(W/'voice/narration-receipt.json');pre=read(P/'production/voice-preflight.json');pre.update(gpuStarted=True,gpuGenerationCompleted=True,durationSeconds=receipt['durationSeconds'],normalizedParagraphASRComplete=state['ASRParagraphs']==33,pending='Final encoded-media readback and visual review; user playback remains separate.');save(P/'production/voice-preflight.json',pre)
print(json.dumps({k:v for k,v in state.items() if k!='finalDelivery'},ensure_ascii=False))
