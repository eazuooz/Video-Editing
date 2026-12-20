"""141. Four original signal lenses, a small NES-style background experiment.

Only a 32 x 32 pixel, attribute-aligned crop is represented. No sprite layer,
scrolling, enhanced mapper, compression or bank switching. Coordinates begin
at the top left. Data and motion for a later 3D explanation are separate.
"""
from collections import Counter
from math import sin, pi

HZ = 60
END = 180
EDGE = 8
WIDTH = 32
SLOT_BYTES = 16
BANK_BYTES = 4096
CASES = ('align', 'planes', 'paint', 'share', 'spill', 'stamp', 'isolate')
# One faceted 16 x 16 signal lens, built here rather than from a game image.
# 0 is the common backdrop. 1, 2 and 3 are rim, glass and glint.
LENS = (
    '0000011111100000',
    '0001122222211000',
    '0012233332222100',
    '0122333222222210',
    '0123322222222210',
    '1223222222222221',
    '1223222222222221',
    '1222222222222221',
    '1222222222222221',
    '1222222222223321',
    '1222222222233221',
    '0122222222232210',
    '0122222222222210',
    '0012222222222100',
    '0001122222211000',
    '0000011111100000',
)
# Four groups of four one-byte colour codes. The three extra zero positions
# are fillers in this literal 16-byte table. Pixel 0 always reads byte 0.
TABLE = bytes((0x0f,0x06,0x16,0x26, 0x0f,0x0a,0x1a,0x2a,
               0x0f,0x01,0x11,0x21, 0x0f,0x08,0x18,0x28))
# Illustrative high-contrast RGB for presentation only. Not console capture
# or bytes of palette storage. All 13 used entries are distinct.
DISPLAY = {
    0x0f:0x0e1b2e,
    0x06:0x882338, 0x16:0xf14c4d, 0x26:0xffb28c,
    0x0a:0x116246, 0x1a:0x33ce77, 0x2a:0xbcff93,
    0x01:0x234486, 0x11:0x368ffc, 0x21:0x9ee8ff,
    0x08:0x99520a, 0x18:0xffad24, 0x28:0xffef91,
}
TARGET = 2  # Tile column 2, row 0. Top-left tile of the upper-right lens.
GLINT = (45, 46, 53, 54)  # Four body pixels inside tile 0, at x,y in {5,6}.


def _int(value, upper):
    if type(value) is not int or not 0<=value<upper:
        raise ValueError(f'Expected an integer in [0,{upper})')
    return value


def pack_tile(indices):
    """64 row-major colour indices -> 8 low-plane bytes then 8 high-plane bytes."""
    if len(indices)!=64:
        raise ValueError('An 8 by 8 tile needs 64 indices')
    planes=bytearray(SLOT_BYTES)
    for i,n in enumerate(indices):
        _int(n,4)
        row,col=divmod(i,8)
        planes[row]|=(n&1)<<(7-col)
        planes[row+8]|=(n>>1)<<(7-col)
    return bytes(planes)


def unpack_tile(pattern):
    """Most significant bit first within each row."""
    if type(pattern)!=bytes or len(pattern)!=SLOT_BYTES:
        raise ValueError('Expected one 16-byte pattern')
    return [((pattern[y]>>bit)&1) | (((pattern[8+y]>>bit)&1)<<1)
            for y in range(8) for bit in range(7,-1,-1)]


def attribute(selectors):
    """One byte for the four 16 x 16 quadrants, TL, TR, BL, BR."""
    if len(selectors)!=4:
        raise ValueError('One attribute byte selects four quadrants')
    return sum(_int(s,4)<<(2*i) for i,s in enumerate(selectors))


def quadrant(tile):
    tile=_int(tile,16)
    return (tile//8)*2+tile%4//2


def selector(attr,tile):
    return (_int(attr,256)>>(2*quadrant(tile)))&3


def from_tiles(choices):
    """Reject a palette request that the ordinary background cannot encode."""
    if len(choices)!=16:
        raise ValueError('Expected a palette choice per tile of a 4 by 4 block')
    groups=[None]*4
    for i,number in enumerate(choices):
        q=quadrant(i)
        if groups[q] is not None and groups[q]!=number:
            raise ValueError('Four aligned tiles must use the same palette')
        groups[q]=_int(number,4)
    return attribute(groups)


def lens_tiles():
    return tuple(pack_tile([int(row[x]) for row in LENS[y0:y0+8] for x in range(x0,x0+8)])
                 for y0 in (0,8) for x0 in (0,8))


PATTERNS=lens_tiles()


def build(copies=1):
    """Keep the first N four-tile copies, reusing copy zero for all others."""
    if not _int(copies,5):
        raise ValueError('At least one copy is needed')
    names=[]
    for i in range(16):
        q=quadrant(i)
        slot=(4*q if q<copies else 0)+(i//4%2)*2+i%2
        names.append(slot)
    return b''.join(PATTERNS)*copies,bytes(names)


def _slots(bank,names):
    if type(bank)!=bytes or not bank or len(bank)%16 or len(bank)>BANK_BYTES:
        raise ValueError('Use complete 2bpp patterns from one background bank')
    if type(names)!=bytes or len(names)!=16 or max(names)>=len(bank)//16:
        raise ValueError('Expected 16 tile IDs pointing inside the supplied bank')
    return len(bank)//16


def read_panel(bank,names,attr,palette=TABLE):
    """Actually fetch each tile ID, bitplane pair and quadrant colour.
    Outputs are plain lists suitable for a Unity pose or JSON inspection.
    """
    _slots(bank,names)
    if type(palette)!=bytes or len(palette)!=16 or max(palette)>63:
        raise ValueError('Expected a 16-byte table of six-bit colour codes')
    patterns={slot:unpack_tile(bank[16*slot:16*slot+16]) for slot in set(names)}
    choices=[selector(attr,i) for i in range(16)]
    indices=[0]*1024
    colors=[0]*1024
    for i,slot in enumerate(names):
        base=256*(i//4)+8*(i%4)
        for j,n in enumerate(patterns[slot]):
            cell=base+32*(j//8)+j%8
            indices[cell]=n
            colors[cell]=palette[4*choices[i]+n if n else 0]
    return dict(indices=indices,colors=colors,choices=choices)


def storage(bank,names,attr):
    """Count occupied bytes of this crop, not a change in installed memory."""
    count=_slots(bank,names)
    used={selector(attr,i) for i in range(16)}
    return dict(slots=count,freeSlots=BANK_BYTES//16-count,patternBytes=len(bank),
                nameBytes=len(names),attributeBytes=1,paletteBytes=len(TABLE),
                selectedPaletteEntries=1+3*len(used),
                localBytes=len(bank)+len(names)+1+len(TABLE))


def _change_glint(bank,names,private):
    # A real pattern edit in the allowed palette: 2 (glass) -> 3 (glint).
    # Duplicating the pattern would NOT permit another bank of colours.
    indices=unpack_tile(bank[:16])
    for j in GLINT:
        indices[j]=3
    edit=pack_tile(indices)
    if private:
        renamed=bytearray(names)
        renamed[TARGET]=len(bank)//16
        return bank+edit,bytes(renamed)
    return edit+bank[16:],names


def _memory(case,tick):
    step=tick//HZ
    copies=4-step if case=='share' else 1
    bank,names=build(copies)
    selectors=[0,1,2,3]
    if case=='paint':
        selectors=[i if i<=step else 0 for i in range(4)]
    elif case=='spill' and step:
        selectors[quadrant(TARGET)]=2
    elif case in ('stamp','isolate') and step:
        bank,names=_change_glint(bank,names,case=='isolate')
    return bank,names,attribute(selectors)


def _tile_at(pixel):
    return pixel//256*4+pixel%32//8


def _region(values,q):
    x0=16*(q%2)
    y0=16*(q//2)
    return [values[y*32+x] for y in range(y0,y0+16) for x in range(x0,x0+16)]


def comparison(panel):
    """Compare two complete registered 16 x 16 patches, irrespective of lift."""
    def same(field):
        a,b=(_region(panel[field],q) for q in (0,1))
        return sum(x==y for x,y in zip(a,b))
    return dict(equalIndices=same('indices'),equalColors=same('colors'))


def reveal(pattern,count):
    """Expose complete bytes only. -1 means a bit or a pair is still hidden."""
    _int(count,17)
    values=unpack_tile(pattern)
    low=[n&1 if i//8<count else -1 for i,n in enumerate(values)]
    high=[n>>1 if i//8+8<count else -1 for i,n in enumerate(values)]
    return dict(bytesShown=count,low=low,high=high,
                combined=[a+2*b if b>=0 else -1 for a,b in zip(low,high)])


def frame(case,tick):
    """Absolute 60 Hz frame. State changes are discrete. The lifted, detached
    comparison plate uses continuous display coordinates in pixel widths.
    The lift and the explanatory bit reveal never modify the tile memory.
    """
    if case not in CASES:
        raise ValueError('Unknown signal-panel experiment')
    _int(tick,END+1)
    bank,names,attr=_memory(case,tick)
    panel=read_panel(bank,names,attr)
    prev=read_panel(*_memory(case,0))
    delta=[i for i,(a,b) in enumerate(zip(prev['colors'],panel['colors'])) if a!=b]
    index_delta=sum(a!=b for a,b in zip(prev['indices'],panel['indices']))
    counts=Counter(map(_tile_at,delta))
    t=min(tick,HZ)/HZ if case=='align' else 0.
    # For Unity: +X to the right, +Y above the panel, -Z down the rows.
    x=16*(1-t*t*(3-2*t))
    lift=3*sin(pi*t)**2 if 0<t<1 else 0.
    return dict(case=case,tick=tick,bank=list(bank),names=list(names),attr=attr,
                palette=list(TABLE),**panel,cost=storage(bank,names,attr),
                change=dict(indices=index_delta,colors=len(delta),pixels=delta,
                            perTile=[counts[i] for i in range(16)]),
                overlap=comparison(panel),plate=[x,lift,0.],
                aligned=case=='align' and tick>=HZ,
                reveal=reveal(bank[:16],min(16,tick//4) if case=='planes' else 16))


def report():
    """Small, JSON-stable evidence for the 3D pilot, with no media I/O."""
    def snap(case,tick):
        s=frame(case,tick)
        c=s['change']
        return dict(tick=tick,names=s['names'],attr=s['attr'],choices=s['choices'],
                    cost=s['cost'],changedIndices=c['indices'],changedColors=c['colors'],
                    perTile=c['perTile'],overlap=s['overlap'])
    sharing=[snap('share',i*HZ) for i in range(4)]
    private,shared=sharing[0]['cost'],sharing[-1]['cost']
    spill=snap('spill',HZ)
    first=unpack_tile(PATTERNS[0])
    steps=[snap('paint',i*HZ) for i in range(4)]
    return dict(hz=HZ,end=END,cases=list(CASES),tileEdge=8,boardEdge=32,regionEdge=16,
                bitsPerPixel=2,bytesPerTile=SLOT_BYTES,bankBytes=BANK_BYTES,
                patternCount=len(set(PATTERNS)),patterns=[list(p) for p in PATTERNS],
                lens=list(LENS),firstIndices=first,palette=list(TABLE),
                rgb=[[k,v] for k,v in DISPLAY.items()],attributeOrder=['TL','TR','BL','BR'],
                targetTile=TARGET,glint=list(GLINT),alignAt=HZ,
                bitReveal=dict(lowComplete=32,highComplete=64,row=2,
                               pair=[PATTERNS[0][2],PATTERNS[0][10]],indices=first[16:24]),
                sharing=sharing,patternBytesSaved=private['patternBytes']-shared['patternBytes'],
                slotsSaved=private['slots']-shared['slots'],
                paletteSteps=steps,
                paletteCost=dict(tableBytes=len(TABLE),commonBackdrop=1,
                                 entriesPerAddedPalette=3,
                                 selectedEntries=[s['cost']['selectedPaletteEntries'] for s in steps],
                                 extraPatternBytes=steps[-1]['cost']['patternBytes']-steps[0]['cost']['patternBytes']),
                spill=spill,changedOutsideTarget=spill['changedColors']-spill['perTile'][TARGET],
                stamp=snap('stamp',HZ),isolate=snap('isolate',HZ),
                assumptions=[
                    'Original artwork. Each of the four 16 by 16 lenses uses four different tiles.',
                    'A normal background assigns one selector to a 16 by 16 quadrant.',
                    'Index zero selects a common backdrop. Three visible entries per palette plus one shared backdrop.',
                    'The literal 16-byte palette table stays allocated even with fewer selected palettes.',
                    'Only the 16 name bytes and one attribute byte of the 32 by 32 crop are counted.',
                    'Savings compare occupied duplicate slots with references to one set in a fixed bank.',
                    'Pattern edits compare authored data sets. No writable cartridge memory is assumed.',
                    'No change to installed memory, ROM size, full-screen allocation or any particular game is inferred.'
                ],gameInternals=False,measuredPerformance=False)
