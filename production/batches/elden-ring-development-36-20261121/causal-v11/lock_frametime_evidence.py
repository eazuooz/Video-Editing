"""Use an actual original frametime overlay; label its 2024 build, not the launch build."""
from prepare_reference_edit import HERE,WORK,read,save,sha
def main():
    folder=WORK/'sources/rt-GFy7USdE-l8-255-390'
    source=folder/'joined.ts';proof=folder/'download-proof.json';p=read(proof);assert sha(source)==p['sha256']
    ko=['평균 프레임 수는 괜찮은데 왜 한 번씩 멈칫할까요? 평균만 보면 화면이 언제 도착했는지는 알기 어렵습니다.',
        '시연에서는 같은 길을 같은 시간에 이동합니다. 한쪽은 화면을 고르게 바꾸고, 다른 쪽은 중간에 오래 기다리게 합시다. 전체 갱신 횟수는 같아도 긴 간격 하나 때문에 움직임이 끊겨 보입니다.',
        '이 실제 피시 녹화에는 평균 프레임 수와 프레임타임 선이 함께 표시됩니다. 숫자만 보지 말고 선이 길게 튀는 순간도 보세요. 이천이십사 년 패치 환경의 기록이므로 출시판이나 모든 컴퓨터의 결과로 일반화할 수는 없습니다.',
        '시연에서 긴 막대가 나타나는 동안 캐릭터의 같은 자세가 유지됩니다. 다음 화면이 늦게 도착한 겁니다. 평균은 전체 양을, 간격은 고르게 도착했는지를 보여 줍니다. 부드러움은 두 가지를 함께 봐야 이해할 수 있습니다.']
    en=['Why can motion hitch even when average frame rate looks fine? An average does not reveal when each image arrived.',
        'Our model covers the same route in the same total time. One display updates regularly; the other waits longer midway. The total number of updates matches, but one long interval makes motion appear interrupted.',
        'This actual PC recording displays both average frame rate and a frametime trace. Look at long spikes as well as the number. It records a 2024 patch environment and cannot stand for the launch build or every computer.',
        'While a tall interval bar appears in our model, the character retains the same pose: the next image arrived late. Average describes the total amount; intervals show whether delivery was even. Both matter for smoothness.']
    paths=[source,proof,folder/'pts-scan.json',folder/'detail-267.png',HERE/'reference-adoption-20261128.json',HERE.parents[3]/'projects/shorts-mario-one-action/production/local/tts-execution.json']
    result=dict(id='30',version='causal-v11',scriptLockedForVoice=True,narrationKo=ko,narrationEn=en,
        claimEvidence=[dict(url=p['source'],creator=p['creator'],scope='Original PC measurement overlay: average FPS and frametime trace, 2024 Shadow of the Erdtree patch context. No derivation of PC timings from encoded frames. Trace is the recorder measurement, not our benchmark.')],
        footageEvidence=dict(retainedRights=p['license'],source=p['source'],path=str(source),sha256=sha(source),candidateSourcePtsRanges=[[263,278],[363,381]],sampleReview='Native frame267 explicitly displays Avg60 FPS, frametime15.5ms and its rolling trace. Samples363/375/387 show traversal through the gateway with the trace retained.',continuousPlaybackReviewed=False,audioUse='video only'),
        demonstration=dict(nativeProject='unity/VideoEditing',sceneMethod='ObservedFramePacing',classification='Illustrative scheduled display updates, not game measurement',variable='Only distribution of update intervals changes; equal update count, distance and total time.',finalVoiceTimedCapture=False),
        revisionReason='Replace FPS-only launch capture with a verified original frametime trace. Retain the causal lesson and explicitly state the different2024 context.',
        inputs=[dict(path=str(p),sha256=sha(p)) for p in paths],humanReview='pending',finalRenderComplete=False)
    dest=HERE/'locked/30.json'
    if dest.exists():assert read(dest)==result
    else:save(dest,result)
    print('30',sha(dest))
if __name__=='__main__':main()
