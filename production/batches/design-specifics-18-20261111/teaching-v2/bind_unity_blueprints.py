"""Connect editorial explanation beats to the selected native Unity scenes.

Gameplay and narration are preserved. This records the intended renderer and
does not promote preflight stills to a finished movie or an approved edit.
"""
from copy import deepcopy
from config import EPISODES, HERE, load, save

LEGACY_KEYS = ('assetPath','assetSha256','assetFrame','assetFrames','assetEndFrame',
               'sourceFPS','proceduralKey','implementation','holdPurpose',
               'visualReviewed','nativeDuration','maxMotionSeconds','playback','rate')
UNITY_KEYS = ('unitySceneId','unityScenePlan','unityScenePath','runtimeScript',
              'captureRequired','nativeFirst','automaticRepeat','placementStatus')

def authored(beat):
    return beat['kind']!='game' and beat.get('classification')!='observed-game-frame-explanation'

def connect(beat, sid, scene, plan):
    if not authored(beat):
        # A still extracted from real gameplay is evidence, not an authored
        # diagram. Undo any earlier blanket renderer conversion of that beat.
        old=beat.get('supersededExplanationImplementation')
        if beat['kind']=='unity' and old:
            for key in UNITY_KEYS: beat.pop(key,None)
            beat.update({key:deepcopy(value) for key,value in old.items() if key!='active'})
            beat.pop('supersededExplanationImplementation',None)
        return False
    sid=str(beat.get('unitySceneOverride',sid))
    scene=plan['scenes'][sid]
    assert scene.get('buildRequired',scene.get('renderer')=='Unity'), sid
    if beat['kind']!='unity':
        beat['supersededExplanationImplementation']={
            'active':False,'kind':beat['kind'],
            **{k:deepcopy(beat[k]) for k in LEGACY_KEYS if k in beat}}
    for key in LEGACY_KEYS: beat.pop(key,None)
    beat.update(kind='unity',unitySceneId=sid,
        unityScenePlan='unity-scene-plan.json',unityScenePath=scene['scenePath'],
        runtimeScript=scene.get('runtimeScript',plan.get('stageImplementation')),
        captureRequired=True,nativeFirst=True,automaticRepeat=False,rate=1,
        nativeDuration=scene['durationSeconds'],visualReviewed=False,
        playback='native-unity-state-timed-once',
        placementStatus='await-current-render-motion-review-and-measured-speech-fit')
    for subbeat in beat.get('visualSubbeats',[]):
        connect(subbeat,sid,scene,plan)
    return True

def bind(episode):
    path=HERE/episode/'edit-blueprint.json'; blue=load(path)
    plan=load(HERE/episode/'unity-scene-plan.json')
    changed=[];optional=[]
    for sid, scene in plan['scenes'].items():
        if not scene.get('buildRequired',scene.get('renderer')=='Unity'): continue
        edit=blue['scenes'][sid]
        for name in ('beats','primaryBeats'):
            for beat in edit.get(name,[]):
                if not authored(beat): connect(beat,sid,scene,plan)
        primary=edit.get('primaryBeats',edit.get('beats',[]))
        if not any(authored(beat) for beat in primary):
            edit['optionalUnityDemonstration']={
                'sceneId':sid,'scenePath':scene['scenePath'],
                'selectedForFinalEdit':False,
                'reason':'Preserve the verified gameplay or observed-game evidence. This saved native study is available for a justified phrase-level addition after speech timing, not an automatic replacement.'}
            optional.append(sid)
            continue
        for name in ('beats','primaryBeats'):
            for beat in edit.get(name,[]):
                if connect(beat,sid,scene,plan): changed.append(beat['unitySceneId'])
        assert any(beat['kind']=='unity' for beat in primary),(episode,sid,'Native scene has no authored explanation beat')
    blue['rendererBinding']={
        'primary':'Unity','nativeExplanationScenes':sorted(set(changed)),
        'optionalUnityStudies':optional,
        'diagrams':'Supporting relationships only; never a substitute for a selected Unity action.',
        'gameplayBeatsChanged':False,'narrationChanged':False,
        'finalMotionAndSpeechAlignmentReviewed':False}
    save(path,blue)
    return len(set(changed))

if __name__=='__main__':
    print('Bound native explanation scenes:',sum(bind(ep) for ep in EPISODES))
