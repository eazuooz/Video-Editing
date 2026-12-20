"""Count waits and repeats for the numbered-token demonstration. No game code."""
from fractions import Fraction

FIRST = (1, 5, 3, 4, 6, 7, 2)
LAST = (2, 7, 5, 3, 4, 6, 1)
GUARDED = (5, 6, 3, 4, 2, 7, 1)
REPEAT = (1, 7, 6, 2, 3, 4, 5)


def between(a, b):
    for row in (a, b):
        if sorted(row) != list(range(1, 8)):
            raise ValueError('A bag must contain numbers 1 through 7 once')
    return 6 - a.index(1) + b.index(1)


def drought(trials, missing, types=7):
    """Exact probability of at least one run, including a run at either end."""
    if trials < 0 or missing < 1 or types < 2:
        raise ValueError('Invalid number of draws, gap or kinds')
    # Keep only strings that have not yet had such a run. Index = trailing misses.
    counts = [1] + [0]*(missing-1)
    for _ in range(trials):
        counts = [sum(counts)] + [(types-1)*k for k in counts[:-1]]
    return 1 - Fraction(sum(counts), types**trials)


def rising(first=10, increment=9):
    """One cycle ends with the first success. All inputs in percentage points."""
    if not (0 < first <= 100 and 0 < increment <= 100):
        raise ValueError('Positive percentages required')
    chance = first
    reach = Fraction(1)
    expected = Fraction(0)
    steps = []
    while reach > 0:
        steps.append(chance)
        expected += reach
        reach *= Fraction(100-chance, 100)
        chance = min(100, chance+increment)
    rate = 1/expected
    after_two = Fraction(first, 100)**2
    independent = rate**2
    return dict(ladder=steps, meanPercent=float(rate*100),
                conditionalPairPct=float(after_two*100), independentPairPct=float(independent*100),
                tripleRateRatio=float(after_two/independent))


def report():
    return dict(drought31=float(drought(1000,31)), drought30=float(drought(1000,30)),
                nextSame=1/7, shuffledNextSame=1/49,
                longest=list(FIRST+LAST), minGap=between(GUARDED,REPEAT), maxGap=between(FIRST,LAST),
                adjacent=list(GUARDED+REPEAT), unaligned=list((GUARDED+REPEAT)[4:11]), critical=rising())
