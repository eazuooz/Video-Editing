"""Original warehouse disguise experiment. Coordinates in metres, ticks at 60 Hz.

One common record stores carts, lamps, glass and a path marker. The
permission to borrow a look is deliberately independent of that record.
"""
from dataclasses import dataclass, replace

FPS = 60
BREAK = 72
COMMIT = 90
LAST = 179
SKINS = {'cart': 'parcel', 'lamp': 'beacon'}
MODES = ('all', 'deny-shards', 'allowed', 'stale', 'recheck')


@dataclass(frozen=True)
class Item:
    slot: int
    kind: str
    state: str
    visible: bool
    skin: str
    version: int = 1


def scene(t):
    if type(t) is not int or not 0 <= t <= LAST:
        raise ValueError('Expected a tick in the three-second shot')
    lamp = Item(2, 'lamp', 'lit', True, 'beacon')
    if t >= BREAK:
        lamp = replace(lamp, kind='shards', state='broken', skin='glass', version=2)
    return (Item(1,'cart','rolling',True,'parcel'), lamp,
            Item(3,'marker','guiding',False,'none'),
            Item(4,'lamp','spent',True,'beacon'),
            Item(5,'poster','display',True,'parcel'))


def permits(item):
    return item.visible and (item.kind, item.state) in {('cart','rolling'),('lamp','lit')}


def candidates(mode, objects):
    if mode not in MODES:
        raise ValueError(mode)
    if mode == 'all':
        return tuple(objects)
    if mode == 'deny-shards':
        return tuple(obj for obj in objects if obj.kind!='shards')
    return tuple(obj for obj in objects if permits(obj))


def apply(selection, objects):
    """A menu can stay open while a live lamp breaks or its slot gets reused."""
    for now in objects:
        if (now.slot,now.version)==(selection.slot,selection.version) and permits(now):
            return SKINS[now.kind]
    return 'courier'


def frame(mode, tick):
    now = scene(tick)
    menu = candidates(mode, now)
    original = scene(48)[1]
    disguise = 'courier'
    if tick >= COMMIT:
        if mode == 'stale':
            disguise = now[original.slot-1].skin
        elif mode == 'recheck':
            disguise = apply(original, now)
        else:
            disguise = apply(menu[0], now) if mode=='allowed' else menu[1].skin
    # The driver and its controls never change. The three silhouettes line
    # up when a valid parcel skin passes between two moving carts.
    x = round((tick-120)/FPS*1.5, 4)
    return dict(tick=tick, lamp=now[1].state, panel=[x.slot for x in menu],
                selected=2 if mode in ('stale','recheck') else None,
                draw=disguise, role='courier', playerXZ=[x,0],
                cartsXZ=[[round(x-1.25,4),0],[round(x+1.25,4),0]],
                markerVisible=now[2].visible, overlayRevealsDriver=tick>=150)


def report():
    return dict(hz=FPS,breakTick=BREAK,menuTick=48,commitTick=COMMIT,
                slots=['cart','lamp to shards','path marker','spent lamp','poster'],
                snapshots={mode:[frame(mode,t) for t in (48,71,72,89,90,120,150)]
                           for mode in MODES},
                mechanics='Shared base, blacklist, explicit roles, stale menu and recheck',
                studioInternalsClaimed=False, nativeCapture=False)
