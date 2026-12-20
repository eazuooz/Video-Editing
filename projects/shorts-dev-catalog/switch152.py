"""Two harbour locks driven by a sign panel. Coordinates are row major, y down."""
A, T, LINK, UP = 1, 2, 3, 4
PANELS = {
    'left':   '...A+^...',
    'gap':    '...A.^...',
    'down':   '.T..+..^.',
    'back':   '...^+A...',
    'corner': '...A+..^.',
    'wrong':  '...+A^...',
    'before': 'T..A+^...',
    'after':  '...T+^A..',
    'pair':   '.T.A+^.^.',
    'none':   '.T.A.^.^.',
    'double': '.A.A+^.^.',
}
CODES = '.AT+^'


def board(name):
    return [CODES.index(c) for c in PANELS[name]]


def read_routes(tiles):
    """An arrow alone cannot open the lock. A complete connection can."""
    if len(tiles) != 9 or any(type(c) is not int or c not in range(5) for c in tiles):
        raise ValueError("Invalid signal panel")
    matches=[]
    for start, tile in enumerate(tiles):
        if tile not in (A,T):
            continue
        for step in (1,3):
            if (step==1 and start%3) or (step==3 and start>=3):
                continue
            if tiles[start+step] == LINK and tiles[start+step*2] == UP:
                matches.append(dict(lane=tile, path=[start,start+step,start+2*step]))
    return matches


def sample(case, frame):
    if type(frame)!=int or not 0<=frame<=180:
        raise ValueError("Need integer frames 0..180")
    # The first column is on a sliding carrier. Its contacts lift off in transit.
    slide = case in ('change','fault')
    shift = max(0,min(frame-45,45)) if slide else 0
    name = ('before' if shift<45 else 'after') if slide else case
    tiles = board(name)
    valid = read_routes(tiles) if shift in (0,45) else []
    mask = 0
    for route in valid:
        mask |= route['lane']
    output = mask
    if case=='fault' and shift==45:
        output |= A
    press = max(0,min(frame-100,60))
    return dict(tiles=tiles,shift=shift,valid=valid,mask=mask,output=output,
                lifts=[press if output & lane else 0 for lane in (A,T)])


def report():
    return {case:sample(case,180) for case in (*PANELS,'change','fault')}
