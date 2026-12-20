"""Show the alternate starting pose in a diagram while Chair_B stays selected."""
import walk_frames as frames
from opening import tx, ln, ivory, ramp
from walk_room import arrow_line, panel, GOLD, GREEN, SUB

steps = frames.steps
end = frames.end


def times(key, n, scene, row):
    start = row['cues'][1][0]
    return set(frames.times(key, n, scene, row)) | set(range(start, start + 28, 2))


def render(key, n, scene, u, src, base=None):
    assert (key, n) == ('2.3', 16)
    image = frames.render(key, n, scene, u, src, base)
    f = round((frames._row['frames'] - 1) * u)
    # Keep both ends of the shot intact, including the outgoing cursor.
    start = scene['_cues'][1][0]
    if not start <= f < scene['_cues'][4][0]:
        return image
    image = image.copy()
    panel(image, 467, 684, 933, 213)
    # Side view of a chair facing away from a table. The narrow upright is
    # its back, the thick seat and arrow point towards the sitter's knees.
    tx(image, (505, 733), '등받이가 탁자를 향한 경우', 32, GOLD)
    ln(image, [(517, 804), (646, 804)], SUB, 10)
    ln(image, [(582, 804), (582, 866)], SUB, 8)
    ln(image, [(548, 866), (616, 866)], SUB, 6)
    ln(image, [(699, 786), (707, 831), (779, 831)], GOLD, 12)
    for x in (711, 775):
        ln(image, [(x, 831), (x, 868)], GOLD, 6)
    arrow_line(image, (750, 802), (851, 802), ramp(f, start, start + 26), GOLD)
    tx(image, (970, 733), '이미 마주 봤다면', 35, GREEN)
    tx(image, (970, 790), '오른쪽 의자 Chair_B로', 35, ivory)
    tx(image, (970, 846), '회전을 연습하세요.', 35, ivory)
    ln(image, [(928, 717), (928, 864)], '#52616B', 2)
    return image
