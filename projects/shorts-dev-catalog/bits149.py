"""An original moth icon and name card. A packing exercise, not a ROM format."""
from struct import pack, unpack

ROOM = 300
W = 32
PALETTE = 4
NAME = "반딧불"


def tile(x, y):
    dx, dy = abs(2*x - 31), 2*y - 31
    if dx <= 3 and -15 <= dy <= 15:
        return 3
    if dx <= 13 and dy == -dx-10:
        return 2
    top = (dx-15)**2 + (dy+10)**2
    bottom = (dx-11)**2 + (dy-10)**2
    if top <= 22 or bottom <= 10:
        return 3
    if top <= 156 or bottom <= 76:
        return 1 if dy < 0 else 2
    return 0


def sprite():
    return [tile(x,y) for y in range(W) for x in range(W)]


def shrink(pixels):
    if len(pixels) != W*W or any(type(p) != int or not 0 <= p < PALETTE for p in pixels):
        raise ValueError("four inks including background")
    return bytes(sum(pixels[i+j] << (2*j) for j in range(4)) for i in range(0,len(pixels),4))


def expand(data):
    if len(data) != W*W//4:
        raise ValueError("truncated tile")
    return [(b >> (2*j)) & 3 for b in data for j in range(4)]


def card(name, limit=ROOM):
    label = name.encode("utf8")
    ink = bytes.fromhex("0C1430 6CB7FF 3FDBAA FFEB65")
    data = shrink(sprite()) + ink + pack("<H",len(label)) + label
    if len(data)>limit:
        raise ValueError("no room")
    return data


def read_card(data):
    if len(data) < 270 or len(data) != 270 + unpack("<H",data[268:270])[0]:
        raise ValueError("card length mismatch")
    return expand(data[:256]), data[270:].decode("utf8")


def report():
    b = card(NAME)
    return dict(limit=ROOM, pixels=W*W, bytePerPixel=W*W, inks=PALETTE, packed=len(shrink(sprite())),
                inkBytes=12, nameLengthBytes=2, nameBytes=len(NAME.encode("utf8")), used=len(b),
                free=ROOM-len(b), roundtrip=read_card(b)==(sprite(),NAME), twoCardsFit=2*len(b)<=ROOM)
