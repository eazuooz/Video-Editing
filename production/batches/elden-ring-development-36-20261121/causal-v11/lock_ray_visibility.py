"""A verified RT-enabled recording plus an explicitly controlled visibility model."""
from prepare_reference_edit import HERE,WORK,read,save,sha

def main():
    base=WORK/'sources/rt-IhYw2woMa9E-410-550';source=base/'local-time/video.mp4'
    ko=['레이 트레이싱을 켜면 왜 계산이 더 필요할까요? 이 녹화는 옵션을 켠 상태입니다. 빛이 가려지는지 확인하는 원리부터 봅시다.',
      '시연의 바닥 한 점에서 광원까지 선을 그어 봅시다. 중간에 기둥이 없으면 빛이 닿고, 기둥이 있으면 가려집니다. 이 확인을 여러 바닥 지점에서 반복하면 그림자가 생길 곳을 알 수 있습니다.',
      '공식 일 점 영구 패치는 지원 기종에 레이 트레이싱을 추가했습니다. 켜면 프레임 수나 해상도에 영향이 생길 수 있다고 안내했죠. 빛의 경로를 더 확인하는 일에도 추가 계산이 필요하기 때문입니다.',
      '같은 빛과 카메라에서 기둥만 옮겨 보세요. 가려지는 바닥 지점도 함께 바뀝니다. 시연은 차폐의 일반 원리입니다. 실제 옵션의 이득과 비용은 같은 장소와 조건에서 비교해야 판단할 수 있습니다.']
    en=['Why does enabling ray tracing require more computation? This recording has the option enabled. Start with how we check whether light is blocked.',
      'Draw a line from a point on our demonstration floor to the light. Without a pillar along the way the light reaches it; with a pillar it is blocked. Repeating the check across floor points identifies where a shadow belongs.',
      'Official patch 1.09 added ray tracing on supported platforms and warned that enabling it could affect frame rate and resolution. Checking additional light paths also requires additional computation.',
      'Keep the light and camera fixed and move only the pillar. The blocked floor points change too. Our demonstration explains general occlusion. Compare actual visual benefits and costs at the same place under the same conditions.']
    paths=[source,base/'local-time/remux-proof.json',base/'download-proof.json',base/'observed.json',WORK/'sources/33-rt-candidate-rejection-v1.json',HERE/'reference-adoption-20261128.json',HERE.parents[3]/'projects/shorts-mario-one-action/production/local/tts-execution.json']
    result=dict(id='33',version='causal-v11',title='레이 트레이싱을 켜면 왜 계산이 더 필요할까?',scriptLockedForVoice=True,narrationKo=ko,narrationEn=en,
      claimEvidence=[dict(url='https://en.bandainamcoent.eu/elden-ring/news/elden-ring-patch-notes-version-109',scope='Primary: PS5, Xbox Series X and PC RT support; settings path; possible frame-rate/resolution impact. Verified2026-11-28.'),dict(url='https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@14.0/manual/Ray-Traced-Shadows.html',scope='General ray-traced shadow explanation. Does not document Elden Ring internals.')],
      footageEvidence=dict(path=str(source),sha256=sha(source),source='https://www.youtube.com/watch?v=IhYw2woMa9E',retainedRights='RedDevilGaming; Creative Commons Attribution. Native1920x1080/60 recording of4K settings.',sampleReview='Local10s menu explicitly shows RT Low;18–30s original chapel movement and45–60s original outdoor movement retain recorder RT Low label. Use as enabled-condition evidence, never a matched on/off comparison.',continuousPlaybackReviewed=False,audioUse='video only'),
      demonstration=dict(nativeProject='unity/VideoEditing',sceneMethod='CausalLightVisibilityReference',classification='CPU Physics.Raycast teaching model; not hardware ray tracing or recovered game implementation',variable='Fixed light, floor and camera. Move only the pillar, recalculate actual line obstruction and display changing shadow samples.',finalVoiceTimedCapture=False),
      planAdaptation=dict(reason='Licensed on/off candidates inspected were not controlled matches. Do not fake comparison. Preserve question/cause/solution/visible-test structure using a verified enabled recording and controlled Unity model.',originalMatchedGameComparison=False,actualGameImageImprovementMeasured=False,actualGameFrameRateDifferenceMeasured=False,delegatedProductionChoice=True),
      inputs=[dict(path=str(p),sha256=sha(p)) for p in paths],humanReview='pending',finalRenderComplete=False)
    p=HERE/'locked/33.json'
    if p.exists():assert read(p)==result
    else:save(p,result)
    print('33',sha(p))
if __name__=='__main__':main()
