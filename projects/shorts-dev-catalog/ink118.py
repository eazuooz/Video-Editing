"""An ordered, reliable pen stream for a tabletop experiment. No game protocol assumed."""
from hashlib import sha256
from struct import Struct

PEN = Struct('6B')  # x, y, red, green, blue, odd square nib width
SIZE = 128
WHITE = bytes([255] * (4 * SIZE * SIZE))
INK = (17, 82, 164)
PATH = ((64, 12), (32, 42), (64, 81), (96, 42), (64, 12),
        (64, 81), (45, 98), (74, 116))


def nearest(numerator, divisor):
    """Halfway points round toward the larger coordinate on both clients."""
    return (2 * numerator + divisor) // (2 * divisor)


def packet(x, y, colour=INK, width=3):
    if not (0 <= x < SIZE and 0 <= y < SIZE and width in (1, 3, 5)):
        raise ValueError('point or nib')
    return PEN.pack(x, y, *colour, width)


def kite(rate):
    """One second. The first tick includes the initial point, the last includes the endpoint."""
    if rate not in (5, 20, 60):
        raise ValueError(rate)
    blocks = []
    for i in range(rate):
        k, u = divmod(i * (len(PATH) - 1), rate - 1)
        if k == len(PATH) - 1:
            x, y = PATH[-1]
        else:
            x, y = [nearest(a * (rate - 1 - u) + b * u, rate - 1)
                    for a, b in zip(PATH[k], PATH[k+1])]
        blocks.append(packet(x, y))
    return b''.join(blocks)


def paint(stream, canvas=WHITE, cursor=None, rounding=nearest):
    if len(canvas) != len(WHITE) or len(stream) % PEN.size:
        raise ValueError('incomplete picture or pen sample')
    image = bytearray(canvas)
    for x, y, r, g, b, width in PEN.iter_unpack(stream):
        packet(x, y, (r, g, b), width)
        rgb = bytes((r, g, b, 255))
        x0, y0 = cursor if cursor is not None else (x, y)
        steps = max(abs(x0 - x), abs(y0 - y), 1)
        radius = width // 2
        for i in range(steps + 1):
            cx = rounding(x0 * (steps - i) + x * i, steps)
            cy = rounding(y0 * (steps - i) + y * i, steps)
            for v in range(max(0, cy - radius), min(SIZE, cy + radius + 1)):
                for u in range(max(0, cx - radius), min(SIZE, cx + radius + 1)):
                    offset = (v * SIZE + u) * 4
                    image[offset:offset+4] = rgb
        cursor = x, y
    return bytes(image), cursor


def snapshot(data, split, cache):
    """Store one image by content, plus the cursor and the sequence number separately."""
    if type(split) is not int or not 1 <= split <= len(data) // PEN.size:
        raise ValueError(split)
    cut = PEN.size * split
    canvas, cursor = paint(data[:cut])
    label = sha256(canvas).hexdigest()
    hit = label in cache and sha256(cache[label]).hexdigest() == label
    if not hit:
        cache[label] = canvas
    image, _ = paint(data[cut:], cache[label], cursor)
    return image, dict(lastPoint=cursor, received=split, content=label, imageBytes=0 if hit else len(canvas),
                       laterBytes=len(data)-cut, cacheHit=hit)


def report():
    data = kite(20)
    image, _ = paint(data)
    cache = {}
    a, cold = snapshot(data, 12, cache)
    b, warm = snapshot(data, 12, cache)
    assert a == b == image
    path = packet(10, 10, width=1) + packet(12, 11, width=1)
    high, _ = paint(path)
    low, _ = paint(path, rounding=lambda n, d: n // d)
    changes = [(i % SIZE, i // SIZE) for i in range(SIZE**2) if high[4*i] != low[4*i]]
    return dict(bytesPerPoint=PEN.size, imageBytes=len(image), raw20Images=20*len(image),
                oneSecond={str(n): len(kite(n)) for n in (5, 20, 60)}, sampleDiff=changes,
                initialJoin=cold, knownJoin=warm, imageDigest=sha256(image).hexdigest(),
                scope='ordered delivery, payload only, no packet headers, compression, cursor or cache bookkeeping')
