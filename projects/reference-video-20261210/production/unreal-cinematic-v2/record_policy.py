from pathlib import Path
import json
R=Path('D:/Github/VideoEditing');p=R/'shared/publishing/video-production-control.json'
d=json.loads(p.read_text('utf-8-sig'))
d['speechFirstQuieterGameMusic20261211']={
 'id':'speech-first-quieter-game-music-v1','userEvidence':'게임 배경음악이 좀 커서 목소리랑 겹쳐서 듣기 힘들어. 크기 조절하고 렌더링 규칙도 조금 더 작게 수정',
 'scope':'Shader Unreal revision, subsequent authorized DS18 teaching revision, and future explicitly selected renders; no automatic platform changes',
 'voiceLUFS':-16,'gameWithMusicLUFS':-28,'addedBgmLUFS':-32,
 'gameReductionFromPreviousDb':5,'addedBgmReductionFromPreviousDb':4,
 'separatedEffects':'Retain useful effects, adjust independently when source separation is available',
 'duckBackgroundOnly':{'threshold':0.045,'ratio':3.2,'attackMs':15,'releaseMs':350},
 'supersedes':'Earlier game -23 LUFS/no-additional-reduction numbers; lecture no-added-BGM remains',
 'qa':'30–60 second A/B, complete final AAC local speech/background masking scan, transitions and peaks; do not claim human listening from meters',
 'guide':'docs/NARRATION_AUDIO_STANDARD.md'}
d.setdefault('scopedProductionAuthorizations',{})['shader-unreal-cinematic-v2']={
 'project':'reference-video-20261210','revision':'unreal-cinematic-v2',
 'scope':'Improve shader-film cinematic quality with Unreal and verify all voice levels; local review only',
 'status':'native-probe-and-audio-revision-in-progress',
 'audioPolicy':'speech-first-quieter-game-music-v1',
 'followup':'Then resume authorized design-specifics-18 teaching-v2 through integrated local review',
 'youtubeAuthorized':False,'automaticRecurringWork':False}
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('POLICY_RECORDED')
