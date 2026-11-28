"""Lock three lessons after actual footage inspection and primary-source review."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from make_approved_voice_v2 import read,save,sha
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
KO={
'13':[
'같은 절벽에서도 시간과 날씨가 바뀌면 하늘뿐 아니라 먼 안개와 바닥의 빛도 달라집니다. 왜 하늘색 하나만 바꿔서는 부족할까요?',
'같은 바위와 카메라를 두고 하늘만 어둡게 해 봅시다. 바위는 여전히 한낮처럼 밝습니다. 배경과 물체가 서로 다른 환경에 있는 것처럼 보이는 이유죠.',
'엘든 링은 시간과 날씨에 따라 안개 색도 크게 달라집니다. 그래서 앞에 놓인 안개 표현에도 주변 안개 색을 섞어, 혼자 하얗게 뜨지 않도록 맞췄습니다.',
'이번에는 시연의 하늘과 함께 비추는 빛, 그늘과 안개도 바꿉니다. 같은 바위가 한 공간에 속한 것처럼 보이죠. 시간과 날씨를 표현하려면 배경색뿐 아니라 주변과 맺는 빛의 관계도 맞춰야 합니다.'],
'20':[
'말을 타면 먼 곳에 가기 쉬워집니다. 그런데 지붕 사이의 작은 틈은 빠르게 달리기만 해서 건널 수 있을까요? 먼 거리를 가는 문제와 눈앞의 틈을 넘는 문제는 다릅니다.',
'시연에서 같은 출발점과 목표를 두고 걷기와 기승을 비교해 봅시다. 말은 넓은 들판을 이동하는 부담을 줄입니다. 하지만 이동 속도만으로 모든 길이 열리지는 않죠.',
'이번에는 실제 성의 지붕을 보세요. 캐릭터가 뛰어올라 틈을 건너고, 건너편 지붕에 발을 디딘 뒤 다음 길로 갑니다. 점프가 탐험의 선택을 늘린다는 뜻입니다.',
'시연에서도 지붕과 출발점은 그대로 둡니다. 걸어서 멈췄던 틈 앞에서 점프하면 건너편에 착지할 수 있습니다. 말은 먼 목표에 닿는 부담을 줄이고, 점프는 가까운 지형을 이용하는 방법을 늘립니다.'],
'31':[
'같은 컴퓨터에서도 땅을 볼 때와 하늘을 볼 때 프레임 수가 달라집니다. 서로 다른 장면의 숫자로 그래픽카드 순위를 정해도 될까요?',
'숲에는 그릴 물체와 가림이 많고 하늘에는 상대적으로 적을 수 있습니다. 이 상태에서 결과가 다르면 카드 때문인지 장면 때문인지 나눌 수 없죠. 비교할 항목 외 조건을 맞춰야 합니다.',
'실제 초기 성능 실험에서는 엘레 교회에서 작은 숲으로 가는 같은 경로를 썼습니다. 맑은 아침으로 날씨와 시간도 맞추고, 해상도와 그래픽 설정을 함께 밝혔죠.',
'시연에서는 서로 다른 시야로 같은 길을 걸은 뒤, 카메라를 맞춰 다시 걸어 봅니다. 이제 화면에 들어오는 대상도 같아집니다. 무엇 때문에 달라졌는지 말하려면 무엇을 같게 두었는지부터 확인해야 합니다.']}
EN={
'13':[
'At the same cliff, changing time and weather affect the sky, distant mist and light on the ground. Why is changing the sky colour alone insufficient?',
'Keep the rock and camera fixed and darken only the sky. The rock still looks brightly lit by day. The background and object now appear to belong to different environments.',
'In Elden Ring, fog colour changes substantially with time and weather. Foreground mist effects blend in the surrounding fog colour so they do not remain conspicuously white.',
'Now change the demonstration sky together with direct light, shade and fog. The same rock feels part of one environment. Time and weather require coherent lighting relationships, not just a different background colour.'],
'20':[
'A mount makes distant places easier to reach. But can speed alone cross a gap between rooftops? Travelling far and crossing a nearby gap are different problems.',
'Compare walking and riding between the same start and destination in our demonstration. Riding reduces the burden of traversing a large field. Speed alone does not open every route.',
'Watch the actual castle rooftops. The character takes off, crosses the gap, lands on the opposite roof and continues. This is how jumping adds exploration choices.',
'Keep the demonstration roofs and starting point unchanged. Jump across the gap where walking stopped, and land on the other side. Riding helps with distant destinations; jumping adds ways to use nearby terrain.'],
'31':[
'On the same computer, looking at the ground and looking at the sky produce different frame rates. Can numbers from different scenes rank graphics cards?',
'A forest may contain more objects and occlusion than a view of the sky. Different results would mix the card difference with the scene difference. Other conditions must match.',
'An early performance test used the same route from the Church of Elleh toward a small forest. It also fixed clear morning weather and documented resolution and graphics settings.',
'Our demonstration first walks the same route through different views, then repeats it with matched cameras. The visible content now matches too. To explain a difference, first establish what was kept the same.']}
def pin(p):return dict(path=str(p),sha256=sha(p))
def main():
    baseline=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v10/manifest.json')
    old=read(baseline)
    reference=Path('D:/Github/VideoEditing/projects/shorts-mario-one-action/production/local/tts-execution.json')
    for n in KO:
        sources=[];observations=[]
        if n=='13':
            for minute in (20,1800,2700):
                folder=WORK/'sources'/f'daynight-F0hsUIWkkeg-{minute}'
                p=folder/'video.mp4';provenance=folder/'provenance.json';rec=read(provenance)
                assert sha(p)==rec['sha256'];sources.extend([p,provenance])
                observations.append(dict(path=str(p),sha256=sha(p),localRange=[0,10],provenance=pin(provenance)))
            notes='Fixed Liurnia cliff camera and stationary character. 20s brighter violet sky, 1800s heavy pale mist, 2700s dark blue sky/mist. Both time and weather may differ; no time-only causal measurement or clock inferred. Clouds/vegetation retain native motion.'
            urls=['https://cedil.cesa.or.jp/cedil_sessions/view/2567','https://www.4gamer.net/games/463/G046388/20220826111/']
            fact='Official 2022 session abstract and firsthand session report, skybox section: fog colour varies with time/weather and foreground effects blend scene fog colour. No claim of access to login-only slides.'
            sheet=WORK/'sources/13-daynight-candidate.jpg';method='CausalAtmosphere'
            actions=['Hold terrain, rock and camera; darken sky only and retain bright rock','Return to the same initial state; change sky, direct light, ambient light and fog together','Compare the same rock and distant tower; explain coordinated environment state, not a time-only experiment in the game footage']
        elif n=='20':
            rec=old['episodes'][n]['record'];p=Path(rec['formatSources'][0]['source']);assert sha(p)==rec['cuts'][0]['sha256'];sources.append(p)
            observations.append(dict(path=str(p),localRange=[0,16],retainedRights=rec['cuts'][0]))
            p=WORK/'sources/stormveil-uS9SiEYW6gE-647-950.mp4';provenance=WORK/'sources/stormveil-provenance.json';assert sha(p)==read(provenance)['sha256'];sources.extend([p,provenance])
            observations.append(dict(path=str(p),localRange=[163,178],provenance=pin(provenance)))
            notes='Mounted field travel in first source. Stormveil local169s takeoff,169.5–170 airborne gap crossing,170.5 roof landing,171 onward walk,172 another jump. Local media timestamps only; no unverified exact original seek mapping.'
            urls=['https://www.famitsu.com/news/202106/14223605.html','https://www.gamesradar.com/elden-ring-fromsoftware-hidetaka-miyazaki-interview/']
            fact='Direct Miyazaki interviews: jumping increases exploration freedom in legacy maps; world scale/structure encourages mounted traversal without forcing it. Own illustrative path is not original level geometry.'
            sheet=WORK/'sources/20-jump-verify.jpg';method='CausalTraversalReference'
            actions=['Same field start and destination; walking and articulated mount traverse with illustrative speeds, no game-speed measurement','Same two rooftops separated by gap; walking command stops at edge','Reset to same position, jump command crosses the gap with visible takeoff/apex/landing/continued walk; ground-contact verification required before full capture']
        else:
            rec=old['episodes'][n]['record']
            for i,a,b in [(0,181,192),(2,41,52)]:
                p=Path(rec['formatSources'][i]['source']);assert sha(p)==rec['cuts'][i]['sha256'];sources.append(p)
                observations.append(dict(path=str(p),localRange=[a,b],retainedRights=rec['cuts'][i]))
            notes='First source camera pans from trees/ground toward sky, overlay42→60FPS; later ground view47FPS. Second source gate/grass traversal and different overlay. Neither source is ComputerBase test footage, nor a controlled card ranking. Numbers are source overlay observations, not independently measured frame times.'
            urls=['https://www.computerbase.de/artikel/grafikkarten/elden-ring-benchmark-test.79799/seite-2']
            fact='Original tester methodology:25s Elleh-church-to-forest route, clear morning, disclosed resolution/max preset and system. General controlled-comparison explanation; no current GPU ranking.'
            sheet=WORK/'sources/31-conditions-review.jpg';method='ObservedComparison'
            actions=['Repeat same walking route with two differing camera views','Match camera position/orientation and rerun identical path','Show equal scene content; no fabricated FPS or claimed GPU result']
        assert sheet.exists()
        result=dict(id=n,version='causal-v11',scriptLockedForVoice=True,narrationKo=KO[n],narrationEn=EN[n],
            claimEvidence=[dict(url=u,reviewed='2026-11-28',scope=fact) for u in urls],
            footageEvidence=dict(observations=observations,sampleReview=notes,contactSheet=pin(sheet),continuousPlaybackReviewed=False,audioUse='video only',timedFinalSelection='pending measured voice; extend source range only after inspecting it'),
            demonstration=dict(nativeProject='unity/VideoEditing',sceneMethod=method,actions=actions,classification='independent explanatory model',finalVoiceTimedCapture=False),
            inputs=[pin(p) for p in sources+[baseline,reference,HERE/'reference-adoption-20261128.json']],humanReview='pending',finalRenderComplete=False)
        p=HERE/'locked'/f'{n}.json'
        if p.exists():assert read(p)==result
        else:save(p,result)
        print(n,sha(p))
if __name__=='__main__':main()
