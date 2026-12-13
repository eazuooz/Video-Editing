"""Check the 028 miniature's sight lines and marker crossings independently of the renderer."""
from math import sqrt, ceil
from series import P, read, sha, store


def sightline(radius, fps, speed):
    # First leg of the detour. The traveller moves 4 m east and 3 m north per second.
    # The perpendicular distance to the sight line reaches radius r at the tangent.
    a = 150**2 - (speed * radius)**2
    b = 800 * radius**2
    c = -10000 * radius**2
    tangent = (-b + sqrt(b*b - 4*a*c)) / (2*a)
    first = ceil(tangent * fps)
    assert 0 < first < 12.5 * fps and first - 1 < tangent * fps < first

    def clearance(frame):
        t = frame / fps
        return 150*t / sqrt((100 - 4*t)**2 + (3*t)**2) - radius

    assert clearance(first - 1) < 0 < clearance(first) < clearance(first + 1)
    return dict(radius=radius, firstVisible=first, seconds=first/fps,
                clearanceMetres=[round(clearance(frame), 6) for frame in (first-1, first, first+1)])


def crossings(at, fps, speed):
    assert len(at) == 3 and 0 < at[0] < at[1] < at[2] < 125
    times = [distance / speed for distance in at]
    frames = [round(t * fps) for t in times]
    assert all(frame*speed == distance*fps for frame, distance in zip(frames, at))
    gaps = [b - a for a, b in zip(times, times[1:])]
    return dict(metres=at, frames=frames, seconds=times, gaps=gaps)


def check():
    model = P/'trials/028-ridge.json'
    draft = P/'drafts/028-preflight.json'
    assert sha(model) == '29a0f53c1a2886511390c66c4ff6f3a6c0fc7d59c6c3bb39c2ca528b01d9ea66'
    assert sha(draft) == 'f906411912ed2421e0bc4101b4128e8bac8a4cd9ebba9ecd25703bca3ce5bd5f'
    doc = read(model)
    fps, speed = doc['fps'], doc['speed']
    assert (fps, speed) == (60, 5)
    assert sha(P/'ridge028.py') == doc['runner']
    boundaries = [sightline(r, fps, speed) for r in (10, 18)]
    for name, result in zip(('narrow', 'wide'), boundaries):
        assert doc['experiment'][name]['firstVisible'] == result['firstVisible']
    assert boundaries[0]['firstVisible'] < 420 < boundaries[1]['firstVisible']
    before = crossings([10, 60, 110], fps, speed)
    after = crossings([10, 30, 110], fps, speed)
    assert before['gaps'] == [10, 10] and after['gaps'] == [4, 16]
    assert before['frames'][::2] == after['frames'][::2]
    assert sum(before['gaps']) == sum(after['gaps']) == 20
    return dict(n=28, source=sha(model), draft=sha(draft), test=sha(P/'check_ridge028.py'),
                sight=boundaries, samePlace=dict(frame=420, seconds=7, position=[28,21],
                observation='같은 위치에서 반지름 10m 쪽의 시선만 중심에 닿는다.'),
                original=before, shifted=after,
                limits=['시뮬레이션의 프레임 번호다. 편집본 시각과 구분한다.',
                        '등대 중심점 시선의 통과와 등대 전체가 보이는 순간을 구분한다. 모서리의 작은 차이는 화면에서 검증해야 한다.',
                        '표지는 보이는 순간이 아니라 통과 순간으로 잰다. 마지막 표지 뒤에는 두 경우 모두 3초가 남는다.'],
                captured=False, footageLocked=False, humanApproved=False)


if __name__ == '__main__':
    result = check()
    path = P/'trials/028-crossings.json'
    if not path.exists():
        store(path, result)
    assert read(path) == result
    print(sha(path), result['sight'], result['original'], result['shifted'])
