"""Star sorter. Eight physical switches, optional carry lamp and a separate reward."""
from itertools import accumulate

WEIGHTS = tuple(1 << i for i in range(8))
MODES = ('wrap', 'stop', 'extend', 'award')
LIMIT = 255


def lamps(number):
    if type(number) is not int or not 0 <= number <= LIMIT:
        raise ValueError('unsigned byte')
    return [(number >> i) & 1 for i in range(8)]


def number(bits):
    if len(bits) != 8 or any(type(b) is not int or b not in (0, 1) for b in bits):
        raise ValueError('eight binary lamps')
    return sum(w*b for w,b in zip(WEIGHTS,bits))


def increment(value, mode):
    """Process one new star. Stop and award decisions happen before storage."""
    bits = lamps(value)
    if mode not in MODES or mode == 'award' and value >= 100:
        raise ValueError('invalid sorter state')
    stop = mode == 'stop' and value == LIMIT
    award = mode == 'award' and value == 99
    path = [bits.copy()]
    carry = 0
    if award:
        path.append(lamps(0))
    elif not stop:
        for index in range(8):
            carry = bits[index]
            bits[index] = 1 - carry
            path.append(bits.copy())
            if not carry:
                break
    ninth = carry if mode == 'extend' else 0
    return dict(path=path, saved=number(path[-1])+256*ninth, carry=carry, ninth=ninth,
                stopped=stop, reward=int(award))


def loop_count(register, guarded=False):
    """Stylized eight-bit print loop. Test after subtracting one, or check first."""
    lamps(register)
    if guarded and not register:
        return 0
    for prints in range(1,257):
        register=(register-1) & LIMIT
        if not register:
            return prints
    raise AssertionError('missing stop')


def frame(value, mode, tick):
    """0..180 at 60 Hz. Star travels, switches toggle, then the result is latched."""
    if type(tick) is not int or not 0 <= tick <= 180:
        raise ValueError('tick')
    event=increment(value,mode)
    path=event['path']
    step=min(len(path)-1,max(0,(tick-36)//10))
    latched=tick >= 126
    ninth=int(latched)*event['ninth']
    bits=path[step]
    return dict(tick=tick,mode=mode,before=value,bits=bits,step=step,
                lampSum=number(bits),ninth=ninth,
                outgoing=int(tick>=116 and tick<126)*event['carry'],
                reward=int(latched)*event['reward'],
                visible=event['saved'] if latched else value,
                blocked=event['stopped'] and tick>=36,latched=latched)


def report():
    starts=dict(wrap=255,stop=255,extend=255,award=99)
    return dict(weights=list(WEIGHTS), allOn=list(accumulate(WEIGHTS)),
                patterns=len({tuple(lamps(n)) for n in range(256)}),
                carryAtSeven=increment(7,'wrap')['path'],
                final={m:frame(v,m,180) for m,v in starts.items()},
                afterTest=[loop_count(n) for n in [2,1,0]],
                beforeTest=[loop_count(n,True) for n in [2,1,0]])
