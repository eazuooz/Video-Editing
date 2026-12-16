"""Small, seekable state log for the rewind experiment. Independent of the game."""
from struct import Struct

PERIOD = 120
HEADER = Struct('<4sBHI')     # shape, interval and tick count
OFFSET = Struct('<I')
VALUE = Struct('<i')


def pack(rows, period=PERIOD):
    """Save one baseline and a field mask for each later tick in a block."""
    if not rows or not 1 <= period <= 65535:
        raise ValueError("Expected frames and a positive checkpoint interval")
    width = len(rows[0])
    if not 1 <= width <= 32:
        raise ValueError("Invalid state width")
    stream = bytearray(HEADER.pack(b'R084', width, period, len(rows)))
    table = len(stream)
    stream.extend(bytes(OFFSET.size * len(rows)))
    for i, row in enumerate(rows):
        if len(row) != width or any(type(v) is not int or not -(2**31) <= v < 2**31 for v in row):
            raise ValueError("Each state is a fixed set of signed 32-bit integers")
        OFFSET.pack_into(stream, table+i*OFFSET.size, len(stream))
        if i % period == 0:
            baseline = tuple(row)
            stream.extend(Struct(f'<{width}i').pack(*row))
            continue
        mask = sum(1 << j for j, (a, b) in enumerate(zip(row, baseline)) if a != b)
        stream.extend(mask.to_bytes((width+7)//8, 'little'))
        for j, value in enumerate(row):
            if mask & (1 << j):
                stream.extend(VALUE.pack(value))
    return bytes(stream)


class History:
    """The baseline is the only other record needed for a seek."""
    def __init__(self, data):
        if len(data) < HEADER.size:
            raise ValueError("Missing header")
        magic, width, self.period, self.count = HEADER.unpack_from(data)
        table_end = HEADER.size+self.count*OFFSET.size
        if (magic != b'R084' or not self.count or not self.period or
                not 1 <= width <= 32 or table_end >= len(data)):
            raise ValueError("Invalid header")
        self.data = bytes(data)
        self.offsets = [v[0] for v in OFFSET.iter_unpack(self.data[HEADER.size:table_end])]
        self.offsets.append(len(data))
        if self.offsets[0] != table_end or any(a >= b for a, b in zip(self.offsets, self.offsets[1:])):
            raise ValueError("Invalid tick index")
        self.values = Struct(f'<{width}i')
        self.bits = (width+7)//8
        self.width = width

    def at(self, tick):
        if type(tick) is not int or not 0 <= tick < self.count:
            raise IndexError(tick)
        anchor = tick-tick%self.period
        start, end = self.offsets[anchor:anchor+2]
        if end-start != self.values.size:
            raise ValueError("Invalid checkpoint size")
        state = self.values.unpack_from(self.data, start)
        if tick == anchor:
            return state
        left, right = self.offsets[tick:tick+2]
        mask = int.from_bytes(self.data[left:left+self.bits], 'little')
        pos = left+self.bits
        if mask >> self.width or pos+mask.bit_count()*VALUE.size != right:
            raise ValueError("Invalid change mask")
        current = list(state)
        for j in range(self.width):
            if mask & (1 << j):
                current[j], = VALUE.unpack_from(self.data, pos)
                pos += VALUE.size
        return tuple(current)
