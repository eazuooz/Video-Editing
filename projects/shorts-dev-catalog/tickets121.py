"""Numbered marbles for the reward table, enumerated without random sampling."""
from fractions import Fraction


def arrangement(total, cells, groups, redraw=False):
    if not 1 <= groups <= cells <= total or cells % groups:
        raise ValueError('Groups need equal ranges and at least one full row')
    stop = total - total % cells if redraw else total
    counts = [0]*cells
    for ticket in range(stop):
        counts[ticket % cells] += 1
    width = cells // groups
    grouped = [sum(counts[k:k+width]) for k in range(0, cells, width)]
    rates = [Fraction(t,stop) for t in grouped]
    return dict(total=total, stop=stop, redraw=total-stop, cells=cells, groups=groups,
                fullRows=stop//cells, extras=stop%cells, grouped=grouped,
                percentages=[float(100*r) for r in rates],
                offsets=[float(100*(groups*r-1)) for r in rates])


def report():
    return dict(small=arrangement(8,3,3), smallCorrected=arrangement(8,3,3,True),
                table=arrangement(32768,10000,5), fixed=arrangement(32768,10000,5,True),
                sample=[dict(number=i,cell=i%3)for i in range(8)],
                boundary=[dict(number=i,keep=i<30000,cell=i%10000)for i in [29999,30000,32767]])
