"""025 side view. Follow one planted toe through the load-bearing part of a step (cm)."""
from fitting025 import pose, reach
from decisions import P, read, sha, store
from pathlib import Path
from math import isclose, hypot


def plant(heel, hip_x, hip_y, hold_toe):
    foot = pose(0, 'shorten', heel)
    ankle_x = 19 - foot['toeX'] if hold_toe else 0
    ankle_y = foot['ankle']
    # Greater x is forward. The knee bends toward the front, never through the other leg.
    joint = reach(44, foot['lowerLeg'], ankle_x-hip_x, ankle_y-hip_y, 1)
    if joint is None:
        return None
    knee_x, knee_y = hip_x + joint[0], hip_y + joint[1]
    assert isclose(hypot(knee_x-hip_x, knee_y-hip_y), 44)
    assert isclose(hypot(knee_x-ankle_x, knee_y-ankle_y), 42-heel)
    assert foot['shoeContact'] == 0
    return dict(hip=[hip_x, hip_y], knee=[knee_x, knee_y], ankle=[ankle_x, ankle_y],
                toe=[ankle_x+foot['toeX'], foot['shoeContact']])


def verify():
    model = P/'trials/025-contact-model.json'
    assert sha(model) == 'f3614cbe5a45e2c50b2ab724c90192ff0edbcf20ce461e6948d388743310fd5b'
    assert read(model)['model'] == sha(P/'fitting025.py')
    anchors = {}
    for heel in (0, 4, 8, 12):
        samples = []
        for frame in range(31):
            # The hip advances in world space. Its height peaks just over the support foot.
            x = frame-15
            y = 91 - 3*(x/15)**2
            planted = plant(heel, x, y, True)
            replay = plant(heel, x, y, False)
            assert planted and replay and planted['toe'] == [19, 0]
            assert replay['toe'][0] < 19 if heel else replay == planted
            if frame in (0, 15, 30):
                samples.append(dict(frame=frame, corrected=planted, replayToe=replay['toe']))
        anchors[str(heel)] = samples
    # Keep a counterexample. The same long step fits the flat shoe but not the shorter shank.
    assert plant(0, -38, 84, True) and plant(8, -38, 84, True) is None
    assert plant(8, -32, 84, True)
    return dict(n=25, model=sha(model), test=sha(Path(__file__)), framesPerHeel=31,
                cm=anchors, failedTarget=[-38,84], shorterReach=[-32,84],
                scope='발끝을 바닥에 대는 반 초만 계산했다. 발이 떠 있는 구간, 실제 게임 동작, Unity 시험 촬영과 구분한다.',
                takeaway='굽이 생기면 발이 기울어 발목 바로 아래부터 발끝까지의 가로 거리가 줄어든다. 발끝을 먼저 고정한 뒤 무릎을 다시 맞춘다. 그래도 너무 멀면 보폭을 줄인다.',
                captured=False, userApproved=False)


if __name__ == '__main__':
    result = verify()
    dest = P/'trials/025-stance.json'
    if not dest.exists():
        store(dest, result)
    assert read(dest) == result
    print('025 stance', sha(dest), result['cm']['8'][1])
