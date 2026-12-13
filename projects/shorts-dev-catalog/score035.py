"""World-space samples for the two equal-width Unity views of 035. Unit is one metre."""
from lookahead035 import CONE, EDGE, FPS, HALF, assess, crossing, lead, reversal

WIDTH = 2 * HALF
FRONT = 1  # bicycle centre to front tyre edge in the model
IMMEDIATE, DELAYED = reversal(0), reversal(1)
OPENING = tuple(crossing())


def ride(view, tick, speed=6):
    """Both rows share one rider and one clock. Only camera positions differ."""
    if view == 1:
        bike = speed * tick / FPS
        upper, lower = bike, bike + lead(speed)
    elif view == 2:
        _, bike, now = IMMEDIATE[tick]
        _, other, later = DELAYED[tick]
        assert bike == other
        upper, lower = bike + 3 * now, bike + 3 * later
    elif view == 3:
        # The leading tyre reaches the doorway at tick 100. Follow it through the gate.
        if tick < 100:
            bike = 13 + tick / 10
            lower = min(bike + 3, EDGE - HALF)
        else:
            lower = OPENING[min(48, tick - 100)]
            bike = EDGE - FRONT + (lower - (EDGE - HALF)) / 3
        upper = bike + 3
    elif view == 4:
        bike = min(EDGE - FRONT - .5, 12 + tick / 10)
        upper, lower = bike + 3, min(bike + 3, EDGE - HALF)
    else:
        raise ValueError(view)
    return dict(view=view, tick=tick, speed=speed, bike=round(bike, 6),
                upper=round(upper, 6), lower=round(lower, 6), width=WIDTH)


def column(world, centre, pixels):
    """Continuous raster edge coordinate, not an actual observed pixel."""
    return (world - centre + HALF) * pixels / WIDTH


def pilot_rows():
    for speed, first, second in [(3, 210, 240), (6, 90, 120), (9, 60, 80)]:
        for t in sorted({0, 30, first + 10, second + 10} |
                        {k + delta for k in (first, second) for delta in (-1, 0, 1, 4)}):
            yield ride(1, t, speed)
    for view, ticks in [
        (2, (0, 30, 31, 35, 36, 55, 65, 66, 74, 75, 76, 100)),
        (3, (0, 20, 21, 60, 90, 99, 100, 101, 104, 112, 124, 136, 148)),
        (4, (0, 29, 30, 31, 45, 60, 90, 109, 110)),
    ]:
        for tick in ticks:
            yield ride(view, tick)


def verify():
    expected = assess()
    results = {}
    for speed in (3, 6, 9):
        ticks = [ride(1, frame, speed) for frame in range(250)]
        for pixels in (1080, 375):
            # Contact at exactly the right edge covers no pixel. First pixel centre lies half a pixel inside.
            inside = [next(r['tick'] for r in ticks if column(CONE, r[k], pixels) <= pixels - .5)
                      for k in ('upper', 'lower')]
            times = expected['rides'][str(speed)]
            assert inside == [times['centred'] + 1, times['offset'] + 1]
            results[f'{speed}mps-{pixels}px'] = inside
    assert all(ride(2, t)['upper'] < ride(2, t)['lower'] for t in range(31, 36))
    assert all(ride(2, t)['upper'] == ride(2, t)['lower'] for t in range(36, 66))
    assert ride(2, 74)['upper'] < ride(2, 74)['lower']
    assert ride(2, 75)['upper'] == ride(2, 75)['lower']
    assert all(ride(3, t)['lower'] + HALF <= EDGE for t in range(101))
    assert ride(3, 60)['upper'] + HALF > EDGE
    assert ride(3, 99)['bike'] + FRONT < EDGE == ride(3, 100)['bike'] + FRONT
    assert ride(3, 148)['lower'] == EDGE < ride(3, 148)['bike']
    for tick in range(30, 111):
        row = ride(4, tick)
        assert row['lower'] + HALF == EDGE
        assert all(0 < column(h, row['lower'], 375) < 375 for h in expected['obstaclePair'])
    assert all(abs(r[k] - r['bike']) + FRONT <= HALF for r in pilot_rows() for k in ('lower', 'upper'))
    return results


if __name__ == '__main__':
    print(verify(), len(list(pilot_rows())))
